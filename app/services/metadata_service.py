"""
Metadata processing service using LangChain for LLM-assisted extraction.
"""
import logging
import json
from typing import Dict, Any, Optional, Tuple

from app.models import db
from app.models.research_record import ResearchRecord

logger = logging.getLogger(__name__)


class MetadataService:
    """
    Service for extracting and processing metadata using LangChain.

    Uses LLM chains to extract structured metadata from raw payloads.
    """

    @classmethod
    def process_metadata(cls, record_id: str) -> Tuple[Dict[str, Any], int]:
        """
        Process metadata for a record using LLM extraction.

        Args:
            record_id: UUID of the record to process

        Returns:
            Tuple of (response_dict, status_code)
        """
        try:
            # Retrieve record from database
            record = ResearchRecord.query.filter_by(id=record_id).first()

            if not record:
                logger.warning(f"Record not found for metadata processing: {record_id}")
                return {
                    'status': 'error',
                    'data': None,
                    'error': 'Record not found'
                }, 404

            # Extract metadata from payload
            metadata = cls._extract_metadata_with_llm(record.payload)

            # Update record with metadata
            record.metadata = metadata
            db.session.commit()

            logger.info(f"Metadata successfully processed for record: {record_id}")

            return {
                'status': 'success',
                'data': {
                    'record_id': str(record.id),
                    'metadata': metadata,
                    'updated_at': record.created_at.isoformat() if record.created_at else None
                },
                'error': None
            }, 200

        except Exception as e:
            db.session.rollback()
            logger.error(f"Metadata processing error: {str(e)}")
            return {
                'status': 'error',
                'data': None,
                'error': 'Failed to process metadata'
            }, 500

    @classmethod
    def _extract_metadata_with_llm(cls, payload: str) -> Dict[str, Any]:
        """
        Extract metadata tags from payload using LangChain.

        Uses OpenAI's ChatOpenAI model to intelligently extract tags and categories.
        Falls back to basic extraction if no API key is configured.

        Args:
            payload: Raw payload text to extract metadata from

        Returns:
            Dictionary containing extracted metadata
        """
        try:
            from langchain_openai import ChatOpenAI
            from langchain.prompts import PromptTemplate
            from langchain.chains import LLMChain

            # Initialize LLM
            llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0)

            # Create prompt template for metadata extraction
            template = """Extract metadata tags and categories from the following research data.
Return a JSON object with keys: tags (list), category (string), language (string), and quality_score (0-100).

Data: {data}

Return ONLY valid JSON, no additional text."""

            prompt = PromptTemplate(
                template=template,
                input_variables=["data"]
            )

            chain = LLMChain(llm=llm, prompt=prompt)

            # Truncate payload for API limits
            truncated_payload = payload[:500]
            result = chain.run(data=truncated_payload)

            # Parse JSON response
            try:
                metadata = json.loads(result)
            except json.JSONDecodeError:
                logger.warning("Failed to parse LLM response as JSON, using fallback")
                metadata = cls._fallback_metadata_extraction(payload)

            return metadata

        except ImportError:
            logger.info("LangChain not available, using fallback metadata extraction")
            return cls._fallback_metadata_extraction(payload)

        except Exception as e:
            logger.warning(f"LLM extraction failed: {str(e)}, using fallback")
            return cls._fallback_metadata_extraction(payload)

    @classmethod
    def _fallback_metadata_extraction(cls, payload: str) -> Dict[str, Any]:
        """
        Fallback metadata extraction using basic text analysis.

        Args:
            payload: Raw payload text to extract metadata from

        Returns:
            Dictionary containing basic extracted metadata
        """
        # Basic extraction based on keywords
        payload_lower = payload.lower()

        tags = []
        if 'error' in payload_lower or 'exception' in payload_lower:
            tags.append('error')
        if 'success' in payload_lower or 'completed' in payload_lower:
            tags.append('success')
        if 'user' in payload_lower or 'account' in payload_lower:
            tags.append('user_data')
        if 'financial' in payload_lower or 'payment' in payload_lower:
            tags.append('financial')
        if 'health' in payload_lower or 'medical' in payload_lower:
            tags.append('health')

        # Determine category
        category = 'general'
        if tags:
            category = tags[0]

        # Estimate quality
        quality_score = min(100, len(payload) // 10)

        metadata = {
            'tags': tags if tags else ['unclassified'],
            'category': category,
            'language': 'en',
            'quality_score': quality_score,
            'extraction_method': 'fallback'
        }

        logger.info(f"Fallback metadata extracted: {metadata}")
        return metadata

    @classmethod
    def batch_process_metadata(cls, record_ids: list) -> Tuple[Dict[str, Any], int]:
        """
        Process metadata for multiple records in batch.

        Args:
            record_ids: List of record UUIDs to process

        Returns:
            Tuple of (response_dict, status_code)
        """
        results = {
            'processed': 0,
            'failed': 0,
            'details': []
        }

        for record_id in record_ids:
            response, status_code = cls.process_metadata(record_id)

            if status_code == 200:
                results['processed'] += 1
            else:
                results['failed'] += 1
                results['details'].append({
                    'record_id': record_id,
                    'error': response.get('error')
                })

        logger.info(f"Batch metadata processing completed: {results['processed']} processed, {results['failed']} failed")

        return {
            'status': 'success',
            'data': results,
            'error': None
        }, 200
