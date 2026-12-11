# Research Data Pipeline & Service Backend

A Flask REST API for ingesting and managing research records. It checks consent and anonymises personal data before storage, extracts tags with an LLM through LangChain, and forwards records to other systems with retries. PostgreSQL, Docker Compose and a pytest suite are included.

> The privacy helpers implement consent checks and PII anonymisation as GDPR-minded design choices. They are not a legal compliance review.

## Overview

This backend service provides a complete pipeline for handling research data lifecycle management. It features:

- **Data Ingestion API**: Accept and validate research records with GDPR consent checks
- **Metadata Processing**: LLM-powered extraction of tags and categories using LangChain
- **Multi-System Integration**: Generic REST API integration with retry logic and exponential backoff
- **Privacy helpers**: PII anonymisation and consent verification
- **PostgreSQL Backend**: Persistent storage with JSONB support for metadata
- **Containerized Deployment**: Docker & Docker Compose for easy deployment

## Technology Stack

| Component | Technology | Version |
|-----------|-----------|---------|
| **Language** | Python | 3.11+ |
| **Web Framework** | Flask | 3.0.0 |
| **ORM** | SQLAlchemy | 2.0.23 |
| **Database** | PostgreSQL | 15 |
| **Database Driver** | psycopg2-binary | 2.9.9 |
| **LLM Integration** | LangChain | 0.1.4 |
| **LLM Provider** | OpenAI (ChatGPT) | via LangChain |
| **HTTP Client** | requests | 2.31.0 |
| **Environment** | python-dotenv | 1.0.0 |
| **Testing** | pytest | 7.4.3 |
| **API Mocking** | requests-mock | 1.11.0 |
| **App Server** | gunicorn | 21.2.0 |
| **Containerization** | Docker | Latest |
| **Orchestration** | Docker Compose | 3.9 |

## Prerequisites

- **Docker** and **Docker Compose** (recommended for local development)
- **Python 3.11+** (for local development without Docker)
- **PostgreSQL 15+** (if not using Docker)
- **OpenAI API Key** (optional, for LLM metadata processing)

## Quick Start with Docker Compose

### 1. Clone and Navigate

```bash
git clone https://github.com/Preyashjain/Research-Data-Pipeline-Service-Backend-.git
cd Research-Data-Pipeline-Service-Backend-
```

### 2. Create Environment File

```bash
cp .env.example .env
```

Edit `.env` to add your OpenAI API key (optional):

```bash
OPENAI_API_KEY=sk-your-key-here
```

### 3. Start Services

```bash
docker-compose up -d
```

This will:
- Build the Flask application image
- Start the Flask app on `http://localhost:5000`
- Start PostgreSQL on `http://localhost:5432`
- Initialize the database schema

### 4. Verify Services

```bash
curl http://localhost:5000/health
```

Expected response:

```json
{
  "status": "success",
  "data": {
    "service": "Research Data Pipeline",
    "version": "1.0.0",
    "health": "healthy"
  },
  "error": null
}
```

### 5. Stop Services

```bash
docker-compose down
```

To also remove persistent database volume:

```bash
docker-compose down -v
```

## Local Development (Without Docker)

### 1. Create Virtual Environment

```bash
python3.11 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Setup Environment

```bash
cp .env.example .env
```

Edit `.env` with local database URL:

```bash
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/research_data
```

### 4. Create PostgreSQL Database

```bash
# Create database and user
createdb research_data
psql research_data < docker/init.sql
```

### 5. Run Application

```bash
python wsgi.py
```

Application starts on `http://localhost:5000`

## API Endpoint Reference

### Health Check

**GET** `/health`

Check service health and availability.

**Response (200):**
```json
{
  "status": "success",
  "data": {
    "service": "Research Data Pipeline",
    "version": "1.0.0",
    "health": "healthy"
  },
  "error": null
}
```

### Data Ingestion

**POST** `/ingest`

Submit a new research record for ingestion.

**Request Body:**
```json
{
  "id": "record-uuid-or-identifier",
  "source": "source_system_name",
  "payload": "Raw research data as text",
  "timestamp": "2024-01-01T12:00:00Z",
  "consent": true,
  "email": "optional@example.com",
  "name": "Optional Name"
}
```

**Response (201 - Success):**
```json
{
  "status": "success",
  "data": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "created_at": "2024-01-15T10:30:45.123456"
  },
  "error": null
}
```

**Response (400 - Validation Error):**
```json
{
  "status": "error",
  "data": null,
  "error": "Missing required fields: consent, timestamp"
}
```

**Response (400 - GDPR Compliance Error):**
```json
{
  "status": "error",
  "data": null,
  "error": "GDPR compliance failed: Record does not have explicit GDPR consent"
}
```

### Metadata Processing

**POST** `/metadata/process`

Extract and process metadata for a record using LLM.

