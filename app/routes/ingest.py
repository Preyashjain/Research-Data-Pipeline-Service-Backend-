"""
Data ingestion endpoint for the Research Data Pipeline API.
"""
import logging
from flask import Blueprint, request, jsonify

from app.services.ingestion_service import IngestionService

logger = logging.getLogger(__name__)

ingest_bp = Blueprint('ingest', __name__, url_prefix='/ingest')


@ingest_bp.route('', methods=['POST'])
def ingest():
    """
    Ingest a new research record.

    Accepts JSON payload with required fields: id, source, payload, timestamp, consent.
    Validates GDPR compliance and persists to database.

    Returns:
        JSON response with ingestion status and record ID
    """
    logger.info("Ingest request received")

    # Validate content type
    if not request.is_json:
        logger.warning("Invalid content type for ingest request")
        return jsonify({
            'status': 'error',
            'data': None,
            'error': 'Content-Type must be application/json'
        }), 400

    try:
        payload = request.get_json()
    except Exception as e:
        logger.error(f"Failed to parse JSON: {str(e)}")
        return jsonify({
            'status': 'error',
            'data': None,
            'error': 'Invalid JSON payload'
        }), 400

    # Ingest record
    response, status_code = IngestionService.ingest_record(payload)

    return jsonify(response), status_code
