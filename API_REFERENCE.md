# ALPR FastAPI - API Reference

## Base URL

```
http://localhost:8000/api/v1
```

Add header for all protected endpoints:
```
X-API-Key: your-api-key
```

## Authentication

### Required Headers

```
X-API-Key: your-api-key
```

### Rate Limiting

- **Limit**: 100 requests per 60 seconds
- **Status Code**: 429 (Too Many Requests) when exceeded

## Endpoints Summary

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | /health | Health check | ✗ |
| POST | /api/v1/detect/image | Detect in image | ✓ |
| POST | /api/v1/detect/video | Upload video | ✓ |
| GET | /api/v1/jobs/{job_id} | Check job status | ✓ |
| GET | /api/v1/results/{job_id} | Get results | ✓ |
| DELETE | /api/v1/jobs/{job_id} | Cancel job | ✓ |

## Detailed Endpoints

### 1. Health Check

```
GET /health
```

#### Response

```json
{
  "status": "healthy",
  "message": "Service is running",
  "version": "1.0.0",
  "models_loaded": true
}
```

#### Status Code
- `200 OK`

---

### 2. Image Detection

```
POST /api/v1/detect/image
```

#### Request

**Parameters:**
- `file` (FormData): Image file
  - Accepted formats: JPEG, PNG, BMP
  - Max size: 100MB (configurable)

**Headers:**
- `X-API-Key`: API key

#### Example Request

```bash
curl -X POST "http://localhost:8000/api/v1/detect/image" \
  -H "X-API-Key: test-key" \
  -F "file=@car.jpg"
```

#### Response

```json
{
  "status": "success",
  "message": "Detected 2 vehicles with license plates",
  "vehicles": [
    {
      "track_id": 0,
      "bbox": {
        "x1": 100.5,
        "y1": 150.2,
        "x2": 400.8,
        "y2": 500.3
      },
      "confidence": 0.95,
      "license_plate": {
        "bbox": {
          "x1": 150.2,
          "y1": 450.5,
          "x2": 350.8,
          "y2": 480.1
        },
        "text": "AB12CDE",
        "confidence": 0.89,
        "bbox_confidence": 0.94
      }
    }
  ],
  "processing_time_seconds": 1.234
}
```

#### Status Codes
- `200 OK` - Success
- `400 Bad Request` - Invalid image format
- `413 Payload Too Large` - File exceeds size limit
- `500 Internal Server Error` - Processing error

---

### 3. Video Upload & Processing

```
POST /api/v1/detect/video
```

#### Request

**Parameters:**
- `file` (FormData): Video file
  - Accepted formats: MP4, AVI, MOV, MKV
  - Max size: 100MB (configurable)

**Headers:**
- `X-API-Key`: API key

#### Example Request

```bash
curl -X POST "http://localhost:8000/api/v1/detect/video" \
  -H "X-API-Key: test-key" \
  -F "file=@traffic.mp4"
```

#### Response

```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "pending",
  "message": "Video uploaded successfully. Processing started.",
  "created_at": "2023-01-15T10:30:00.123456"
}
```

#### Status Codes
- `200 OK` - Job created, processing started
- `400 Bad Request` - Invalid video format
- `413 Payload Too Large` - File exceeds size limit
- `500 Internal Server Error` - Upload error

---

### 4. Check Job Status

```
GET /api/v1/jobs/{job_id}
```

#### Path Parameters
- `job_id`: Job UUID (from video upload response)

#### Headers
- `X-API-Key`: API key

#### Example Request

```bash
curl "http://localhost:8000/api/v1/jobs/550e8400-e29b-41d4-a716-446655440000" \
  -H "X-API-Key: test-key"
```

#### Response

```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "processing",
  "progress_percent": 45,
  "total_frames": 1000,
  "processed_frames": 450,
  "estimated_time_remaining_seconds": 123.5
}
```

#### Status Values
- `pending` - Waiting to start
- `processing` - Currently processing
- `completed` - Finished successfully
- `failed` - Error occurred
- `cancelled` - Cancelled by user

#### Status Codes
- `200 OK` - Job found
- `404 Not Found` - Job doesn't exist

---

### 5. Get Results

```
GET /api/v1/results/{job_id}
```

#### Path Parameters
- `job_id`: Job UUID

#### Query Parameters
- `format` (optional): `json` (default) or `csv`

#### Headers
- `X-API-Key`: API key

#### Example Request

```bash
# Get JSON results
curl "http://localhost:8000/api/v1/results/550e8400-e29b-41d4-a716-446655440000" \
  -H "X-API-Key: test-key"

# Get CSV results
curl "http://localhost:8000/api/v1/results/550e8400-e29b-41d4-a716-446655440000?format=csv" \
  -H "X-API-Key: test-key" \
  -o results.csv
```

