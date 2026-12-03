# Milestone 1 - RTSP Video Ingestion

## Objective
Set up real-time video streaming using MediaMTX, FFmpeg and DeepStream 8.0.

## Tools
- MediaMTX: v1.22.1
- FFmpeg: 6.1.1
- DeepStream SDK: 8.0
- Docker with NVIDIA GPU access
- VLC Media Player

## Implementation
- Started MediaMTX RTSP server.
- Published sample traffic video using FFmpeg.
- RTSP URL: rtsp://localhost:8554/traffic
- Configured DeepStream to receive the RTSP stream.
- Connected Docker container to the WSL host.
- Loaded the TrafficCamNet TensorRT engine.
- Performed object detection on the incoming video.

## Verification
- RTSP streaming verified in VLC.
- DeepStream pipeline started successfully.
- Object detection ran at approximately 30 FPS.
- Bounding boxes visually verified in the output video.
- Output: outputs/traffic_output.mp4
- Output file size: approximately 44 MB.

## Status
Milestone 1: Completed successfully.
