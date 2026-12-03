# DeepStream Video Analytics Pipeline

## Project Objective
Build a GPU-accelerated video analytics application using NVIDIA DeepStream 8.0.

## Pipeline Architecture

1. Video Source - Reads video from a file or camera.
2. Stream Muxer (nvstreammux) - Batches video frames.
3. AI Inference (nvinfer) - Detects objects using a neural network.
4. Object Tracker (nvtracker) - Tracks detected objects across frames.
5. Video Converter (nvvideoconvert) - Converts video formats.
6. On-Screen Display (nvdsosd) - Draws bounding boxes and labels.
7. Output Sink - Displays or saves processed video.

## Technologies
- NVIDIA DeepStream 8.0
- GStreamer
- NVIDIA CUDA and GPU acceleration
- Docker
- Python
- OpenCV
- Ubuntu 24.04 on WSL2

## Expected Output
A processed video showing detected objects, bounding boxes,
object labels, and tracking information.

## Implementation Status
Pipeline architecture documented.
Actual DeepStream execution pending container verification.