#### Response (JSON)

```json
{
  "status": "success",
  "total_frames": 100,
  "total_vehicles": 25,
  "total_license_plates": 23,
  "frames": [
    {
      "frame_number": 0,
      "vehicles": [
        {
          "track_id": 1,
          "bbox": {"x1": 10, "y1": 20, "x2": 100, "y2": 150},
          "confidence": 0.92,
          "license_plate": {
            "bbox": {"x1": 30, "y1": 120, "x2": 80, "y2": 140},
            "text": "XY98LOL",
            "confidence": 0.85,
            "bbox_confidence": 0.91
          }
        }
      ]
    }
  ]
}
```

#### Status Codes
- `200 OK` - Results found
- `400 Bad Request` - Job still processing
- `404 Not Found` - Job doesn't exist or results unavailable

---

### 6. Cancel Job

```
DELETE /api/v1/jobs/{job_id}
```

#### Path Parameters
- `job_id`: Job UUID

#### Headers
- `X-API-Key`: API key

#### Example Request

```bash
curl -X DELETE "http://localhost:8000/api/v1/jobs/550e8400-e29b-41d4-a716-446655440000" \
  -H "X-API-Key: test-key"
```

#### Response

```json
{
  "status": "success",
  "message": "Job 550e8400-e29b-41d4-a716-446655440000 cancelled"
}
```

#### Status Codes
- `200 OK` - Job cancelled
- `400 Bad Request` - Cannot cancel completed job
- `404 Not Found` - Job doesn't exist

---

## Error Responses

### Format

```json
{
  "detail": "Error description"
}
```

### Common Errors

#### 400 Bad Request
```json
{
  "detail": "Invalid image format. Allowed: {'jpeg', 'jpg', 'png', 'bmp'}"
}
```

#### 401 Unauthorized
```json
{
  "detail": "Missing API key. Use X-API-Key header."
}
```

#### 404 Not Found
```json
{
  "detail": "Job abc123 not found"
}
```

#### 429 Too Many Requests
```json
{
  "detail": "Rate limit exceeded. Please try again later. (0 requests remaining)"
}
```

#### 500 Internal Server Error
```json
{
  "detail": "Error processing image: [error details]"
}
```

---

## Data Models

### Vehicle

```
{
  "track_id": int          # Vehicle tracking ID
  "bbox": BoundingBox      # Vehicle bounding box
  "confidence": float      # Detection confidence 0-1
  "license_plate": LicensePlate | null
}
```

### LicensePlate

```
{
  "bbox": BoundingBox      # License plate bounding box
  "text": str              # Recognized text (e.g., "AB12CDE")
  "confidence": float      # OCR confidence 0-1
  "bbox_confidence": float # Detection confidence 0-1
}
```

### BoundingBox

```
{
  "x1": float              # Top-left x coordinate
  "y1": float              # Top-left y coordinate
  "x2": float              # Bottom-right x coordinate
  "y2": float              # Bottom-right y coordinate
}
```

---

## WebSocket Endpoints

### Real-time Frame Processing

```
WS /ws/stream
```

#### Connection Events

**Connect**
```json
{
  "status": "connected",
  "message": "Connected to ALPR stream processing"
}
```

**Send Frame**
```json
{
  "type": "frame",
  "frame": "base64_encoded_image_data"
}
```

**Receive Results**
```json
{
  "type": "detections",
  "vehicles_detected": 2,
  "vehicles": [...]
}
```

---

## Examples

### Python Client

```python
import requests

# Image detection
response = requests.post(
    "http://localhost:8000/api/v1/detect/image",
    files={"file": open("car.jpg", "rb")},
    headers={"X-API-Key": "test-key"}
)
print(response.json())

# Video upload
response = requests.post(
    "http://localhost:8000/api/v1/detect/video",
    files={"file": open("video.mp4", "rb")},
    headers={"X-API-Key": "test-key"}
)
job_id = response.json()["job_id"]

# Check status
response = requests.get(
    f"http://localhost:8000/api/v1/jobs/{job_id}",
    headers={"X-API-Key": "test-key"}
)
print(response.json())
```

### JavaScript Client

```javascript
// Image detection
const formData = new FormData();
formData.append("file", fileInput.files[0]);

const response = await fetch(
  "http://localhost:8000/api/v1/detect/image",
  {
    method: "POST",
    headers: {"X-API-Key": "test-key"},
    body: formData
  }
);
const data = await response.json();
console.log(data);
```

---

## Versioning

Current API version: `v1`

Future versions will be available at `/api/v2`, `/api/v3`, etc.
