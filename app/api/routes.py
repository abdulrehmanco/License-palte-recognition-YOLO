"""
API routes and endpoints for ALPR service
"""
import logging
import io
import os
import uuid
import time
import tempfile
from typing import Optional
from datetime import datetime
from fastapi import APIRouter, File, UploadFile, Depends, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse, FileResponse
import cv2
import numpy as np
from PIL import Image

from app.config import UPLOAD_DIR, RESULTS_DIR, ALLOWED_IMAGE_FORMATS, ALLOWED_VIDEO_FORMATS, MAX_UPLOAD_SIZE
from app.models import (
    DetectionResponse, 
    ImageUploadResponse, 
    JobResponse, 
    JobStatusResponse,
    JobStatus,
    HealthResponse,
    ErrorResponse,
    FrameDetections
)
from app.core.alpr import ALPRProcessor
from app.core.models_loader import models_manager
from app.api.dependencies import get_alpr_processor, check_models_loaded
from app.utils.util import write_csv

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1", tags=["detection"])

# In-memory job tracking (in production, use database)
jobs_db = {}


@router.get("/health", response_model=HealthResponse, tags=["system"])
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy",
        message="Service is running",
        version="1.0.0",
        models_loaded=models_manager.models_loaded
    )


@router.post("/detect/image", response_model=ImageUploadResponse)
async def detect_in_image(
    file: UploadFile = File(...),
    processors: ALPRProcessor = Depends(get_alpr_processor),
    models_loaded: bool = Depends(check_models_loaded)
):
    """
    Detect vehicles and license plates in an uploaded image.
    
    Args:
        file: Image file (JPEG, PNG, BMP)
        
    Returns:
        Detection results with bounding boxes and license plate text
    """
    try:
        # Validate file type
        file_ext = file.filename.split('.')[-1].lower()
        if file_ext not in ALLOWED_IMAGE_FORMATS:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid image format. Allowed: {ALLOWED_IMAGE_FORMATS}"
            )
        
        # Validate file size
        file_bytes = await file.read()
        if len(file_bytes) > MAX_UPLOAD_SIZE:
            raise HTTPException(
                status_code=413,
                detail=f"File size exceeds maximum allowed size of {MAX_UPLOAD_SIZE} bytes"
            )
        
        # Read image
        nparr = np.frombuffer(file_bytes, np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if image is None:
            raise HTTPException(status_code=400, detail="Invalid image file")
        
        # Process image
        start_time = time.time()
        vehicles = processors.process_image(image)
        processing_time = time.time() - start_time
        
        logger.info(f"Detected {len(vehicles)} vehicles in image")
        
        return ImageUploadResponse(
            status="success",
            message=f"Detected {len(vehicles)} vehicles with license plates",
            vehicles=vehicles,
            processing_time_seconds=processing_time
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing image: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing image: {str(e)}")


@router.post("/detect/video", response_model=JobResponse)
async def detect_in_video(
    file: UploadFile = File(...),
    background_tasks: BackgroundTasks = BackgroundTasks(),
    models_loaded: bool = Depends(check_models_loaded)
):
    """
    Upload a video for vehicle and license plate detection.
    Returns a job ID for tracking progress.
    
    Args:
        file: Video file (MP4, AVI, MOV, MKV)
        
    Returns:
        Job ID and processing status
    """
    try:
        # Validate file type
        file_ext = file.filename.split('.')[-1].lower()
        if file_ext not in ALLOWED_VIDEO_FORMATS:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid video format. Allowed: {ALLOWED_VIDEO_FORMATS}"
            )
        
        # Generate job ID
        job_id = str(uuid.uuid4())
        
        # Save uploaded file
        file_bytes = await file.read()
        if len(file_bytes) > MAX_UPLOAD_SIZE:
            raise HTTPException(
                status_code=413,
                detail=f"File size exceeds maximum allowed size of {MAX_UPLOAD_SIZE} bytes"
            )
        
        temp_path = UPLOAD_DIR / f"{job_id}_{file.filename}"
        with open(temp_path, 'wb') as f:
            f.write(file_bytes)
        
        # Create job record
        jobs_db[job_id] = {
            "status": JobStatus.PENDING,
            "created_at": datetime.now().isoformat(),
            "progress_percent": 0,
            "file_path": str(temp_path),
            "results": None,
            "error": None
        }
        
        # Start background processing
        background_tasks.add_task(process_video_task, job_id, str(temp_path))
        
        return JobResponse(
            job_id=job_id,
            status=JobStatus.PENDING,
            message="Video uploaded successfully. Processing started.",
            created_at=datetime.now().isoformat()
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading video: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error uploading video: {str(e)}")


@router.get("/jobs/{job_id}", response_model=JobStatusResponse)
async def get_job_status(job_id: str):
    """
    Get the status of a video processing job.
    
    Args:
        job_id: Job ID returned from /detect/video endpoint
        
    Returns:
        Current job status and progress
    """
    if job_id not in jobs_db:
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found")
    
    job = jobs_db[job_id]
    
    return JobStatusResponse(
        job_id=job_id,
        status=job["status"],
        progress_percent=job["progress_percent"],
        error_message=job.get("error")
    )


@router.get("/results/{job_id}", response_model=DetectionResponse)
async def get_results(job_id: str, format: str = "json"):
    """
    Retrieve completed detection results.
    
    Args:
        job_id: Job ID
        format: Output format (json or csv)
        
    Returns:
        Detection results in requested format
    """
    if job_id not in jobs_db:
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found")
    
    job = jobs_db[job_id]
    
    if job["status"] != JobStatus.COMPLETED:
        raise HTTPException(
            status_code=400,
            detail=f"Job is still {job['status']}. Cannot retrieve results."
        )
    
    if job["results"] is None:
        raise HTTPException(status_code=404, detail="Results not found")
    
    results = job["results"]
    
    if format.lower() == "csv":
        # Convert to CSV
        csv_path = RESULTS_DIR / f"{job_id}_results.csv"
        write_csv_from_vehicles(results, str(csv_path))
        return FileResponse(csv_path, media_type="text/csv", filename=f"{job_id}_results.csv")
    
    # Convert to response model
    frames = []
    total_vehicles = 0
    total_plates = 0
    
    for frame_num in sorted(results.keys()):
        vehicles = results[frame_num]
        total_vehicles += len(vehicles)
        total_plates += sum(1 for v in vehicles if v.license_plate)
        frames.append(FrameDetections(frame_number=frame_num, vehicles=vehicles))
    
    return DetectionResponse(
        total_frames=len(results),
        total_vehicles=total_vehicles,
        total_license_plates=total_plates,
        frames=frames
    )


@router.delete("/jobs/{job_id}")
async def cancel_job(job_id: str):
    """Cancel a processing job"""
    if job_id not in jobs_db:
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found")
    
    job = jobs_db[job_id]
    
    if job["status"] == JobStatus.COMPLETED:
        raise HTTPException(status_code=400, detail="Cannot cancel a completed job")
    
    job["status"] = JobStatus.CANCELLED
    
    # Clean up uploaded file
    if os.path.exists(job["file_path"]):
        os.remove(job["file_path"])
    
    return {"status": "success", "message": f"Job {job_id} cancelled"}


# Background task functions
def process_video_task(job_id: str, video_path: str):
    """Background task to process video"""
    try:
        processor = ALPRProcessor()
        jobs_db[job_id]["status"] = JobStatus.PROCESSING
        
        logger.info(f"Starting processing for job {job_id}")
        
        results = processor.process_video(video_path)
        
        jobs_db[job_id]["results"] = results
        jobs_db[job_id]["status"] = JobStatus.COMPLETED
        jobs_db[job_id]["completed_at"] = datetime.now().isoformat()
        jobs_db[job_id]["progress_percent"] = 100
        
        logger.info(f"Job {job_id} completed successfully")
        
    except Exception as e:
        logger.error(f"Error processing job {job_id}: {str(e)}")
        jobs_db[job_id]["status"] = JobStatus.FAILED
        jobs_db[job_id]["error"] = str(e)


def write_csv_from_vehicles(results: dict, output_path: str):
    """Write vehicle detection results to CSV"""
    with open(output_path, 'w') as f:
        f.write('frame_nmr,car_id,car_bbox,license_plate_bbox,license_plate_number,license_plate_confidence\n')
        
        for frame_num in sorted(results.keys()):
            for vehicle in results[frame_num]:
                if vehicle.license_plate:
                    car_bbox = f"[{vehicle.bbox.x1} {vehicle.bbox.y1} {vehicle.bbox.x2} {vehicle.bbox.y2}]"
                    lp_bbox = f"[{vehicle.license_plate.bbox.x1} {vehicle.license_plate.bbox.y1} {vehicle.license_plate.bbox.x2} {vehicle.license_plate.bbox.y2}]"
                    
                    f.write(f"{frame_num},{vehicle.track_id},{car_bbox},{lp_bbox},{vehicle.license_plate.text},{vehicle.license_plate.confidence}\n")
