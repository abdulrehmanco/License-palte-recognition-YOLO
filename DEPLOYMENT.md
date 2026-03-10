# ALPR FastAPI Service - Complete Documentation

## Table of Contents
1. [Overview](#overview)
2. [Quick Start](#quick-start)
3. [Installation](#installation)
4. [Configuration](#configuration)
5. [API Endpoints](#api-endpoints)
6. [WebSocket Endpoints](#websocket-endpoints)
7. [Authentication](#authentication)
8. [Rate Limiting](#rate-limiting)
9. [Docker Deployment](#docker-deployment)
10. [Development](#development)
11. [Testing](#testing)
12. [Performance Optimization](#performance-optimization)

## Overview

ALPR (Automatic License Plate Recognition) FastAPI Service is a production-ready REST API built with FastAPI that provides:

- **Vehicle Detection**: Detects vehicles in images and videos using YOLOv8
- **License Plate Detection**: Identifies license plates within detected vehicles
- **OCR Recognition**: Extracts and recognizes license plate text using EasyOCR
- **Vehicle Tracking**: Tracks vehicles across video frames using SORT algorithm
- **Real-time Processing**: WebSocket support for live streaming
- **Job Management**: Async video processing with job tracking
- **Authentication**: API key-based security
- **Rate Limiting**: Request throttling per client
- **Database Integration**: SQLAlchemy-based persistence

## Quick Start

### Local Development

```bash
# Clone repository
git clone <repo-url>
cd Automatic-License-Plate-Recognition-using-YOLOv8-main

# Install dependencies
pip install -r requirements.txt

# Run server
python run.py
```

Visit `http://localhost:8000/docs` for interactive API documentation.

### Docker

```bash
# Build and run
docker-compose up --build

# Server will be available at http://localhost:8000
```

## Installation

### System Requirements

- Python 3.9+
- 4GB RAM minimum (8GB+ recommended for video processing)
- CUDA 11.0+ (optional, for GPU acceleration)

### Step-by-Step Installation

```bash
# 1. Create virtual environment
python -m venv venv

# 2. Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env
# Edit .env with your settings

# 5. Initialize database
python -c "from app.database import init_db; init_db()"

# 6. Run server
python run.py
```

## Configuration

### Environment Variables (.env)

```ini
# Server
HOST=0.0.0.0              # Server host
PORT=8000                 # Server port
DEBUG=False               # Debug mode

# Models
COCO_MODEL_PATH=yolov8n.pt                 # Vehicle detection model
LICENSE_PLATE_MODEL_PATH=license_plate_detector.pt  # LP detection model

# Performance
GPU_ENABLED=False         # Use GPU for inference
CONFIDENCE_THRESHOLD=0.5  # Detection confidence threshold
BATCH_SIZE=1              # Batch processing size

# OCR
OCR_USE_GPU=False         # Use GPU for OCR

# File Upload
MAX_UPLOAD_SIZE=104857600 # 100MB max file size

# Logging
LOG_LEVEL=INFO            # Logging level
```

## API Endpoints

### 1. Health Check
```
GET /health
```
Check if service is running and models are loaded.

**Response:**
```json
{
  "status": "healthy",
  "message": "Service is running",
  "version": "1.0.0",
  "models_loaded": true
}
```

### 2. Image Detection
```
POST /api/v1/detect/image
```
Detect vehicles and license plates in an image.

**Parameters:**
- `file`: Image file (JPEG, PNG, BMP)

**Headers:**
- `X-API-Key`: Your API key

**Response:**
```json
{
  "status": "success",
  "message": "Detected 2 vehicles with license plates",
  "vehicles": [
    {
      "track_id": 0,
      "bbox": {"x1": 100, "y1": 100, "x2": 300, "y2": 400},
      "confidence": 0.95,
      "license_plate": {
        "bbox": {"x1": 120, "y1": 350, "x2": 280, "y2": 380},
        "text": "AB12CDE",
        "confidence": 0.89,
        "bbox_confidence": 0.94
      }
    }
  ],
  "processing_time_seconds": 1.23
}
```

### 3. Video Upload (Async)
```
POST /api/v1/detect/video
```
Upload a video for processing. Returns immediately with job ID.

**Parameters:**
- `file`: Video file (MP4, AVI, MOV, MKV)

**Response:**
```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "pending",
  "message": "Video uploaded successfully. Processing started.",
  "created_at": "2023-01-15T10:30:00"
}
```

### 4. Check Job Status
```
GET /api/v1/jobs/{job_id}
```
Check processing status of a video job.

**Response:**
```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "processing",
  "progress_percent": 45,
  "processed_frames": 450,
  "total_frames": 1000
}
```

### 5. Get Results
```
GET /api/v1/results/{job_id}?format=json
```
Retrieve completed detection results.

**Query Parameters:**
- `format`: `json` or `csv`

**Response:**
```json
{
  "status": "success",
  "total_frames": 100,
  "total_vehicles": 25,
  "total_license_plates": 23,
  "frames": [
    {
      "frame_number": 0,
      "vehicles": [...]
    }
  ]
}
```

### 6. Cancel Job
```
DELETE /api/v1/jobs/{job_id}
```
Cancel a running or pending job.

## WebSocket Endpoints

### 1. Real-time Stream Processing
```
WS /ws/stream
```
Send individual frames for real-time processing.

**Client Message (JSON):**
```json
{
  "type": "frame",
  "frame": "base64_encoded_image_data"
}
```

**Server Response:**
```json
{
  "type": "detections",
  "vehicles_detected": 2,
  "vehicles": [...]
}
```

### 2. Video Stream Processing
```
WS /ws/video-stream
```
Stream video frames sequentially.

**Client Message:**
```json
{
  "type": "frame",
  "frame": "base64_encoded_frame"
}
```

**Server Response:**
```json
{
  "type": "frame_result",
  "frame_number": 42,
  "vehicles_detected": 1,
  "vehicles": [...]
}
```

## Authentication

### API Key Authentication

All endpoints (except `/health`) require an `X-API-Key` header:

```bash
curl -H "X-API-Key: your-api-key" http://localhost:8000/api/v1/detect/image
```

### Obtaining API Key

In production, api keys should be:
1. Generated via admin dashboard
2. Stored securely in database
3. Rotated periodically

For development, use the test key: `test-api-key-12345`

## Rate Limiting

Service implements request rate limiting:

- **Default**: 100 requests per 60 seconds per client
- **Rate Limit Headers**: Included in every response

When rate limit is exceeded:
```
HTTP 429 Too Many Requests

{
  "detail": "Rate limit exceeded. Please try again later."
}
```

## Docker Deployment

### Build Image
```bash
docker build -t alpr-api:latest .
```

### Run Container
```bash
docker run -p 8000:8000 \
  -e GPU_ENABLED=false \
  -v ./uploads:/app/uploads \
  -v ./results:/app/results \
  alpr-api:latest
```

### Docker Compose
```bash
docker-compose up -d
```

### Environment Variables in Docker

```bash
docker run -p 8000:8000 \
  -e HOST=0.0.0.0 \
  -e PORT=8000 \
  -e GPU_ENABLED=false \
  -e LOG_LEVEL=INFO \
  alpr-api:latest
```

## Development

### Project Structure

```
├── app/
│   ├── main.py                 # FastAPI app
│   ├── config.py              # Configuration
│   ├── models.py              # Pydantic models
│   ├── database.py            # Database models
│   ├── security.py            # Auth & security
│   ├── core/
│   │   ├── alpr.py           # Core ALPR logic
│   │   └── models_loader.py  # Model management
│   ├── api/
│   │   ├── routes.py         # REST endpoints
│   │   ├── websocket_routes.py
│   │   └── dependencies.py
│   └── utils/
│       ├── util.py           # Utilities
│       └── visualize.py      # Visualization
├── tests/                     # Unit tests
├── Dockerfile                 # Container config
├── docker-compose.yml         # Multi-container setup
└── run.py                    # Entry point
```

### Adding New Endpoints

```python
from fastapi import APIRouter, Depends
from app.api.dependencies import get_alpr_processor
from app.security import verify_api_key

router = APIRouter(prefix="/api/v1")

@router.post("/your-endpoint")
async def your_endpoint(
    data: YourRequestModel,
    api_key: str = Depends(verify_api_key),
    processor = Depends(get_alpr_processor)
):
    # Your code here
    pass
```

## Testing

### Run Tests
```bash
pytest tests/
```

### Run with Coverage
```bash
pytest tests/ --cov=app --cov-report=html
```

### Test Files

- **test_api.py**: API endpoint tests
- **test_utils.py**: Utility function tests
- **conftest.py**: Test configuration & fixtures

## Performance Optimization

### Tips for Better Performance

1. **Model Selection**
   - Use YOLOv8n (nano) for speed
   - Use YOLOv8m (medium) for accuracy
   - Use YOLOv8l (large) for best accuracy

2. **GPU Acceleration**
   ```bash
   # Install GPU support
   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
   
   # Enable in .env
   GPU_ENABLED=True
   ```

3. **Batch Processing**
   - Increase `BATCH_SIZE` for multiple images
   - Useful for concurrent requests

4. **Memory Management**
   - Models are loaded once and cached
   - Cleanup temporary files automatically
   - Monitor disk space for uploads

5. **Video Processing**
   - Process every Nth frame (`skip_frames`)
   - Use lower resolution for preview
   - Split large videos into chunks

### Benchmarks

Typical performance (CPU, YOLOv8n):
- Image: 200-300ms
- Video frame: 150-200ms
- Throughput: ~5 FPS

With GPU (NVIDIA RTX 3080):
- Image: 50-75ms
- Video frame: 30-50ms
- Throughput: ~20-25 FPS

## Troubleshooting

### Issue: Models not loading
```python
# Check models exist
ls yolov8n.pt license_plate_detector.pt

# Try downloading
curl -L https://github.com/ultralytics/assets/releases/download/v0.0.0/yolov8n.pt -o yolov8n.pt
```

### Issue: Out of memory
```bash
# Reduce batch size
BATCH_SIZE=1

# Use smaller model
COCO_MODEL_PATH=yolov8n.pt  # Not yolov8x
```

### Issue: Slow processing
```bash
# Enable GPU
GPU_ENABLED=True

# Use batch processing
BATCH_SIZE=4
```

## API Usage Examples

### Python
```python
import requests

response = requests.post(
    "http://localhost:8000/api/v1/detect/image",
    files={"file": open("car.jpg", "rb")},
    headers={"X-API-Key": "test-key"}
)
results = response.json()
print(results)
```

### JavaScript
```javascript
const formData = new FormData();
formData.append("file", fileInput.files[0]);

fetch("http://localhost:8000/api/v1/detect/image", {
  method: "POST",
  headers: {"X-API-Key": "test-key"},
  body: formData
})
.then(r => r.json())
.then(data => console.log(data));
```

### cURL
```bash
curl -X POST "http://localhost:8000/api/v1/detect/image" \
  -H "X-API-Key: test-key" \
  -F "file=@car.jpg"
```

## License

This project is licensed under the MIT License - see LICENSE file for details.

## Support

For issues, questions, or suggestions:
- Open an issue on GitHub
- Check documentation at `/docs`
- Review examples in the repo
