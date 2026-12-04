import os
from datetime import datetime, timezone

import psycopg
from psycopg.rows import dict_row
from dotenv import load_dotenv
from fastapi import FastAPI
from pydantic import BaseModel

# Load database credentials from .env
load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

app = FastAPI(
    title="AI Traffic Monitoring System",
    description="DeepStream vehicle analytics API",
    version="2.0.0"
)


# Connect to PostgreSQL
def get_connection():
    if not DATABASE_URL:
        raise RuntimeError("DATABASE_URL is not configured")

    return psycopg.connect(
        DATABASE_URL,
        row_factory=dict_row
    )


# Detection data received by the API
class Detection(BaseModel):
    vehicle_type: str
    confidence: float
    timestamp: datetime | None = None
    vehicle_color: str | None = None
    track_id: int | None = None
    event_type: str = "detection"
    direction: str | None = None
    camera_id: str | None = None


@app.get("/")
def home():
    return {
        "message": "AI Traffic Monitoring Backend is running!",
        "status": "success"
    }


# Check PostgreSQL connection
@app.get("/health")
def health_check():
    try:
        with get_connection() as conn:
            conn.execute("SELECT 1")

        return {
            "status": "healthy",
            "database": "PostgreSQL connected"
        }

    except Exception as error:
        return {
            "status": "unhealthy",
            "error": str(error)
        }


# Save a detection event in PostgreSQL
@app.post("/detections")
def add_detection(detection: Detection):

    detected_at = detection.timestamp or datetime.now(timezone.utc)

    with get_connection() as conn:
        result = conn.execute(
            """
            INSERT INTO detection_events
            (object_class, confidence, vehicle_color, track_id,
             event_type, direction, camera_id, detected_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING id
            """,
            (
                detection.vehicle_type,
                detection.confidence,
                detection.vehicle_color,
                detection.track_id,
                detection.event_type,
                detection.direction,
                detection.camera_id,
                detected_at
            )
        )

        record = result.fetchone()

    return {
        "message": "Detection saved successfully",
        "id": record["id"]
    }


# Get recent detection events
@app.get("/detections")
def get_detections():

    with get_connection() as conn:
        total = conn.execute(
            "SELECT COUNT(*) AS total FROM detection_events"
        ).fetchone()["total"]

        records = conn.execute(
            """
            SELECT * FROM detection_events
            ORDER BY detected_at DESC
            LIMIT 100
            """
        ).fetchall()

    return {
        "total_detections": total,
        "records": records
    }
