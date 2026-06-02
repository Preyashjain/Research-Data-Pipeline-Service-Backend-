"""
SQLAlchemy ORM model for research records.
"""
from typing import Optional, Dict, Any
from datetime import datetime
from uuid import uuid4
from sqlalchemy.dialects.postgresql import UUID, JSONB

from app.models import db


class ResearchRecord(db.Model):
    """
    ORM model for research data records in PostgreSQL.

    Attributes:
        id: Unique identifier (UUID)
        source: Source system or origin of the data
        payload: Raw data payload as text
        metadata: Extracted metadata stored as JSONB
        consent: GDPR consent flag
        created_at: Timestamp of record creation
    """

    __tablename__ = 'research_records'

    id = db.Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
        nullable=False
    )
    source = db.Column(db.String(255), nullable=False, index=True)
    payload = db.Column(db.Text, nullable=False)
    metadata = db.Column(JSONB, nullable=True)
    consent = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.utcnow,
        index=True
    )

    def __repr__(self) -> str:
        """String representation of ResearchRecord."""
        return f"<ResearchRecord {self.id}>"

    def to_dict(self) -> Dict[str, Any]:
        """
        Convert model instance to dictionary.

        Returns:
            Dictionary representation of the record
        """
        return {
            'id': str(self.id),
            'source': self.source,
            'payload': self.payload,
            'metadata': self.metadata,
            'consent': self.consent,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

    @classmethod
    def create_from_dict(cls, data: Dict[str, Any]) -> 'ResearchRecord':
        """
        Create a ResearchRecord instance from dictionary.

        Args:
            data: Dictionary containing record data

        Returns:
            ResearchRecord instance
        """
        record = cls(
            source=data.get('source'),
            payload=data.get('payload'),
            metadata=data.get('metadata'),
            consent=data.get('consent', False)
        )
        return record
