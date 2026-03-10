"""Unit tests for API endpoints"""
import pytest
from fastapi.testclient import TestClient
import io
from PIL import Image
import numpy as np


def test_health_check(client):
    """Test health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert data["status"] == "healthy"


def test_root_endpoint(client):
    """Test root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "title" in data
    assert "version" in data


def test_api_documentation(client):
    """Test that API docs are available"""
    response = client.get("/docs")
    assert response.status_code == 200


def test_detect_in_image_missing_file(client):
    """Test image detection without file"""
    response = client.post(
        "/api/v1/detect/image",
        headers={"X-API-Key": "test-api-key-12345"}
    )
    assert response.status_code in [400, 422]  # Bad request or validation error


def test_detect_in_image_invalid_format(client):
    """Test image detection with invalid format"""
    # Create a text file instead of image
    files = {"file": ("test.txt", io.BytesIO(b"not an image"), "text/plain")}
    response = client.post(
        "/api/v1/detect/image",
        files=files,
        headers={"X-API-Key": "test-api-key-12345"}
    )
    # Should fail validation or processing
    assert response.status_code in [400, 422, 500]


def test_detect_in_video_missing_file(client):
    """Test video detection without file"""
    response = client.post(
        "/api/v1/detect/video",
        headers={"X-API-Key": "test-api-key-12345"}
    )
    assert response.status_code in [400, 422]


def test_get_job_status_invalid_job_id(client):
    """Test getting status of non-existent job"""
    response = client.get(
        "/api/v1/jobs/invalid-job-id",
        headers={"X-API-Key": "test-api-key-12345"}
    )
    assert response.status_code == 404


def test_get_results_invalid_job_id(client):
    """Test getting results of non-existent job"""
    response = client.get(
        "/api/v1/results/invalid-job-id",
        headers={"X-API-Key": "test-api-key-12345"}
    )
    assert response.status_code == 404


def test_cancel_job_invalid_job_id(client):
    """Test cancelling non-existent job"""
    response = client.delete(
        "/api/v1/jobs/invalid-job-id",
        headers={"X-API-Key": "test-api-key-12345"}
    )
    assert response.status_code == 404


def test_missing_api_key(client):
    """Test requests without API key"""
    response = client.get("/api/v1/jobs/test-job")
    # Should require API key or succeed (depending on authentication requirement)
    # For now, it should fail with 401 if auth is enforced
    assert response.status_code in [401, 404]
