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
import cv2
import numpy as np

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


def estimate_vehicle_color(frame, rect_params):
    """Estimate a vehicle's dominant colour from its bounding-box pixels."""

    frame_height, frame_width = frame.shape[:2]

    # Use the central part of the bounding box to reduce background pixels.
    left = int(rect_params.left + rect_params.width * 0.20)
    right = int(rect_params.left + rect_params.width * 0.80)
    top = int(rect_params.top + rect_params.height * 0.20)
    bottom = int(rect_params.top + rect_params.height * 0.85)

    left = max(0, min(left, frame_width))
    right = max(0, min(right, frame_width))
    top = max(0, min(top, frame_height))
    bottom = max(0, min(bottom, frame_height))

    if right - left < 8 or bottom - top < 8:
        return "Unknown"

    roi = frame[top:bottom, left:right]

    if roi.size == 0:
        return "Unknown"

    hsv = cv2.cvtColor(roi, cv2.COLOR_RGB2HSV)
    pixels = hsv.reshape(-1, 3)

    hue = pixels[:, 0]
    saturation = pixels[:, 1]
    value = pixels[:, 2]

    labels = np.full(len(pixels), "Unknown", dtype=object)

    # Black, white, silver and gray.
    labels[(value < 55)] = "black"
    labels[(saturation < 35) & (value >= 190)] = "white"
    labels[(saturation < 35) & (value >= 125) & (value < 190)] = "silver"
    labels[(saturation < 35) & (value >= 55) & (value < 125)] = "gray"

    # Coloured vehicle pixels.
    colorful = saturation >= 35

    labels[colorful & ((hue < 10) | (hue >= 170))] = "red"
    labels[colorful & (hue >= 10) & (hue < 25) & (value < 140)] = "brown"
    labels[colorful & (hue >= 10) & (hue < 25) & (value >= 140)] = "orange"
    labels[colorful & (hue >= 25) & (hue < 35)] = "yellow"
    labels[colorful & (hue >= 35) & (hue < 85)] = "green"
    labels[colorful & (hue >= 85) & (hue < 130)] = "blue"
    labels[colorful & (hue >= 130) & (hue < 170)] = "purple"

    colors, counts = np.unique(labels, return_counts=True)
    best_index = int(np.argmax(counts))

    # Avoid reporting a colour when too few pixels agree.
    if counts[best_index] / len(labels) < 0.15:
        return "Unknown"

    result = str(colors[best_index])
    return result if result != "Unknown" else "Unknown"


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

        # Read this video frame once. The pipeline supplies RGBA
        # with unified memory for x86_64.
        frame = None
        try:
            frame = pyds.get_nvds_buf_surface(
                hash(gst_buffer),
                int(frame_meta.batch_id)
            )
        except Exception as error:
            print("Frame access error:", error)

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

                    vehicle_color = "Unknown"

                    # Class 0 is car in the current detector configuration.
                    if class_id == 0 and frame is not None:
                        try:
                            vehicle_color = estimate_vehicle_color(
                                frame,
                                obj_meta.rect_params
                            )
                        except Exception as error:
                            print("Colour estimation error:", error)

                    event = {
                        "vehicle_type": CLASS_NAMES[class_id],
                        "vehicle_color": vehicle_color,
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
    capsfilter = Gst.ElementFactory.make("capsfilter", "rgba-caps")
    osd = Gst.ElementFactory.make("nvdsosd", "osd")
    post_converter = Gst.ElementFactory.make("nvvideoconvert", "encoder-converter")
    encoder_caps = Gst.ElementFactory.make("capsfilter", "encoder-caps")
    encoder = Gst.ElementFactory.make("nvv4l2h264enc", "h264-encoder")
    parser = Gst.ElementFactory.make("h264parse", "h264-parser")
    sink = Gst.ElementFactory.make("rtspclientsink", "rtsp-output")

    elements = [source, streammux, pgie, tracker, converter, capsfilter, osd, post_converter, encoder_caps, encoder, parser, sink]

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

    converter.set_property("nvbuf-memory-type", 3)
    capsfilter.set_property(
        "caps",
        Gst.Caps.from_string("video/x-raw(memory:NVMM), format=RGBA")
    )

    tracker.set_property("tracker-width", 640)
    tracker.set_property("tracker-height", 384)
    tracker.set_property("gpu-id", 0)
    tracker.set_property(
        "ll-lib-file",
        "/opt/nvidia/deepstream/deepstream/lib/libnvds_nvmultiobjecttracker.so"
    )
    tracker.set_property("ll-config-file", TRACKER_CONFIG)
    tracker.set_property("display-tracking-id", True)

    encoder_caps.set_property(
        "caps",
        Gst.Caps.from_string("video/x-raw(memory:NVMM), format=NV12")
    )
    encoder.set_property("bitrate", 4000000)
    encoder.set_property("iframeinterval", 30)
    encoder.set_property("insert-sps-pps", True)
    sink.set_property("location", "rtsp://host.docker.internal:8554/annotated")

    source.connect("pad-added", source_pad_added, streammux)

    pipeline_elements = [
        streammux, pgie, tracker, converter, capsfilter, osd,
        post_converter, encoder_caps, encoder, parser, sink
    ]

    for index in range(len(pipeline_elements) - 1):
        if not pipeline_elements[index].link(pipeline_elements[index + 1]):
            print(
                "ERROR: Could not link",
                pipeline_elements[index].get_name(),
                "to",
                pipeline_elements[index + 1].get_name()
            )
            return

    tracker_pad = capsfilter.get_static_pad("src")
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
