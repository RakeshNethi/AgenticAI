"""
LangGraph orchestrator - the core state machine for ingestion workflows.
"""
from typing import Dict, Literal
from datetime import datetime
import uuid

from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver

from src.orchestrator.state import IngestionState, ProcessingStatus, FileFormat
from src.utils.audit import AuditRepository


class IngestionOrchestrator:
    """
    Main orchestrator using LangGraph to manage the ingestion workflow.
    
    The graph structure:
    START -> detect_format -> route_to_extractor -> extract_data -> 
    validate_data -> transform_data -> save_output -> END
    """
    
    def __init__(self, audit_repo: AuditRepository):
        self.audit_repo = audit_repo
        self.graph = self._build_graph()
    
    def _build_graph(self) -> StateGraph:
        """Construct the LangGraph state machine."""
        workflow = StateGraph(IngestionState)
        
        # Add nodes (agents)
        workflow.add_node("detect_format", self._detect_format_node)
        workflow.add_node("extract_data", self._extract_data_node)
        workflow.add_node("validate_data", self._validate_data_node)
        workflow.add_node("transform_data", self._transform_data_node)
        workflow.add_node("save_output", self._save_output_node)
        
        # Define edges
        workflow.set_entry_point("detect_format")
        workflow.add_edge("detect_format", "extract_data")
        workflow.add_edge("extract_data", "validate_data")
        workflow.add_edge("validate_data", "transform_data")
        workflow.add_edge("transform_data", "save_output")
        workflow.add_edge("save_output", END)
        
        # Compile with checkpointing
        return workflow.compile(checkpointer=MemorySaver())
    
    def _detect_format_node(self, state: IngestionState) -> IngestionState:
        """
        Detection node - placeholder for Phase 2.
        Currently returns UNKNOWN format.
        """
        job_id = state["job_id"]
        
        self.audit_repo.log_action(
            job_id=job_id,
            agent="DetectionAgent",
            action="format_detection_started",
            reasoning="Phase 1: Placeholder detection - will implement tiered detection in Phase 2"
        )
        
        # Placeholder: Mark as unknown
        state["detected_format"] = FileFormat.UNKNOWN
        state["detection_confidence"] = 0.0
        state["detection_method"] = "deterministic"
        state["current_status"] = ProcessingStatus.DETECTING
        
        self.audit_repo.update_job(job_id, {
            "current_status": ProcessingStatus.DETECTING.value,
            "detected_format": FileFormat.UNKNOWN.value,
        })
        
        return state
    
    def _extract_data_node(self, state: IngestionState) -> IngestionState:
        """Extraction node - placeholder for Phase 3."""
        job_id = state["job_id"]
        
        self.audit_repo.log_action(
            job_id=job_id,
            agent="ExtractorAgent",
            action="extraction_placeholder",
            reasoning="Phase 1: Extraction not yet implemented"
        )
        
        state["extracted_data"] = []
        state["extraction_metadata"] = {}
        state["current_status"] = ProcessingStatus.EXTRACTING
        
        return state
    
    def _validate_data_node(self, state: IngestionState) -> IngestionState:
        """Validation node - placeholder for Phase 4."""
        job_id = state["job_id"]
        
        self.audit_repo.log_action(
            job_id=job_id,
            agent="ValidationAgent",
            action="validation_placeholder",
            reasoning="Phase 1: Validation not yet implemented"
        )
        
        state["validation_passed"] = True
        state["validation_errors"] = []
        state["pii_redacted"] = False
        state["current_status"] = ProcessingStatus.VALIDATING
        
        return state
    
    def _transform_data_node(self, state: IngestionState) -> IngestionState:
        """Transformation node - placeholder for Phase 6."""
        job_id = state["job_id"]
        
        self.audit_repo.log_action(
            job_id=job_id,
            agent="TransformationAgent",
            action="transformation_placeholder",
            reasoning="Phase 1: Transformation not yet implemented"
        )
        
        state["transformed_data"] = state["extracted_data"]
        state["current_status"] = ProcessingStatus.TRANSFORMING
        
        return state
    
    def _save_output_node(self, state: IngestionState) -> IngestionState:
        """Output node - placeholder for Phase 6."""
        job_id = state["job_id"]
        
        self.audit_repo.log_action(
            job_id=job_id,
            agent="OutputEngine",
            action="output_saved",
            reasoning="Phase 1: Output saved (placeholder)",
            metadata={"output_format": state.get("output_format", "json")}
        )
        
        state["current_status"] = ProcessingStatus.COMPLETED
        state["output_uri"] = f"s3://placeholder/{job_id}.json"
        
        self.audit_repo.update_job(job_id, {
            "current_status": ProcessingStatus.COMPLETED.value,
            "output_uri": state["output_uri"],
            "completed_at": datetime.utcnow(),
        })
        
        return state
    
    def run_ingestion(self, file_uri: str, file_name: str, file_size: int, 
                      config: Dict = None) -> str:
        """
        Execute the full ingestion workflow.
        
        Args:
            file_uri: Location of the uploaded file
            file_name: Original filename
            file_size: File size in bytes
            config: User configuration
        
        Returns:
            job_id: Unique identifier for this ingestion job
        """
        job_id = str(uuid.uuid4())
        
        # Create job record
        self.audit_repo.create_job({
            "job_id": job_id,
            "file_name": file_name,
            "file_uri": file_uri,
            "file_size": file_size,
            "current_status": ProcessingStatus.PENDING.value,
            "job_config": config or {},
        })
        
        # Initialize state
        initial_state: IngestionState = {
            "job_id": job_id,
            "file_uri": file_uri,
            "file_name": file_name,
            "file_size": file_size,
            "uploaded_at": datetime.utcnow(),
            "detected_format": None,
            "detection_confidence": 0.0,
            "detection_method": None,
            "raw_content": None,
            "extracted_data": [],
            "extraction_metadata": {},
            "validation_passed": False,
            "validation_errors": [],
            "pii_redacted": False,
            "transformed_data": [],
            "output_format": config.get("output_format") if config else None,
            "output_uri": None,
            "audit_log": [],
            "current_status": ProcessingStatus.PENDING,
            "error_message": None,
            "config": config or {},
        }
        
        # Run the graph
        try:
            final_state = self.graph.invoke(
                initial_state,
                config={"configurable": {"thread_id": job_id}}
            )
            return job_id
        except Exception as e:
            self.audit_repo.update_job(job_id, {
                "current_status": ProcessingStatus.FAILED.value,
                "error_message": str(e),
            })
            raise
