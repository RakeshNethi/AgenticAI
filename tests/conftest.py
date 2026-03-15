"""
Pytest configuration and fixtures.
"""
import pytest
import os
from src.utils.audit import AuditRepository
from src.orchestrator.graph import IngestionOrchestrator
import src.api.main as api_main

# Set test database URL before any imports
os.environ["DATABASE_URL"] = "sqlite:///:memory:"


@pytest.fixture(scope="function")
def test_audit_repo():
    """Create a fresh audit repository for each test."""
    return AuditRepository(database_url="sqlite:///:memory:")


@pytest.fixture(scope="function", autouse=True)
def reset_api_globals(test_audit_repo):
    """Reset API global instances before each test."""
    api_main._audit_repo = test_audit_repo
    api_main._orchestrator = IngestionOrchestrator(test_audit_repo)
    yield
    # Clean up
    api_main._audit_repo = None
    api_main._orchestrator = None
