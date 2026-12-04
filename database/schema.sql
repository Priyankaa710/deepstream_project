CREATE TABLE IF NOT EXISTS detection_events (
    id BIGSERIAL PRIMARY KEY,
    object_class VARCHAR(100) NOT NULL,
    confidence DOUBLE PRECISION NOT NULL,
    vehicle_color VARCHAR(50),
    track_id BIGINT,
    event_type VARCHAR(50) DEFAULT 'detection',
    direction VARCHAR(50),
    camera_id VARCHAR(100),
    detected_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_detection_events_detected_at
ON detection_events (detected_at DESC);
