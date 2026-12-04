# AI-Based Real-Time Traffic Monitoring System

## Project Overview
A real-time traffic monitoring pipeline built using NVIDIA DeepStream SDK 8.0, TrafficCamNet, MediaMTX, PostgreSQL, FastAPI, and React.

The system ingests traffic video through RTSP, performs GPU-based object detection, and provides a dashboard for viewing recorded detection events.

## Technology Stack
- NVIDIA DeepStream SDK 8.0
- TrafficCamNet and TensorRT
- NVIDIA GPU, CUDA
- Docker and WSL2
- Ubuntu 24.04
- Python 3.12
- MediaMTX and FFmpeg
- FastAPI
- PostgreSQL
- React and Vite
- Git and GitHub

## Features
1. RTSP video ingestion using MediaMTX.
2. Traffic object detection using NVIDIA TrafficCamNet.
3. Bounding-box visualization.
4. DeepStream tracking configuration using IOU tracker.
5. Annotated video output configuration.
6. FastAPI REST API.
7. PostgreSQL detection event storage.
8. React dashboard with detection metrics and recent events.

## Supported TrafficCamNet Classes
- Car
- Bicycle
- Person
- Road sign

Note: The configured TrafficCamNet model detects these four classes. It is not a dedicated helmet or vehicle-colour classification model.

## Project Structure
- backend/       FastAPI backend
- configs/       DeepStream and tracker configurations
- frontend/      React dashboard
- models/        Local inference models (not committed)
- outputs/       Generated video output (not committed)
- tools/         MediaMTX local binaries (not committed)

## Requirements
- Ubuntu 24.04 on WSL2
- Docker Engine
- NVIDIA GPU with working WSL GPU support
- NVIDIA Container Toolkit
- DeepStream 8.0 container image
- Python 3.12
- Node.js and npm
- PostgreSQL

## Database Setup
Create a PostgreSQL database named traffic_monitoring and configure the detection_events table.

Set the database connection string in the project-root .env file:

DATABASE_URL=postgresql://traffic_app:YOUR_PASSWORD@localhost:5432/traffic_monitoring

Do not commit .env or database credentials.

## Run Backend
Activate the Python environment:

source .venv/bin/activate

Start the API:

uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload

API documentation:
http://localhost:8000/docs

Health endpoint:
http://localhost:8000/health

Detection endpoints:
- GET /detections
- POST /detections

## Run MediaMTX and RTSP Publisher
Start MediaMTX using the local configuration and publish a video using FFmpeg.

RTSP URL:
rtsp://localhost:8554/traffic

## Run DeepStream
Run the DeepStream container with GPU access:

docker run --rm -it \
  --device=nvidia.com/gpu=all \
  --add-host=host.docker.internal:host-gateway \
  -e LD_LIBRARY_PATH=/usr/lib/wsl/drivers/nvhm.inf_amd64_3cb6b4743249e01c \
  -v "$PWD:/workspace" \
  nvcr.io/nvidia/deepstream:8.0-triton-multiarch \
  deepstream-app -c /workspace/configs/deepstream_rtsp.txt

## Run React Dashboard
Open a second terminal:

cd frontend
npm install
npm run dev

Open the Vite URL displayed in the terminal, normally:
http://localhost:5173

The dashboard retrieves detection records from the FastAPI backend and refreshes periodically.

## Verification Performed
- NVIDIA GPU access from WSL2 and Docker.
- DeepStream 8.0 model loading and inference pipeline startup.
- MediaMTX RTSP stream verified at 1280x720, approximately 30 FPS.
- Tracker library initialization.
- PostgreSQL connection and health endpoint.
- Detection insertion and retrieval through FastAPI.
- React dashboard displaying database records.

## Current Limitations
- DeepStream metadata is not yet automatically forwarded to FastAPI/PostgreSQL. API and database insertion have been tested separately.
- Vehicle colour classification is not implemented.
- Line-crossing vehicle counting is not implemented.
- The dashboard displays stored detection events; it does not currently embed a live camera stream.
- A finalized MP4 output should be verified after a graceful DeepStream shutdown.

## Future Improvements
- Connect DeepStream metadata to the FastAPI backend.
- Implement vehicle colour classification.
- Implement line-crossing analytics and vehicle counts.
- Add a live camera stream to the dashboard.
- Add traffic analytics, alerts, and reporting.
