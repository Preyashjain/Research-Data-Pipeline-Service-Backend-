"""
Health check route for the Research Data Pipeline API.
"""
import logging
from flask import Blueprint, jsonify

logger = logging.getLogger(__name__)

health_bp = Blueprint('health', __name__, url_prefix='/health')


@health_bp.route('', methods=['GET'])
def health_check():
    """
    Health check endpoint for service monitoring.

    Returns:
        JSON response with service status
    """
    logger.info("Health check request received")

    return jsonify({
        'status': 'success',
        'data': {
            'service': 'Research Data Pipeline',
            'version': '1.0.0',
            'health': 'healthy'
        },
        'error': None
    }), 200
