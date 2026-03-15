"""
Tests for the API endpoints.
"""
import pytest
from fastapi.testclient import TestClient
from src.api.main import app
import json


client = TestClient(app)


def test_root_endpoint():
    """Test health check endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["service"] == "Agentic Data Ingestion"
    assert data["status"] == "operational"


def test_list_supported_formats():
    """Test formats listing endpoint."""
    response = client.get("/formats")
    assert response.status_code == 200
    data = response.json()
    assert "supported_formats" in data
    assert len(data["supported_formats"]) > 0


def test_upload_file():
    """Test file upload endpoint."""
    # Create a test file
    test_content = b"test,data\n1,2\n3,4"
    files = {"file": ("test.csv", test_content, "text/csv")}
    
    response = client.post("/upload", files=files)
    assert response.status_code == 200
    data = response.json()
    assert "job_id" in data
    assert data["status"] == "processing"


def test_get_job_status():
    """Test job status retrieval."""
    # First upload a file
    test_content = b"test data"
    files = {"file": ("status_test.txt", test_content, "text/plain")}
    
    upload_response = client.post("/upload", files=files)
    job_id = upload_response.json()["job_id"]
    
    # Get status
    status_response = client.get(f"/jobs/{job_id}")
    assert status_response.status_code == 200
    data = status_response.json()
    assert data["job_id"] == job_id
    assert "current_status" in data


def test_get_audit_trail():
    """Test audit trail retrieval."""
    # Upload a file
    test_content = b"audit,trail,test"
    files = {"file": ("audit.csv", test_content, "text/csv")}
    
    upload_response = client.post("/upload", files=files)
    job_id = upload_response.json()["job_id"]
    
    # Get audit trail
    audit_response = client.get(f"/jobs/{job_id}/audit")
    assert audit_response.status_code == 200
    data = audit_response.json()
    assert data["job_id"] == job_id
    assert "audit_trail" in data
    assert len(data["audit_trail"]) > 0


def test_job_not_found():
    """Test 404 for non-existent job."""
    response = client.get("/jobs/nonexistent-job-id")
    assert response.status_code == 404


def test_upload_with_config():
    """Test file upload with custom configuration."""
    test_content = b"configured,upload"
    files = {"file": ("config_test.csv", test_content, "text/csv")}
    config = json.dumps({"output_format": "parquet"})
    
    response = client.post("/upload", files=files, data={"config": config})
    assert response.status_code == 200
    data = response.json()
    assert "job_id" in data