**Request Body:**
```json
{
  "record_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

**Response (200 - Success):**
```json
{
  "status": "success",
  "data": {
    "record_id": "550e8400-e29b-41d4-a716-446655440000",
    "metadata": {
      "tags": ["research", "health"],
      "category": "health",
      "language": "en",
      "quality_score": 85
    },
    "updated_at": "2024-01-15T10:35:22.654321"
  },
  "error": null
}
```

**Response (404 - Record Not Found):**
```json
{
  "status": "error",
  "data": null,
  "error": "Record not found"
}
```

### Batch Metadata Processing

**POST** `/metadata/batch-process`

Process metadata for multiple records.

**Request Body:**
```json
{
  "record_ids": [
    "550e8400-e29b-41d4-a716-446655440000",
    "660e8400-e29b-41d4-a716-446655440001",
    "770e8400-e29b-41d4-a716-446655440002"
  ]
}
```

**Response (200 - Success):**
```json
{
  "status": "success",
  "data": {
    "total_calls": 3,
    "processed": 2,
    "failed": 1,
    "details": [
      {
        "record_id": "770e8400-e29b-41d4-a716-446655440002",
        "error": "Record not found"
      }
    ]
  },
  "error": null
}
```

## Running Tests

### Test All

```bash
pytest
```

### Test with Coverage

```bash
pytest --cov=app tests/
```

### Test Specific Module

```bash
pytest tests/test_ingest.py -v
pytest tests/test_metadata.py -v
pytest tests/test_integration.py -v
```

### Test Output

```
tests/test_ingest.py::TestIngest::test_health_check PASSED
tests/test_ingest.py::TestIngest::test_ingest_valid_payload PASSED
tests/test_ingest.py::TestIngest::test_ingest_missing_consent PASSED
tests/test_metadata.py::TestMetadata::test_process_metadata_valid_record PASSED
tests/test_integration.py::TestIntegration::test_call_external_api_get_success PASSED
...

======================== 25 passed in 2.34s ========================
```

## Environment Variables

### Configuration Table

| Variable | Default | Required | Description |
|----------|---------|----------|-------------|
| `DATABASE_URL` | postgresql://postgres:postgres@db:5432/research_data | Yes | PostgreSQL connection string |
| `FLASK_ENV` | development | No | Flask environment (development, production, testing) |
| `FLASK_DEBUG` | False | No | Enable debug mode (production: False) |
| `SECRET_KEY` | dev-secret-key | Yes | Flask session secret (change in production) |
| `OPENAI_API_KEY` | (empty) | No | OpenAI API key for LLM metadata extraction |
| `HOST` | 0.0.0.0 | No | Server bind address |
| `PORT` | 5000 | No | Server port |

### Example .env File

```bash
# Database Configuration
DATABASE_URL=postgresql://postgres:postgres@db:5432/research_data

# Flask Configuration
FLASK_ENV=development
FLASK_DEBUG=False
SECRET_KEY=your_secret_key_here_change_in_production

# OpenAI / LangChain Configuration
OPENAI_API_KEY=sk-your-openai-key

