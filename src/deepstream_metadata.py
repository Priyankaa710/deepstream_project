import time
import json
import queue
import threading
import urllib.request
from datetime import datetime, timezone

import gi
gi.require_version("Gst", "1.0")
from gi.repository import Gst, GLib

import pyds

RTSP_URL = "rtsp://host.docker.internal:8554/traffic"
API_URL = "http://host.docker.internal:8000/detections"

INFER_CONFIG = "/workspace/configs/config_infer_primary.txt"
TRACKER_CONFIG = "/workspace/configs/config_tracker_IOU.yml"

CAMERA_ID = "camera_01"
SEND_INTERVAL = 5

CLASS_NAMES = {
    0: "car",
    1: "bicycle"
}

UNTRACKED_ID = getattr(pyds, "UNTRACKED_OBJECT_ID", 0xFFFFFFFFFFFFFFFF)

event_queue = queue.Queue(maxsize=500)
last_sent = {}


def api_worker():
    while True:
        event = event_queue.get()

        try:
            data = json.dumps(event).encode("utf-8")
            request = urllib.request.Request(
                API_URL,
                data=data,
                headers={"Content-Type": "application/json"},
                method="POST"
            )

            with urllib.request.urlopen(request, timeout=5) as response:
                print("Database API response:", response.read().decode())

        except Exception as error:
            print("API error:", error)

        finally:
            event_queue.task_done()


def metadata_probe(pad, info, user_data):
    gst_buffer = info.get_buffer()

    if not gst_buffer:
        return Gst.PadProbeReturn.OK

    batch_meta = pyds.gst_buffer_get_nvds_batch_meta(hash(gst_buffer))

    if not batch_meta:
        return Gst.PadProbeReturn.OK

    frame_list = batch_meta.frame_meta_list

    while frame_list:
        try:
            frame_meta = pyds.NvDsFrameMeta.cast(frame_list.data)
            object_list = frame_meta.obj_meta_list
        except StopIteration:
            break

        while object_list:
            try:
                obj_meta = pyds.NvDsObjectMeta.cast(object_list.data)
            except StopIteration:
                break

            class_id = int(obj_meta.class_id)
            track_id = int(obj_meta.object_id)

            if class_id in CLASS_NAMES and track_id != UNTRACKED_ID:
                now = time.monotonic()

                if now - last_sent.get(track_id, 0) >= SEND_INTERVAL:
                    event = {
                        "vehicle_type": CLASS_NAMES[class_id],
                        "confidence": float(obj_meta.confidence),
                        "track_id": track_id,
                        "camera_id": CAMERA_ID,
                        "timestamp": datetime.now(timezone.utc).isoformat()
                    }

                    try:
                        event_queue.put_nowait(event)
                        last_sent[track_id] = now
                        print("Detected:", event)
                    except queue.Full:
                        print("Warning: API queue is full")

            try:
                object_list = object_list.next
            except StopIteration:
                break

        try:
            frame_list = frame_list.next
        except StopIteration:
            break

    return Gst.PadProbeReturn.OK


def source_pad_added(source, new_pad, streammux):
    caps = new_pad.get_current_caps()

    if not caps:
        caps = new_pad.query_caps(None)

    if not caps or caps.get_size() == 0:
        return

    media_type = caps.get_structure(0).get_name()

    if not media_type.startswith("video/"):
        return

    sink_pad = streammux.request_pad_simple("sink_0")

    if sink_pad and not sink_pad.is_linked():
        result = new_pad.link(sink_pad)
        print("RTSP video pad link:", result)


def main():
    Gst.init(None)

    threading.Thread(target=api_worker, daemon=True).start()

    pipeline = Gst.Pipeline.new("vehicle-analytics")

    source = Gst.ElementFactory.make("uridecodebin", "source")
    streammux = Gst.ElementFactory.make("nvstreammux", "streammux")
    pgie = Gst.ElementFactory.make("nvinfer", "primary-inference")
    tracker = Gst.ElementFactory.make("nvtracker", "tracker")
    converter = Gst.ElementFactory.make("nvvideoconvert", "converter")
    osd = Gst.ElementFactory.make("nvdsosd", "osd")
    sink = Gst.ElementFactory.make("fakesink", "sink")

    elements = [source, streammux, pgie, tracker, converter, osd, sink]

    if any(element is None for element in elements):
        print("ERROR: Could not create all pipeline elements")
        return

    for element in elements:
        pipeline.add(element)

    source.set_property("uri", RTSP_URL)

    streammux.set_property("batch-size", 1)
    streammux.set_property("width", 640)
    streammux.set_property("height", 480)
    streammux.set_property("batched-push-timeout", 40000)
    streammux.set_property("live-source", 1)

    pgie.set_property("config-file-path", INFER_CONFIG)

    tracker.set_property("tracker-width", 640)
    tracker.set_property("tracker-height", 384)
    tracker.set_property("gpu-id", 0)
    tracker.set_property(
        "ll-lib-file",
        "/opt/nvidia/deepstream/deepstream/lib/libnvds_nvmultiobjecttracker.so"
    )
    tracker.set_property("ll-config-file", TRACKER_CONFIG)
    tracker.set_property("display-tracking-id", True)

    sink.set_property("sync", False)
    sink.set_property("async", False)

    source.connect("pad-added", source_pad_added, streammux)

    pipeline_elements = [streammux, pgie, tracker, converter, osd, sink]

    for index in range(len(pipeline_elements) - 1):
        if not pipeline_elements[index].link(pipeline_elements[index + 1]):
            print(
                "ERROR: Could not link",
                pipeline_elements[index].get_name(),
                "to",
                pipeline_elements[index + 1].get_name()
            )
            return

    tracker_pad = tracker.get_static_pad("src")
    tracker_pad.add_probe(
        Gst.PadProbeType.BUFFER,
        metadata_probe,
        None
    )

    loop = GLib.MainLoop()
    bus = pipeline.get_bus()
    bus.add_signal_watch()

    def on_message(bus, message, loop):
        if message.type == Gst.MessageType.ERROR:
            error, debug = message.parse_error()
            print("Pipeline error:", error)
            print("Debug:", debug)
            loop.quit()
        elif message.type == Gst.MessageType.EOS:
            print("End of stream")
            loop.quit()

    bus.connect("message", on_message, loop)

    print("Starting vehicle metadata pipeline...")
    print("RTSP:", RTSP_URL)
    print("API:", API_URL)

    result = pipeline.set_state(Gst.State.PLAYING)

    if result == Gst.StateChangeReturn.FAILURE:
        print("ERROR: Pipeline could not start")
        pipeline.set_state(Gst.State.NULL)
        return

    try:
        loop.run()
    except KeyboardInterrupt:
        print("Stopping pipeline...")

    pipeline.set_state(Gst.State.NULL)
    print("Pipeline stopped")


if __name__ == "__main__":
    main()
