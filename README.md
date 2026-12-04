# 🚦 AI-Based Real-Time Traffic Monitoring System

A real-time computer vision application that analyzes traffic video, detects and tracks road objects, and presents detection information through a web dashboard.

Built with **NVIDIA DeepStream 8.0, TrafficCamNet, FastAPI, PostgreSQL, React and MediaMTX**.

---

## 📌 Project Overview

This project demonstrates an end-to-end traffic analytics pipeline.

A traffic video is streamed over RTSP and processed by NVIDIA DeepStream. The pipeline detects road objects and tracks them across frames. Detection metadata is sent to a FastAPI backend and stored in PostgreSQL. A React dashboard displays the available detection information and live input stream.

The goal is to bring video processing, backend services, database storage and frontend visualization together in one application.

## 🏗️ System Architecture

```text
       Traffic Video
             |
             v
       FFmpeg Publisher
             |
             v
          MediaMTX
             |
             v
    NVIDIA DeepStream 8.0
      |              |
      |              v
      |        Object Tracking
      |              |
      v              v
       Detection Metadata
             |
             v
         FastAPI
             |
             v
        PostgreSQL
             |
             v
       React Dashboard

    Annotated RTSP Output
       (/annotated)
    Configured - Pending Verification
```

## ✨ Key Features

- RTSP-based traffic video ingestion.
- Vehicle and road-object detection using TrafficCamNet.
- Object tracking using the IOU tracker.
- Detection metadata extraction.
- Confidence score and track ID information.
- Estimated vehicle colour information.
- REST API built with FastAPI.
- Detection event storage using PostgreSQL.
- React-based dashboard for viewing detection information.
- MediaMTX integration for RTSP streaming.

## 🧰 Technology Stack

| Component | Technology |
|---|---|
| Video Analytics | NVIDIA DeepStream 8.0 |
| Object Detection | TrafficCamNet |
| Inference Engine | TensorRT |
| Video Pipeline | GStreamer, OpenCV |
| Object Tracking | IOU Tracker |
| Streaming Server | MediaMTX |
| Video Publisher | FFmpeg |
| Backend | Python, FastAPI |
| Database | PostgreSQL |
| Frontend | React, Vite |
| Containerization | Docker |
| Development Environment | Ubuntu 24.04, WSL2 |

## 📂 Project Structure

```text
deepstream_project/
├── backend/
│   └── main.py
├── configs/
│   ├── config_infer_primary.txt
│   └── config_tracker_IOU.yml
├── database/
│   └── schema.sql
├── frontend/
│   ├── src/
│   └── package.json
├── models/
│   └── Primary_Detector/
├── src/
│   └── deepstream_metadata.py
├── tools/
│   └── mediamtx.yml
├── data/
│   └── videos/
├── requirements.txt
├── Dockerfile.pyds
└── README.md
```

## ⚙️ Prerequisites

Make sure the following tools and components are available:

- Ubuntu 24.04 running through WSL2
- NVIDIA GPU with compatible drivers
- NVIDIA Container Toolkit
- Docker
- DeepStream 8.0 container environment
- Python 3
- Node.js and npm
- PostgreSQL
- FFmpeg
- MediaMTX

## 🚀 Setup and Installation

### 1. Clone the Repository

```bash
git clone https://github.com/Priyankaa710/deepstream_project.git
cd deepstream_project
```

### 2. Set Up Python Environment

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Configure the Database

Create a `.env` file in the project root:

```env
DATABASE_URL=postgresql://traffic_app:YOUR_PASSWORD@localhost:5432/traffic_monitoring
```

Replace `YOUR_PASSWORD` with your PostgreSQL password.

Create the database table:

```bash
psql -U traffic_app -d traffic_monitoring -f database/schema.sql
```

### 4. Start the Backend

From the project root:

```bash
source .venv/bin/activate
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

Backend URL: `http://localhost:8000`

API documentation: `http://localhost:8000/docs`

### 5. Start MediaMTX

Open another terminal:

```bash
cd ~/deepstream_project
./tools/mediamtx ./tools/mediamtx.yml
```

### 6. Publish the Traffic Video

Open another terminal and run:

```bash
cd ~/deepstream_project

ffmpeg -re -stream_loop -1 \
-i data/videos/sample_720p.mp4 \
-c:v libx264 -preset ultrafast -tune zerolatency \
-pix_fmt yuv420p -an \
-f rtsp -rtsp_transport tcp \
rtsp://127.0.0.1:8554/traffic
```

### 7. Run the DeepStream Pipeline

Run the configured DeepStream pipeline using the project's Docker image, GPU access and configuration files.

Input RTSP stream:

```text
rtsp://host.docker.internal:8554/traffic
```

### 8. Start the React Dashboard

Open another terminal:

```bash
cd ~/deepstream_project/frontend
npm install
npm run dev
```

Open the dashboard in your browser:

```text
http://localhost:5173
```

## 🔌 API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Check backend and database health |
| POST | `/detections` | Receive detection metadata |
| GET | `/detections` | Retrieve stored detection records |

Interactive API documentation:

`http://localhost:8000/docs`

## 📊 Detection Information

The pipeline is designed to work with detection metadata such as:

- Object or vehicle class
- Detection confidence
- Estimated vehicle colour
- Tracking ID
- Camera ID
- Detection timestamp

## 🔍 Current Implementation Status

| Module | Status |
|---|---|
| RTSP video ingestion | Implemented |
| DeepStream inference setup | Implemented |
| TrafficCamNet model loading | Verified |
| IOU object tracking configuration | Implemented |
| Metadata extraction and API integration | Implemented |
| PostgreSQL event storage | Implemented |
| React dashboard | Implemented |
| Annotated RTSP output | Configured, pending verification |

## ⚠️ Current Scope and Limitations

- The dashboard currently displays the input RTSP stream.
- Annotated video output and bounding-box display still require verification.
- Vehicle speed estimation and line-crossing analytics are not implemented.
- The current TrafficCamNet model is intended for traffic-object detection; it is not a helmet-detection model.

## 🔐 Configuration and Security

- Store database credentials in the local `.env` file.
- Do not commit passwords, certificates, model weights or private video files.
- Local environment files and generated files should remain excluded through `.gitignore`.

## 👩‍💻 Author

**Priyanka Nagare**

GitHub: [Priyankaa710](https://github.com/Priyankaa710)

---

*Developed as a real-time computer vision and traffic analytics project using NVIDIA DeepStream.*
