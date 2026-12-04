# AI-Based Traffic Monitoring System

## Project Overview
An AI-based traffic monitoring project using NVIDIA DeepStream SDK 8.0, computer vision and RTSP video streaming.

## Technologies
- NVIDIA DeepStream 8.0
- CUDA and NVIDIA GPU
- Docker and WSL2
- Ubuntu 24.04
- Python 3.12
- OpenCV
- FastAPI
- MongoDB
- MediaMTX
- Git and GitHub

## Main Features
1. RTSP video ingestion using MediaMTX.
2. Traffic object detection using TrafficCamNet.
3. Bounding box visualization.
4. Annotated MP4 video generation.
5. FastAPI backend.
6. MongoDB detection record storage and retrieval.

## Supported Detection Classes
- Car
- Bicycle
- Person
- Road sign

## Backend API
- GET / : Backend status
- GET /health : MongoDB connection status
- POST /detections : Save detection record
- GET /detections : Retrieve detection records

## Run Backend

Start MongoDB:
sudo systemctl start mongod

Activate Python environment:
source .venv/bin/activate

Start FastAPI:
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload

API documentation:
http://localhost:8000/docs

## RTSP
RTSP URL: rtsp://localhost:8554/traffic

## Output
Annotated video:
outputs/traffic_output.mp4

## Testing
- GPU access verified.
- DeepStream 8.0 verified.
- RTSP ingestion tested.
- Object detection tested.
- Annotated video generated and checked.
- FastAPI endpoints tested.
- MongoDB connection tested.
- Detection records inserted and retrieved.

## Current Limitation
DeepStream detection metadata is not yet automatically connected to the FastAPI/MongoDB backend. Both components have been tested separately.

## Future Improvements
- Integrate DeepStream metadata with MongoDB.
- Add vehicle counting.
- Create a traffic monitoring dashboard.
- Add real-time traffic alerts.
