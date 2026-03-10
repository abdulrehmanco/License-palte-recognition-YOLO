"""Test configuration and fixtures"""
import pytest
import os
import sys

# Add app to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from fastapi.testclient import TestClient
from app.main import app


@pytest.fixture
def client():
    """Create test client"""
    return TestClient(app)


@pytest.fixture
def sample_image():
    """Create a sample image for testing"""
    import numpy as np
    import cv2
    
    # Create a dummy image (100x100 BGR)
    image = np.random.randint(0, 256, (100, 100, 3), dtype=np.uint8)
    return image


@pytest.fixture
def api_key():
    """Sample API key for testing"""
    return "test-api-key-12345"