# Server Configuration
HOST=0.0.0.0
PORT=5000
```

## Project Structure

```
Research-Data-Pipeline-Service-Backend-/
├── app/
│   ├── __init__.py              # Flask app factory
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── health.py            # GET /health endpoint
│   │   ├── ingest.py            # POST /ingest endpoint
│   │   └── metadata.py          # POST /metadata/* endpoints
│   ├── services/
│   │   ├── __init__.py
│   │   ├── ingestion_service.py    # Data ingestion logic
│   │   ├── metadata_service.py     # Metadata extraction & processing
│   │   └── integration_service.py  # Multi-system REST integration
│   ├── models/
│   │   ├── __init__.py          # SQLAlchemy db instance
│   │   └── research_record.py   # ResearchRecord ORM model
│   └── utils/
│       ├── __init__.py
│       └── gdpr.py              # Consent and anonymisation helpers
├── tests/
│   ├── conftest.py              # Pytest configuration
│   ├── test_ingest.py           # Ingestion endpoint tests
│   ├── test_metadata.py         # Metadata processing tests
│   └── test_integration.py      # API integration tests
├── docker/
│   └── init.sql                 # PostgreSQL initialization script
├── Dockerfile                   # Multi-stage Docker build
├── docker-compose.yml           # Docker Compose orchestration
├── wsgi.py                      # WSGI entry point for gunicorn
├── requirements.txt             # Python dependencies
├── .env.example                 # Environment template
├── .gitignore                   # Git ignore rules
└── README.md                    # This file
```

## Database Schema

### research_records Table

```sql
CREATE TABLE research_records (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    source VARCHAR(255) NOT NULL,
    payload TEXT NOT NULL,
    metadata JSONB,
    consent BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes
CREATE INDEX idx_source ON research_records(source);
CREATE INDEX idx_created_at ON research_records(created_at);
CREATE INDEX idx_consent ON research_records(consent);
```

## Privacy helpers (GDPR-minded)

### PII Anonymization

The service automatically anonymizes Personally Identifiable Information (PII) fields before persisting records:

**Detected PII Fields:**
- `email`
- `name`
- `ip_address`
- `phone`
- `ssn`

**Anonymization Method:**
- SHA-256 hashing with truncation
- Format: `HASH:<first-16-chars-of-hash>`

**Example:**

Input:
```json
{
  "name": "John Doe",
  "email": "john@example.com",
  "payload": "Research data",
  "consent": true
}
```

Stored:
```json
{
  "name": "HASH:e3b0c44298fc1c14",
  "email": "HASH:8f14e45fceea167a",
  "payload": "Research data",
  "consent": true
}
```

### Consent Requirement

- All records **must** include `"consent": true`
- Records without explicit consent are rejected with `400 Bad Request`
- Error message: `"GDPR compliance failed: Record does not have explicit GDPR consent"`

## LLM Metadata Extraction

The service uses LangChain with OpenAI's GPT-3.5-turbo model to intelligently extract metadata.

### Fallback Mode

If OpenAI API key is not configured or API calls fail, the service falls back to keyword-based extraction:

**Detected Keywords:**
- `error`, `exception` → `error` tag
- `success`, `completed` → `success` tag
- `user`, `account` → `user_data` tag
- `financial`, `payment` → `financial` tag
- `health`, `medical` → `health` tag

**Extracted Metadata:**
```json
{
  "tags": ["error", "financial"],
  "category": "financial",
  "language": "en",
  "quality_score": 45,
  "extraction_method": "fallback"
}
```

## API Integration

### Retry Logic

The `IntegrationService` provides robust API integration with automatic retry and backoff:

**Configuration:**
- Max retries: 3
- Initial backoff: 1 second
- Backoff multiplier: 2 (exponential)
- Request timeout: 30 seconds

**Retry Sequence:**
1. Attempt 1 → immediate
2. Attempt 2 → wait 1s
3. Attempt 3 → wait 2s
4. Attempt 4 → wait 4s (fails after max retries)

**Handled Exceptions:**
- `ConnectionError`
- `Timeout`
- `RequestException`

### Example Usage

```python
from app.services.integration_service import IntegrationService

# Single API call
result = IntegrationService.call_external_api(
    url='https://api.example.com/data',
    method='POST',
    payload={'key': 'value'}
)

# Batch API calls
results = IntegrationService.call_multiple_apis([
    {'url': 'https://api1.example.com', 'method': 'GET'},
    {'url': 'https://api2.example.com', 'method': 'POST', 'payload': {...}}
])
```

## Logging

All operations are logged to stdout with structured format:

```
2024-01-15 10:30:45,123 - app - INFO - Flask app created with config: development
2024-01-15 10:30:46,456 - app.routes.ingest - INFO - Ingest request received
2024-01-15 10:30:46,789 - app.services.ingestion_service - INFO - Record successfully ingested: 550e8400-e29b-41d4-a716-446655440000
2024-01-15 10:30:47,012 - app.utils.gdpr - INFO - Anonymized field: email
```

## Docker Deployment

### Build Image

```bash
docker build -t research-pipeline:latest .
```

### Run Container

```bash
docker run -d \
  --name research-pipeline \
  -p 5000:5000 \
  -e DATABASE_URL=postgresql://postgres:postgres@db:5432/research_data \
  -e FLASK_ENV=production \
  -e SECRET_KEY=production-secret-key \
  research-pipeline:latest
```

### Health Check

```bash
docker ps | grep research-pipeline
# Should show STATUS: Up X minutes (healthy)
```

## Troubleshooting

### Database Connection Errors

**Error:** `could not connect to server: Connection refused`

**Solution:**
```bash
# Ensure PostgreSQL is running
docker-compose up -d db

# Check database connection
psql postgresql://postgres:postgres@localhost:5432/research_data
```

### OpenAI API Errors

**Error:** `Connection timeout from OpenAI`

**Solution:**
- Verify API key in `.env`
- Check internet connectivity
- Service falls back to keyword-based extraction automatically

### Port Already in Use

**Error:** `Address already in use`

**Solution:**
```bash
# Kill existing process
lsof -ti:5000 | xargs kill -9

# Or use different port
docker-compose -f docker-compose.yml -p research down
PORT=5001 docker-compose up -d
```

## Performance Considerations

- **Connection Pooling**: SQLAlchemy configured with pool_pre_ping
- **Batch Processing**: Use `/metadata/batch-process` for multiple records
- **Database Indexes**: Indexed on `source`, `created_at`, `consent` for fast queries
- **Gunicorn Workers**: 4 workers by default, adjust based on CPU cores
- **Request Timeout**: 30 seconds per external API call

## Security Best Practices

1. **Secrets Management:**
   - Never commit `.env` file
   - Use unique `SECRET_KEY` per environment
   - Rotate keys regularly

2. **Database:**
   - Use strong PostgreSQL passwords in production
   - Enable SSL connections
   - Restrict network access to database

3. **API:**
   - Implement rate limiting (nginx/reverse proxy)
   - Use HTTPS in production
   - Validate all input payloads
   - Implement API authentication/authorization

4. **GDPR:**
   - Regularly audit PII anonymization
   - Maintain consent audit trail
   - Implement data retention policies

## Support & Contribution

For issues, feature requests, or contributions, please refer to the project repository.

## License

© 2024 Research Data Pipeline Team. All rights reserved.
