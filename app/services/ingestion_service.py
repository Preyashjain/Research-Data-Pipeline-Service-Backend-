"""
Data ingestion service for handling incoming research records.
"""
import logging
from typing import Dict, Any, Tuple

from app.models import db
from app.models.research_record import ResearchRecord
from app.utils.gdpr import validate_gdpr_compliance

logger = logging.getLogger(__name__)


class IngestionService:
    """
    Service for ingesting and persisting research records.

    Handles validation, GDPR compliance, and database persistence.
    """

    REQUIRED_FIELDS = {'id', 'source', 'payload', 'timestamp', 'consent'}

    @classmethod
    def validate_payload(cls, payload: Dict[str, Any]) -> Tuple[bool, str]:
        """
        Validate incoming payload has required fields.

        Args:
            payload: Dictionary containing ingestion data

        Returns:
            Tuple of (is_valid, error_message)
        """
        missing_fields = cls.REQUIRED_FIELDS - set(payload.keys())

        if missing_fields:
            error_msg = f"Missing required fields: {', '.join(missing_fields)}"
            logger.warning(f"Validation failed: {error_msg}")
            return False, error_msg

        if not isinstance(payload.get('payload'), str) or not payload.get('payload').strip():
            logger.warning("Validation failed: payload must be non-empty string")
            return False, "Payload must be a non-empty string"

        if not isinstance(payload.get('source'), str) or not payload.get('source').strip():
            logger.warning("Validation failed: source must be non-empty string")
            return False, "Source must be a non-empty string"

        if not isinstance(payload.get('consent'), bool):
            logger.warning("Validation failed: consent must be boolean")
            return False, "Consent must be boolean"

        return True, ""

    @classmethod
    def ingest_record(cls, payload: Dict[str, Any]) -> Tuple[Dict[str, Any], int]:
        """
        Ingest a new research record with GDPR validation.

        Args:
            payload: Dictionary containing record data

        Returns:
            Tuple of (response_dict, status_code)
        """
        # Validate payload
        is_valid, error_msg = cls.validate_payload(payload)
        if not is_valid:
            return {
                'status': 'error',
                'data': None,
                'error': error_msg
            }, 400

        try:
            # Check GDPR compliance (will raise ValueError if consent missing)
            compliant_record = validate_gdpr_compliance(payload)

            # Create database record
            record = ResearchRecord(
                source=compliant_record['source'],
                payload=compliant_record['payload'],
                consent=compliant_record['consent']
            )

            db.session.add(record)
            db.session.commit()

            logger.info(f"Record successfully ingested: {record.id}")

            return {
                'status': 'success',
                'data': {
                    'id': str(record.id),
                    'created_at': record.created_at.isoformat() if record.created_at else None
                },
                'error': None
            }, 201

        except ValueError as e:
            logger.error(f"GDPR validation error: {str(e)}")
            return {
                'status': 'error',
                'data': None,
                'error': f"GDPR compliance failed: {str(e)}"
            }, 400

        except Exception as e:
            db.session.rollback()
            logger.error(f"Ingestion error: {str(e)}")
            return {
                'status': 'error',
                'data': None,
                'error': 'Failed to ingest record'
            }, 500

    @classmethod
    def get_record(cls, record_id: str) -> Tuple[ResearchRecord, int]:
        """
        Retrieve a record by ID from the database.

        Args:
            record_id: UUID of the record to retrieve

        Returns:
            Tuple of (record, status_code) or (None, 404)
        """
        try:
            record = ResearchRecord.query.filter_by(id=record_id).first()

            if not record:
                logger.warning(f"Record not found: {record_id}")
                return None, 404

            return record, 200

        except Exception as e:
            logger.error(f"Error retrieving record: {str(e)}")
            return None, 500
