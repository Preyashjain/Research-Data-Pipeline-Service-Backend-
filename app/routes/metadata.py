"""
Metadata processing endpoint for the Research Data Pipeline API.
"""
import logging
from flask import Blueprint, request, jsonify

from app.services.metadata_service import MetadataService

logger = logging.getLogger(__name__)

metadata_bp = Blueprint('metadata', __name__, url_prefix='/metadata')


@metadata_bp.route('/process', methods=['POST'])
def process_metadata():
    """
    Process and extract metadata for a research record.

    Expects JSON payload with 'record_id' field.
    Uses LangChain to extract metadata tags and categories.

    Returns:
        JSON response with processed metadata
    """
    logger.info("Metadata process request received")

    # Validate content type
    if not request.is_json:
        logger.warning("Invalid content type for metadata request")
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

    # Validate required fields
    record_id = payload.get('record_id')
    if not record_id:
        logger.warning("Missing record_id in metadata process request")
        return jsonify({
            'status': 'error',
            'data': None,
            'error': 'Missing required field: record_id'
        }), 400

    # Process metadata
    response, status_code = MetadataService.process_metadata(record_id)

    return jsonify(response), status_code


@metadata_bp.route('/batch-process', methods=['POST'])
def batch_process_metadata():
    """
    Process metadata for multiple records in batch.

    Expects JSON payload with 'record_ids' array.

    Returns:
        JSON response with batch processing results
    """
    logger.info("Batch metadata process request received")

    # Validate content type
    if not request.is_json:
        logger.warning("Invalid content type for batch metadata request")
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

    # Validate required fields
    record_ids = payload.get('record_ids', [])
    if not isinstance(record_ids, list) or len(record_ids) == 0:
        logger.warning("Invalid or empty record_ids array in batch metadata request")
        return jsonify({
            'status': 'error',
            'data': None,
            'error': 'record_ids must be a non-empty array'
        }), 400

    # Process batch
    response, status_code = MetadataService.batch_process_metadata(record_ids)

    return jsonify(response), status_code
