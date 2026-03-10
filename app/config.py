"""
Configuration settings for the ALPR FastAPI application
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
UPLOAD_DIR = BASE_DIR / "uploads"
RESULTS_DIR = BASE_DIR / "results"
MODELS_DIR = BASE_DIR / "models"

# Create directories if they don't exist
UPLOAD_DIR.mkdir(exist_ok=True)
RESULTS_DIR.mkdir(exist_ok=True)
MODELS_DIR.mkdir(exist_ok=True)

# Model paths
COCO_MODEL = os.getenv("COCO_MODEL_PATH", "yolov8n.pt")
LICENSE_PLATE_MODEL = os.getenv("LICENSE_PLATE_MODEL_PATH", "license_plate_detector.pt")
SAMPLE_VIDEO = os.getenv("SAMPLE_VIDEO_PATH", "sample.mp4")

# API settings
API_TITLE = "Automatic License Plate Recognition API"
API_VERSION = "1.0.0"
API_DESCRIPTION = "FastAPI-based service for detecting and recognizing license plates in images and videos"

# Server settings
HOST = os.getenv("HOST", "127.0.0.1")
PORT = int(os.getenv("PORT", 8000))
DEBUG = os.getenv("DEBUG", "False").lower() == "true"

# YOLO settings
GPU_ENABLED = os.getenv("GPU_ENABLED", "False").lower() == "true"
CONFIDENCE_THRESHOLD = float(os.getenv("CONFIDENCE_THRESHOLD", 0.5))

# File upload settings
MAX_UPLOAD_SIZE = int(os.getenv("MAX_UPLOAD_SIZE", 100 * 1024 * 1024))  # 100MB default
ALLOWED_IMAGE_FORMATS = {"jpeg", "jpg", "png", "bmp"}
ALLOWED_VIDEO_FORMATS = {"mp4", "avi", "mov", "mkv"}

# Processing settings
OCR_USE_GPU = os.getenv("OCR_USE_GPU", "False").lower() == "true"
BATCH_SIZE = int(os.getenv("BATCH_SIZE", 1))

# Logging settings
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
