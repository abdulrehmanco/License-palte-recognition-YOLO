"""
Database configuration and models using SQLAlchemy
"""
import logging
from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean, JSON, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

logger = logging.getLogger(__name__)

# Database configuration
DATABASE_URL = "sqlite:///./alpr_jobs.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class ProcessingJob(Base):
    """Model for storing video processing jobs"""
    __tablename__ = "processing_jobs"

    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(String(255), unique=True, index=True, nullable=False)
    file_name = Column(String(255), nullable=False)
    file_path = Column(String(512), nullable=False)
    status = Column(String(50), nullable=False, default="pending")
    created_at = Column(DateTime, default=datetime.utcnow)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    progress_percent = Column(Integer, default=0)
    total_frames = Column(Integer, nullable=True)
    processed_frames = Column(Integer, default=0)
    error_message = Column(Text, nullable=True)
    processing_time_seconds = Column(Float, nullable=True)
    total_vehicles_detected = Column(Integer, default=0)
    total_license_plates_detected = Column(Integer, default=0)


class DetectionResult(Base):
    """Model for storing individual detection results"""
    __tablename__ = "detection_results"

    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(String(255), index=True, nullable=False)
    frame_number = Column(Integer, nullable=False)
    vehicle_track_id = Column(Integer, nullable=False)
    vehicle_bbox = Column(JSON, nullable=False)  # {x1, y1, x2, y2}
    vehicle_confidence = Column(Float, nullable=False)
    license_plate_text = Column(String(50), nullable=True)
    license_plate_bbox = Column(JSON, nullable=True)  # {x1, y1, x2, y2}
    license_plate_confidence = Column(Float, nullable=True)
    detection_confidence = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class APIKey(Base):
    """Model for storing API keys for authentication"""
    __tablename__ = "api_keys"

    id = Column(Integer, primary_key=True, index=True)
    api_key = Column(String(255), unique=True, index=True, nullable=False)
    name = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_used_at = Column(DateTime, nullable=True)
    request_count = Column(Integer, default=0)


class ProcessingSession(Base):
    """Model for tracking user sessions and rate limiting"""
    __tablename__ = "processing_sessions"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(255), unique=True, index=True, nullable=False)
    api_key_id = Column(Integer, nullable=True)
    total_requests = Column(Integer, default=0)
    total_files_processed = Column(Integer, default=0)
    total_processing_time = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_activity_at = Column(DateTime, default=datetime.utcnow)


# Create all tables
def init_db():
    """Initialize database and create tables"""
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Error initializing database: {str(e)}")
        raise


def get_db():
    """Get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
