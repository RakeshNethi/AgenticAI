"""
Audit logging repository for tracking all ingestion operations.
"""
from datetime import datetime
from typing import List, Optional, Dict
from sqlalchemy import create_engine, Column, String, DateTime, JSON, Float, Integer, Boolean
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from pydantic_settings import BaseSettings
from pydantic import ConfigDict


Base = declarative_base()


class Settings(BaseSettings):
    """Application settings from environment."""
    model_config = ConfigDict(env_file=".env")
    
    database_url: str = "postgresql://localhost:5432/ingestion_db"


class IngestionJob(Base):
    """Database model for ingestion jobs."""
    __tablename__ = "ingestion_jobs"
    
    job_id = Column(String, primary_key=True)
    file_name = Column(String, nullable=False)
    file_uri = Column(String, nullable=False)
    file_size = Column(Integer, nullable=False)
    
    detected_format = Column(String)
    detection_confidence = Column(Float)
    detection_method = Column(String)
    
    current_status = Column(String, nullable=False)
    validation_passed = Column(Boolean, default=False)
    pii_redacted = Column(Boolean, default=False)
    
    output_format = Column(String)
    output_uri = Column(String)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    completed_at = Column(DateTime)
    
    error_message = Column(String)
    job_config = Column(JSON)  # Renamed from 'config' to 'job_config'


class AuditLog(Base):
    """Database model for audit trail entries."""
    __tablename__ = "audit_logs"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    job_id = Column(String, nullable=False, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    agent = Column(String, nullable=False)
    action = Column(String, nullable=False)
    reasoning = Column(String)
    entry_metadata = Column(JSON)  # Renamed from 'metadata' to 'entry_metadata'


class AuditRepository:
    """Repository for audit logging operations."""
    
    def __init__(self, database_url: Optional[str] = None):
        settings = Settings()
        self.engine = create_engine(database_url or settings.database_url)
        Base.metadata.create_all(self.engine)
        self.SessionLocal = sessionmaker(bind=self.engine)
    
    def create_job(self, job_data: Dict) -> str:
        """Create a new ingestion job record."""
        with self.SessionLocal() as session:
            job = IngestionJob(**job_data)
            session.add(job)
            session.commit()
            return job.job_id
    
    def update_job(self, job_id: str, updates: Dict) -> None:
        """Update an existing job."""
        with self.SessionLocal() as session:
            job = session.query(IngestionJob).filter_by(job_id=job_id).first()
            if job:
                for key, value in updates.items():
                    setattr(job, key, value)
                session.commit()
    
    def get_job(self, job_id: str) -> Optional[Dict]:
        """Retrieve job details."""
        with self.SessionLocal() as session:
            job = session.query(IngestionJob).filter_by(job_id=job_id).first()
            if job:
                return {
                    "job_id": job.job_id,
                    "file_name": job.file_name,
                    "current_status": job.current_status,
                    "detected_format": job.detected_format,
                    "created_at": job.created_at,
                    "error_message": job.error_message,
                }
            return None
    
    def log_action(self, job_id: str, agent: str, action: str, 
                   reasoning: str = "", metadata: Optional[Dict] = None) -> None:
        """Log an agent action to the audit trail."""
        with self.SessionLocal() as session:
            log_entry = AuditLog(
                job_id=job_id,
                agent=agent,
                action=action,
                reasoning=reasoning,
                entry_metadata=metadata or {}
            )
            session.add(log_entry)
            session.commit()
    
    def get_audit_trail(self, job_id: str) -> List[Dict]:
        """Retrieve complete audit trail for a job."""
        with self.SessionLocal() as session:
            logs = session.query(AuditLog).filter_by(job_id=job_id).order_by(AuditLog.timestamp).all()
            return [
                {
                    "timestamp": log.timestamp,
                    "agent": log.agent,
                    "action": log.action,
                    "reasoning": log.reasoning,
                    "metadata": log.entry_metadata,
                }
                for log in logs
            ]
