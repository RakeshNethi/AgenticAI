"""
FastAPI application for file upload and job management.
"""
from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional, Dict, List
import shutil
from pathlib import Path
import tempfile

from src.orchestrator.graph import IngestionOrchestrator
from src.utils.audit import AuditRepository


app = FastAPI(
    title="Agentic Data Ingestion API",
    description="Autonomous multi-agent data ingestion system",
    version="0.1.0"
)

# Global instances (initialized lazily)
_audit_repo = None
_orchestrator = None


def get_audit_repo() -> AuditRepository:
    """Get or create audit repository instance."""
    global _audit_repo
    if _audit_repo is None:
        _audit_repo = AuditRepository()
    return _audit_repo


def get_orchestrator() -> IngestionOrchestrator:
    """Get or create orchestrator instance."""
    global _orchestrator
    if _orchestrator is None:
        _orchestrator = IngestionOrchestrator(get_audit_repo())
    return _orchestrator


class IngestionConfig(BaseModel):
    """Configuration for ingestion job."""
    output_format: Optional[str] = "json"
    custom_rules: Optional[Dict] = None


class JobStatus(BaseModel):
    """Response model for job status."""
    job_id: str
    file_name: str
    current_status: str
    detected_format: Optional[str]
    created_at: str
    error_message: Optional[str]


class AuditTrailResponse(BaseModel):
    """Response model for audit trail."""
    job_id: str
    audit_trail: List[Dict]


@app.get("/")
async def root():
    """Health check endpoint."""
    return {
        "service": "Agentic Data Ingestion",
        "status": "operational",
        "version": "0.1.0",
        "phase": "Phase 1 - Foundation"
    }


@app.post("/upload", response_model=Dict[str, str])
async def upload_file(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    config: Optional[str] = None
):
    """
    Upload a file for ingestion.
    
    Args:
        file: The file to ingest
        config: Optional JSON string with ingestion configuration
    
    Returns:
        job_id and status
    """
    # Save file temporarily (in production, upload to S3)
    temp_dir = Path(tempfile.gettempdir()) / "ingestion_uploads"
    temp_dir.mkdir(exist_ok=True)
    
    file_path = temp_dir / file.filename
    with file_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    file_size = file_path.stat().st_size
    file_uri = f"file://{file_path}"
    
    # Parse config
    ingestion_config = {}
    if config:
        import json
        ingestion_config = json.loads(config)
    
    # Start ingestion in background
    try:
        orchestrator = get_orchestrator()
        job_id = orchestrator.run_ingestion(
            file_uri=file_uri,
            file_name=file.filename,
            file_size=file_size,
            config=ingestion_config
        )
        
        return {
            "job_id": job_id,
            "status": "processing",
            "message": "File uploaded successfully. Ingestion started."
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ingestion failed: {str(e)}")


@app.get("/jobs/{job_id}", response_model=JobStatus)
async def get_job_status(job_id: str):
    """
    Get the current status of an ingestion job.
    
    Args:
        job_id: The unique job identifier
    
    Returns:
        Job status details
    """
    job = get_audit_repo().get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    return JobStatus(
        job_id=job["job_id"],
        file_name=job["file_name"],
        current_status=job["current_status"],
        detected_format=job.get("detected_format"),
        created_at=job["created_at"].isoformat(),
        error_message=job.get("error_message")
    )


@app.get("/jobs/{job_id}/audit", response_model=AuditTrailResponse)
async def get_audit_trail(job_id: str):
    """
    Get the complete audit trail for a job.
    
    This shows the reasoning chain of all agents involved.
    
    Args:
        job_id: The unique job identifier
    
    Returns:
        Complete audit trail with agent reasoning
    """
    audit_repo = get_audit_repo()
    job = audit_repo.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    audit_trail = audit_repo.get_audit_trail(job_id)
    
    return AuditTrailResponse(
        job_id=job_id,
        audit_trail=[
            {
                "timestamp": entry["timestamp"].isoformat(),
                "agent": entry["agent"],
                "action": entry["action"],
                "reasoning": entry["reasoning"],
                "metadata": entry["metadata"]
            }
            for entry in audit_trail
        ]
    )


@app.get("/formats")
async def list_supported_formats():
    """List all supported file formats."""
    return {
        "supported_formats": [
            {"format": "csv", "status": "Phase 3"},
            {"format": "json", "status": "Phase 3"},
            {"format": "parquet", "status": "Phase 3"},
            {"format": "xlsx", "status": "Phase 3"},
            {"format": "xml", "status": "Phase 3"},
            {"format": "edi", "status": "Phase 3"},
            {"format": "al3", "status": "Phase 3"},
            {"format": "bai2", "status": "Phase 3"},
            {"format": "pdf", "status": "Phase 3"},
        ]
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
