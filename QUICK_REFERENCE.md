# Quick Reference Guide

## 🚀 Common Tasks

### Starting the Server

```bash
# Local development
python run.py

# Docker
docker-compose up -d

# With specific port
PORT=8080 python run.py
```

### API Key Management

The default test API key is: `test-api-key-12345`

To use in requests:
```bash
curl -H "X-API-Key: test-api-key-12345" http://localhost:8000/health
```

### Testing Endpoints

#### Health Check
```bash
curl http://localhost:8000/health
```

#### Detect in Image
```bash
curl -X POST "http://localhost:8000/api/v1/detect/image" \
  -H "X-API-Key: test-key" \
  -F "file=@car.jpg"
```

#### Upload Video
```bash
curl -X POST "http://localhost:8000/api/v1/detect/video" \
  -H "X-API-Key: test-key" \
  -F "file=@video.mp4"
```

#### Check Job Status
```bash
curl "http://localhost:8000/api/v1/jobs/YOUR_JOB_ID" \
  -H "X-API-Key: test-key"
```

#### Get Results
```bash
# JSON format
curl "http://localhost:8000/api/v1/results/YOUR_JOB_ID" \
  -H "X-API-Key: test-key"

# CSV format
curl "http://localhost:8000/api/v1/results/YOUR_JOB_ID?format=csv" \
  -H "X-API-Key: test-key" \
  -o results.csv
```

### Environment Configuration

Create `.env` file:
```bash
cp .env.example .env
```

Common configurations:
```ini
# Enable GPU
GPU_ENABLED=True

# Set port
PORT=8080

# Enable debug logging
LOG_LEVEL=DEBUG

# Larger files
MAX_UPLOAD_SIZE=536870912  # 512MB
```

### Running Tests

```bash
# All tests
pytest tests/

# Specific file
pytest tests/test_api.py

# With verbose output
pytest tests/ -v

# With coverage
pytest tests/ --cov=app --cov-report=html

# Specific test
pytest tests/test_api.py::test_health_check -v
```

### Docker Commands

```bash
# Build image
docker build -t alpr:latest .

# Run container
docker run -p 8000:8000 alpr:latest

# Run with docker-compose
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down

# Remove volumes
docker-compose down -v
```

### Code Quality

```bash
# Format code
black app/

# Check linting
flake8 app/

# Type checking
mypy app/

# All checks
black app/ && flake8 app/ && mypy app/
```

## 📚 File Locations

| File | Purpose |
|------|---------|
| `app/main.py` | FastAPI application |
| `app/config.py` | Configuration settings |
| `app/models.py` | Pydantic models |
| `app/database.py` | Database models |
| `app/security.py` | Auth & rate limiting |
| `app/core/alpr.py` | Core ALPR processor |
| `app/api/routes.py` | REST endpoints |
| `app/api/websocket_routes.py` | WebSocket endpoints |
| `run.py` | Server entry point |
| `requirements.txt` | Dependencies |
| `.env` | Configuration (create from .env.example) |

## 🔧 Common Configuration Changes

### Change Port
```bash
# In .env
PORT=9000

# Or environment variable
export PORT=9000
python run.py
```

### Enable GPU
```bash
# In .env
GPU_ENABLED=True
COCO_MODEL_PATH=yolov8m.pt  # Use larger model
```

### Increase File Upload Limit
```bash
# In .env
MAX_UPLOAD_SIZE=1073741824  # 1GB
```

### Change Log Level
```bash
# In .env
LOG_LEVEL=DEBUG
```

## 🐛 Troubleshooting

### Port Already in Use
```bash
# Kill process on port 8000
lsof -ti:8000 | xargs kill -9  # macOS/Linux
# Or use different port
PORT=8001 python run.py
```

### Models Not Found
```bash
# Download models
curl -L https://github.com/ultralytics/assets/releases/download/v0.0.0/yolov8n.pt \
  -o yolov8n.pt
```

### Out of Memory
```bash
# Use smaller model
COCO_MODEL_PATH=yolov8n.pt

# In .env
GPU_ENABLED=False
BATCH_SIZE=1
```

### Import Errors
```bash
# Reinstall dependencies
pip install --upgrade -r requirements.txt

# Verify installation
python -c "from app.main import app; print('OK')"
```

## 📊 Database Commands

### Initialize Database
```python
python -c "from app.database import init_db; init_db()"
```

### View Database
```bash
# Using sqlite3 CLI
sqlite3 alpr_jobs.db

# List tables
.tables

# Query jobs
SELECT * FROM processing_jobs;

# Exit
.exit
```

## 🔐 Production Checklist

- [ ] Change test API key to secure key
- [ ] Set `DEBUG=False` in `.env`
- [ ] Use PostgreSQL instead of SQLite
- [ ] Enable HTTPS/SSL
- [ ] Set appropriate CORS origins
- [ ] Increase rate limits if needed
- [ ] Setup monitoring/logging
- [ ] Backup database
- [ ] Test disaster recovery
- [ ] Document runbook

## 📖 Documentation Files

| File | Content |
|------|---------|
| `README_FASTAPI.md` | Overview & quick start |
| `DEPLOYMENT.md` | Complete setup guide |
| `API_REFERENCE.md` | Endpoint documentation |
| `CONTRIBUTING.md` | Development guide |
| `CHANGELOG.md` | Version history |
| `IMPLEMENTATION_SUMMARY.md` | Project summary |

## 🆘 Getting Help

1. Check `/docs` (Swagger UI) for interactive API
2. Read `DEPLOYMENT.md` for configuration help
3. See `API_REFERENCE.md` for endpoint details
4. Review `CONTRIBUTING.md` for development
5. Check logs: `docker-compose logs`

## 💡 Tips & Tricks

### Fast Development
```bash
# Hot reload with debug
DEBUG=True python run.py
```

### Test Upload
```bash
# Create test image
python -c "from PIL import Image; Image.new('RGB', (100,100)).save('test.jpg')"

# Test endpoint
curl -F "file=@test.jpg" -H "X-API-Key: test-key" \
  http://localhost:8000/api/v1/detect/image
```

### Monitor Performance
```bash
# Watch requests
docker-compose logs -f

# Check database size
du -h alpr_jobs.db

# View Docker stats
docker stats
```

### Database Backup
```bash
# Backup SQLite
cp alpr_jobs.db alpr_jobs.db.backup

# Export to CSV
sqlite3 alpr_jobs.db "SELECT * FROM processing_jobs" > jobs.csv
```

## 🎯 Next Steps

1. **Read** `README_FASTAPI.md`
2. **Run** `python run.py`
3. **Visit** `http://localhost:8000/docs`
4. **Test** with sample files
5. **Deploy** using Docker
6. **Customize** for your needs

---

**More help**: See documentation files or check `/docs` endpoint
