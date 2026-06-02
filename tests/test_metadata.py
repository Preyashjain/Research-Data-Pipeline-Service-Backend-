"""
Test suite for metadata processing functionality.
"""
import pytest
from flask import json
from unittest.mock import patch, MagicMock

from app import create_app
from app.models import db
from app.models.research_record import ResearchRecord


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


@pytest.fixture
def sample_record(app):
    """Create a sample research record for testing."""
    with app.app_context():
        record = ResearchRecord(
            source='test_system',
            payload='Sample research data for metadata extraction',
            consent=True
        )
        db.session.add(record)
        db.session.commit()
        return str(record.id)


class TestMetadata:
    """Test cases for the metadata processing endpoints."""

    def test_process_metadata_valid_record(self, client, sample_record):
        """Test processing metadata for a valid record."""
        payload = {'record_id': sample_record}

        response = client.post(
            '/metadata/process',
            data=json.dumps(payload),
            content_type='application/json'
        )

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['status'] == 'success'
        assert 'metadata' in data['data']
        assert data['data']['record_id'] == sample_record

    def test_process_metadata_missing_record_id(self, client):
        """Test processing metadata without record_id."""
        payload = {}

        response = client.post(
            '/metadata/process',
            data=json.dumps(payload),
            content_type='application/json'
        )

        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['status'] == 'error'
        assert 'record_id' in data['error']

    def test_process_metadata_invalid_record(self, client):
        """Test processing metadata for non-existent record."""
        payload = {'record_id': '00000000-0000-0000-0000-000000000000'}

        response = client.post(
            '/metadata/process',
            data=json.dumps(payload),
            content_type='application/json'
        )

        assert response.status_code == 404
        data = json.loads(response.data)
        assert data['status'] == 'error'
        assert 'not found' in data['error'].lower()

    def test_process_metadata_fallback_extraction(self, client, sample_record):
        """Test fallback metadata extraction when LangChain is unavailable."""
        payload = {'record_id': sample_record}

        # Mock LangChain to raise ImportError
        with patch('app.services.metadata_service.ChatOpenAI', side_effect=ImportError):
            response = client.post(
                '/metadata/process',
                data=json.dumps(payload),
                content_type='application/json'
            )

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['status'] == 'success'
        metadata = data['data']['metadata']
        assert 'tags' in metadata
        assert 'category' in metadata
        assert 'extraction_method' in metadata

    def test_batch_process_metadata(self, app, client):
        """Test batch metadata processing."""
        with app.app_context():
            # Create multiple test records
            record_ids = []
            for i in range(3):
                record = ResearchRecord(
                    source='test_system',
                    payload=f'Test data {i}',
                    consent=True
                )
                db.session.add(record)
                db.session.commit()
                record_ids.append(str(record.id))

        payload = {'record_ids': record_ids}

        response = client.post(
            '/metadata/batch-process',
            data=json.dumps(payload),
            content_type='application/json'
        )

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['status'] == 'success'
        assert data['data']['processed'] >= 0
        assert 'responses' in data['data']

    def test_batch_process_metadata_empty_list(self, client):
        """Test batch metadata processing with empty list."""
        payload = {'record_ids': []}

        response = client.post(
            '/metadata/batch-process',
            data=json.dumps(payload),
            content_type='application/json'
        )

        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['status'] == 'error'
        assert 'non-empty array' in data['error']

    def test_metadata_process_invalid_json(self, client):
        """Test metadata processing with invalid JSON."""
        response = client.post(
            '/metadata/process',
            data='not valid json',
            content_type='application/json'
        )

        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['status'] == 'error'

    def test_metadata_wrong_content_type(self, client):
        """Test metadata processing with wrong content type."""
        response = client.post(
            '/metadata/process',
            data='{"record_id": "test"}',
            content_type='text/plain'
        )

        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['status'] == 'error'
        assert 'application/json' in data['error']

    def test_metadata_extraction_with_keywords(self, app, client):
        """Test metadata extraction identifies keywords in payload."""
        with app.app_context():
            # Create record with identifiable keywords
            record = ResearchRecord(
                source='test_system',
                payload='This is a financial transaction with error handling',
                consent=True
            )
            db.session.add(record)
            db.session.commit()
            record_id = str(record.id)

        payload = {'record_id': record_id}

        response = client.post(
            '/metadata/process',
            data=json.dumps(payload),
            content_type='application/json'
        )

        assert response.status_code == 200
        data = json.loads(response.data)
        metadata = data['data']['metadata']
        # Fallback extractor should identify keywords
        assert any(tag in ['error', 'financial'] for tag in metadata.get('tags', []))
