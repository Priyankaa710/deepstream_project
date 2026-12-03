
# Milestone 0 - Environment Setup

## System Environment
- OS: Windows 11
- Linux: Ubuntu 24.04 LTS
- WSL: WSL2
- GPU: NVIDIA GeForce GTX 1650 (4GB)
- CPU: 12 logical processors
- RAM: Approximately 7.34 GB

## Development Tools
- Docker Engine: 29.10.1
- Docker Compose: 5.8.1
- NVIDIA Container Toolkit: 1.20.2
- Python: 3.12.3
- Git: 2.43.0
- DeepStream SDK: 8.0.0
- CUDA Runtime: 12.8
- TensorRT: 10.9
- VS Code with WSL

## Completed Tasks
- WSL2 configured
- Ubuntu 24.04 installed
- NVIDIA GPU verified inside WSL
- Docker installed and tested
- NVIDIA Container Toolkit configured
- GPU access inside Docker verified
- GitHub repository created and connected
- Project folder structure created
- Python virtual environment created
- Python requirements configured
- DeepStream 8.0 Docker image downloaded
- DeepStream 8.0 version verified
- DeepStream GPU access verified
- TrafficCamNet ONNX model configured
- TensorRT engine generated successfully
- DeepStream inference pipeline executed successfully
- Sample traffic video processed
- Output video generated with object detections
- DeepStream configuration files pushed to GitHub

## Current Status
- Milestone 0 environment setup: Completed
- DeepStream 8.0 GPU inference test: Successful
- Output video: outputs/traffic_output.mp4
- TensorRT engine: models/Primary_Detector/resnet18_trafficcamnet_pruned.onnx_b1_gpu0_fp16.engine

## Notes
- GPU: NVIDIA GTX 1650 with 4GB VRAM
- TrafficCamNet classes: car, bicycle, person and road_sign
- Model and video binaries are kept locally and excluded from GitHub.

## Pending Tasks
- RTSP ingestion integration
- Live stream testing with DeepStream
