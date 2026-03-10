"""
Pydantic models for request/response validation
"""
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum


class JobStatus(str, Enum):
    """Enum for job processing status"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class BoundingBox(BaseModel):
    """Bounding box coordinates"""
    x1: float = Field(..., description="Top-left x coordinate")
    y1: float = Field(..., description="Top-left y coordinate")
    x2: float = Field(..., description="Bottom-right x coordinate")
    y2: float = Field(..., description="Bottom-right y coordinate")


class LicensePlate(BaseModel):
    """License plate detection result"""
    bbox: BoundingBox
    text: str = Field(..., description="Recognized license plate text")
    confidence: float = Field(..., ge=0, le=1, description="OCR confidence score")
    bbox_confidence: float = Field(..., ge=0, le=1, description="Detection confidence score")


class Vehicle(BaseModel):
    """Vehicle detection result"""
    track_id: int = Field(..., description="Vehicle tracking ID")
    bbox: BoundingBox
    confidence: float = Field(..., ge=0, le=1, description="Detection confidence score")
    license_plate: Optional[LicensePlate] = None


class FrameDetections(BaseModel):
    """Detections for a single frame"""
    frame_number: int
    vehicles: List[Vehicle] = []


class DetectionResponse(BaseModel):
    """Response model for detection results"""
    status: str = "success"
    total_frames: int = 0
    total_vehicles: int = 0
    total_license_plates: int = 0
    frames: List[FrameDetections] = []
    processing_time_seconds: Optional[float] = None


class ImageUploadResponse(BaseModel):
    """Response for image upload and detection"""
    status: str = "success"
    message: str
    vehicles: List[Vehicle] = []
    processing_time_seconds: float


class JobResponse(BaseModel):
    """Response for job creation/status"""
    job_id: str = Field(..., description="Unique job identifier")
    status: JobStatus = JobStatus.PENDING
    message: str = "Job created successfully"
    created_at: Optional[str] = None
    completed_at: Optional[str] = None
    progress_percent: int = 0


class JobStatusResponse(BaseModel):
    """Response for job status check"""
    job_id: str
    status: JobStatus
    progress_percent: int = 0
    total_frames: int = 0
    processed_frames: int = 0
    estimated_time_remaining_seconds: Optional[float] = None
    error_message: Optional[str] = None


class VideoUploadRequest(BaseModel):
    """Request model for video upload"""
    description: Optional[str] = None


class BatchDetectionRequest(BaseModel):
    """Request for batch processing"""
    files: List[str] = Field(..., description="List of file paths or URLs")
    skip_frames: int = Field(1, ge=1, description="Process every Nth frame")


class ResultsExportRequest(BaseModel):
    """Request model for exporting results"""
    format: str = Field("json", description="Export format: json or csv")
    include_images: bool = False


class HealthResponse(BaseModel):
    """Health check response"""
    status: str = "healthy"
    message: str = "Service is running"
    version: str
    models_loaded: bool = False


class ErrorResponse(BaseModel):
    """Error response model"""
    status: str = "error"
    message: str
    error_code: Optional[str] = None
    details: Optional[Dict[str, Any]] = None
