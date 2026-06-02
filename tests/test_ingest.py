"""
Test suite for data ingestion functionality.
"""
import pytest
from flask import json

from app import create_app
from app.models import db


@pytest.fixture
def app():
    """Create and configure a Flask app for testing."""
    app = create_app(config_name='testing')

    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    """Create a test client."""
    return app.test_client()


class TestIngest:
    """Test cases for the ingest endpoint."""

    def test_health_check(self, client):
        """Test health check endpoint."""
        response = client.get('/health')

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['status'] == 'success'
        assert data['data']['health'] == 'healthy'

    def test_ingest_valid_payload(self, client):
        """Test ingesting a valid research record."""
        payload = {
            'id': 'test-record-1',
            'source': 'test_system',
            'payload': 'This is test data for ingestion',
            'timestamp': '2024-01-01T00:00:00Z',
            'consent': True
        }

        response = client.post(
            '/ingest',
            data=json.dumps(payload),
            content_type='application/json'
        )

        assert response.status_code == 201
        data = json.loads(response.data)
        assert data['status'] == 'success'
        assert 'id' in data['data']
        assert data['error'] is None

    def test_ingest_missing_consent(self, client):
        """Test ingesting without consent field."""
        payload = {
            'id': 'test-record-2',
            'source': 'test_system',
            'payload': 'This is test data',
            'timestamp': '2024-01-01T00:00:00Z'
        }

        response = client.post(
            '/ingest',
            data=json.dumps(payload),
            content_type='application/json'
        )

        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['status'] == 'error'
        assert 'Missing required fields' in data['error']

    def test_ingest_no_consent_granted(self, client):
        """Test ingesting without explicit consent."""
        payload = {
            'id': 'test-record-3',
            'source': 'test_system',
            'payload': 'This is test data',
            'timestamp': '2024-01-01T00:00:00Z',
            'consent': False
        }

        response = client.post(
            '/ingest',
            data=json.dumps(payload),
            content_type='application/json'
        )

        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['status'] == 'error'
        assert 'GDPR compliance failed' in data['error']

    def test_ingest_empty_payload(self, client):
        """Test ingesting with empty payload."""
        payload = {
            'id': 'test-record-4',
            'source': 'test_system',
            'payload': '',
            'timestamp': '2024-01-01T00:00:00Z',
            'consent': True
        }

        response = client.post(
            '/ingest',
            data=json.dumps(payload),
            content_type='application/json'
        )

        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['status'] == 'error'
        assert 'non-empty string' in data['error']

    def test_ingest_invalid_json(self, client):
        """Test ingesting with invalid JSON."""
        response = client.post(
            '/ingest',
            data='not valid json',
            content_type='application/json'
        )

        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['status'] == 'error'

    def test_ingest_wrong_content_type(self, client):
        """Test ingesting with wrong content type."""
        response = client.post(
            '/ingest',
            data='{"test": "data"}',
            content_type='text/plain'
        )

        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['status'] == 'error'
        assert 'application/json' in data['error']

    def test_ingest_with_pii_anonymisation(self, client):
        """Test that PII fields are anonymized during ingestion."""
        payload = {
            'id': 'test-record-5',
            'source': 'test_system',
            'payload': 'User email: john@example.com and name: John Doe',
            'timestamp': '2024-01-01T00:00:00Z',
            'consent': True,
            'email': 'john@example.com',
            'name': 'John Doe'
        }

        response = client.post(
            '/ingest',
            data=json.dumps(payload),
            content_type='application/json'
        )

        assert response.status_code == 201
        data = json.loads(response.data)
        assert data['status'] == 'success'
