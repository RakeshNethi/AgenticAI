"""
Tests for the orchestrator graph.
"""
import pytest
from datetime import datetime
from src.orchestrator.graph import IngestionOrchestrator
from src.orchestrator.state import ProcessingStatus
from src.utils.audit import AuditRepository


@pytest.fixture
def audit_repo():
    """Create an in-memory test database."""
    return AuditRepository(database_url="sqlite:///:memory:")


@pytest.fixture
def orchestrator(audit_repo):
    """Create orchestrator instance."""
    return IngestionOrchestrator(audit_repo)


def test_orchestrator_initialization(orchestrator):
    """Test that orchestrator initializes correctly."""
    assert orchestrator.graph is not None
    assert orchestrator.audit_repo is not None


def test_full_ingestion_workflow(orchestrator, audit_repo):
    """Test complete ingestion workflow (Phase 1 placeholders)."""
    job_id = orchestrator.run_ingestion(
        file_uri="file:///tmp/test.csv",
        file_name="test.csv",
        file_size=1024,
        config={"output_format": "json"}
    )
    
    assert job_id is not None
    
    # Check job was created
    job = audit_repo.get_job(job_id)
    assert job is not None
    assert job["file_name"] == "test.csv"
    assert job["current_status"] == ProcessingStatus.COMPLETED.value
    
    # Check audit trail
    audit_trail = audit_repo.get_audit_trail(job_id)
    assert len(audit_trail) > 0
    
    # Verify all agents logged actions
    agent_names = {entry["agent"] for entry in audit_trail}
    assert "DetectionAgent" in agent_names
    assert "OutputEngine" in agent_names


def test_job_status_tracking(orchestrator, audit_repo):
    """Test that job status is tracked correctly."""
    job_id = orchestrator.run_ingestion(
        file_uri="file:///tmp/status_test.json",
        file_name="status_test.json",
        file_size=512
    )
    
    job = audit_repo.get_job(job_id)
    assert job["current_status"] == ProcessingStatus.COMPLETED.value


def test_audit_trail_completeness(orchestrator, audit_repo):
    """Test that audit trail captures all steps."""
    job_id = orchestrator.run_ingestion(
        file_uri="file:///tmp/audit_test.xlsx",
        file_name="audit_test.xlsx",
        file_size=2048
    )
    
    audit_trail = audit_repo.get_audit_trail(job_id)
    
    # Verify structure of audit entries
    for entry in audit_trail:
        assert "timestamp" in entry
        assert "agent" in entry
        assert "action" in entry
        assert "reasoning" in entry
        assert isinstance(entry["timestamp"], datetime)
