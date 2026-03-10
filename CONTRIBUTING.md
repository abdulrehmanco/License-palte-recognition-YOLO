# Contributing to ALPR FastAPI

Thank you for your interest in contributing! This document provides guidelines and instructions for contributing.

## Getting Started

1. **Fork the repository**
   ```bash
   git clone <your-fork-url>
   cd Automatic-License-Plate-Recognition-using-YOLOv8-main
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install development dependencies**
   ```bash
   pip install -r requirements.txt
   pip install -e .
   ```

## Development Workflow

### 1. Create a feature branch
```bash
git checkout -b feature/your-feature-name
# or
git checkout -b fix/your-bug-fix
```

### 2. Make your changes

Follow the coding standards:

- **Python**: PEP 8 style guide
- **Naming**: 
  - Functions/variables: `snake_case`
  - Classes: `PascalCase`
  - Constants: `UPPER_SNAKE_CASE`

- **Documentation**: Add docstrings to all functions
  ```python
  def process_frame(image: np.ndarray) -> List[Vehicle]:
      """
      Process a single frame and detect vehicles.
      
      Args:
          image: Input image in BGR format
          
      Returns:
          List of detected vehicles with license plates
      """
  ```

### 3. Run tests

```bash
# Run all tests
pytest tests/

# Run specific test file
pytest tests/test_api.py

# Run with coverage
pytest tests/ --cov=app --cov-report=html
```

### 4. Code quality checks

```bash
# Format code
black app/

# Check linting
flake8 app/

# Type checking
mypy app/
```

### 5. Commit your changes

```bash
git add .
git commit -m "feat: add your feature description"
# or
git commit -m "fix: describe the bug fix"
```

Use conventional commits:
- `feat:` - New feature
- `fix:` - Bug fix
- `docs:` - Documentation
- `style:` - Code style changes
- `refactor:` - Code refactoring
- `test:` - Test additions
- `chore:` - Build/maintenance

### 6. Push and create PR

```bash
git push origin feature/your-feature-name
```

Then create a pull request on GitHub.

## Code Style Guide

### Imports
```python
# Standard library imports
import os
import json
from typing import List, Dict, Optional

# Third-party imports
import cv2
import numpy as np
from fastapi import FastAPI

# Local imports
from app.config import CONFIG
from app.models import Vehicle
```

### Function Documentation
```python
def detect_vehicles(image: np.ndarray, confidence: float = 0.5) -> List[Vehicle]:
    """
    Detect vehicles in an image.
    
    Args:
        image: Input image (BGR format)
        confidence: Confidence threshold (0-1)
        
    Returns:
        List of detected Vehicle objects
        
    Raises:
        ValueError: If image is invalid
        RuntimeError: If model not loaded
    """
```

### Error Handling
```python
try:
    result = process_image(image)
except ValueError as e:
    logger.error(f"Invalid input: {str(e)}")
    raise HTTPException(status_code=400, detail=str(e))
except Exception as e:
    logger.error(f"Unexpected error: {str(e)}")
    raise HTTPException(status_code=500, detail="Internal server error")
```

## API Development Guidelines

### Adding New Endpoints

1. **Create request/response models** in `app/models.py`:
```python
class YourRequestModel(BaseModel):
    field1: str
    field2: int
```

2. **Add endpoint** in `app/api/routes.py`:
```python
@router.post("/your-endpoint")
async def your_endpoint(
    request: YourRequestModel,
    api_key: str = Depends(verify_api_key)
):
    """Your endpoint description"""
    pass
```

3. **Write tests** in `tests/test_api.py`:
```python
def test_your_endpoint(client):
    response = client.post("/api/v1/your-endpoint", json={...})
    assert response.status_code == 200
```

## Testing Guidelines

### Unit Tests
```python
def test_function_name():
    """Test specific behavior"""
    # Arrange
    input_data = ...
    
    # Act
    result = function(input_data)
    
    # Assert
    assert result == expected_value
```

### API Tests
```python
def test_endpoint_success(client):
    response = client.get("/api/v1/endpoint")
    assert response.status_code == 200
    assert "expected_field" in response.json()

def test_endpoint_error(client):
    response = client.post("/api/v1/endpoint", json={})
    assert response.status_code == 400
```

## Documentation Guidelines

1. **Update README.md** for significant changes
2. **Update DEPLOYMENT.md** for deployment changes
3. **Update API_REFERENCE.md** for API changes
4. **Add docstrings** to all new functions
5. **Include examples** for new features

## Performance Considerations

- Avoid loading models in every request (use singleton)
- Use async/await for I/O operations
- Cache frequently used results
- Monitor memory usage for large files
- Use efficient OpenCV operations

## Security Considerations

- Validate all inputs
- Sanitize file uploads
- Use API key authentication
- Implement rate limiting
- Don't log sensitive data
- Use HTTPS in production

## Reporting Issues

1. **Check existing issues** before reporting
2. **Use descriptive titles**
3. **Include:**
   - Steps to reproduce
   - Expected behavior
   - Actual behavior
   - Environment (OS, Python version, etc.)
   - Stack trace if applicable

## Pull Request Process

1. **Update documentation** if needed
2. **Add tests** for new features
3. **Ensure all tests pass**
4. **Keep commits clean** and meaningful
5. **Reference related issues** (Fixes #123)
6. **Review your own PR** before submission

### PR Title Format
```
[Type] Short description

Examples:
[Feature] Add WebSocket support for real-time streaming
[Fix] Fix OutOfMemory error in video processing
[Docs] Update API documentation
```

## Code Review Process

- Be constructive and respectful
- Approve when all concerns addressed
- Request changes only for important issues
- Ask questions if unclear

## Release Process

1. Update version in `app/config.py`
2. Update `CHANGELOG.md`
3. Create release tag
4. Build and test Docker image
5. Publish release on GitHub

## Getting Help

- Check documentation in `/docs`
- Search existing issues
- Look at examples in repository
- Ask in discussions or issues
- Contact maintainers

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

Thank you for contributing!
