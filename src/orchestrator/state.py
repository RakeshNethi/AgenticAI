"""
Core state definitions for the LangGraph orchestration.
"""
from typing import TypedDict, List, Dict, Optional, Literal
from datetime import datetime
from enum import Enum


class FileFormat(str, Enum):
    """Supported file formats."""
    CSV = "csv"
    JSON = "json"
    PARQUET = "parquet"
    AVRO = "avro"
    XLSX = "xlsx"
    XML = "xml"
    EDI = "edi"
    AL3 = "al3"
    BAI2 = "bai2"
    PDF = "pdf"
    FIXED_WIDTH = "fixed_width"
    UNKNOWN = "unknown"


class ProcessingStatus(str, Enum):
    """Status of the ingestion job."""
    PENDING = "pending"
    DETECTING = "detecting"
    EXTRACTING = "extracting"
    VALIDATING = "validating"
    TRANSFORMING = "transforming"
    COMPLETED = "completed"
    FAILED = "failed"


class IngestionState(TypedDict):
    """
    State object passed through the LangGraph workflow.
    
    This state is persisted at checkpoints, allowing resume from failures.
    """
    # File metadata
    job_id: str
    file_uri: str
    file_name: str
    file_size: int
    uploaded_at: datetime
    
    # Detection results
    detected_format: Optional[FileFormat]
    detection_confidence: float  # 0.0 to 1.0
    detection_method: Optional[Literal["deterministic", "llm"]]
    
    # Extraction results
    raw_content: Optional[bytes]
    extracted_data: List[Dict]  # List of records
    extraction_metadata: Dict  # Schema info, row counts, etc.
    
    # Validation
    validation_passed: bool
    validation_errors: List[str]
    pii_redacted: bool
    
    # Transformation
    transformed_data: List[Dict]
    output_format: Optional[str]
    output_uri: Optional[str]
    
    # Audit trail
    audit_log: List[Dict]  # Each step's reasoning and actions
    current_status: ProcessingStatus
    error_message: Optional[str]
    
    # Configuration
    config: Dict  # User-provided settings


class AuditLogEntry(TypedDict):
    """Single entry in the audit trail."""
    timestamp: datetime
    agent: str
    action: str
    reasoning: str
    metadata: Dict
