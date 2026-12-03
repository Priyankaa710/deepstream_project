from fastapi import FastAPI
from pydantic import BaseModel
from datetime import datetime
from pymongo import MongoClient

# Connect to MongoDB
client = MongoClient("mongodb://localhost:27017/")

# Select database and collection
db = client["traffic_monitoring"]
detections_collection = db["detections"]

# Create FastAPI application
app = FastAPI(
    title="AI Traffic Monitoring System",
    description="Backend API for DeepStream traffic detection",
    version="1.0.0"
)

# Define detection data structure
class Detection(BaseModel):
    vehicle_type: str
    confidence: float
    timestamp: datetime

# Home API
@app.get("/")
def home():
    return {
        "message": "AI Traffic Monitoring Backend is running!",
        "status": "success"
    }

# Health check API
@app.get("/health")
def health_check():
    try:
        client.admin.command("ping")
        return {"status": "healthy", "database": "connected"}
    except Exception as error:
        return {"status": "unhealthy", "error": str(error)}

# Save detection in MongoDB
@app.post("/detections")
def add_detection(detection: Detection):

    result = detections_collection.insert_one(
        detection.model_dump()
    )

    return {
        "message": "Detection saved successfully",
        "id": str(result.inserted_id),
        "detection": detection
    }

# Get all detection records
@app.get("/detections")
def get_detections():

    records = list(detections_collection.find())

    # Convert MongoDB ObjectId into string
    for record in records:
        record["_id"] = str(record["_id"])

    return {
        "total_detections": len(records),
        "records": records
    }
