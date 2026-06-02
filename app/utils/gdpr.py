"""
GDPR compliance utilities for data anonymization and consent checks.
"""
import hashlib
import logging
from typing import Dict, Any, List

logger = logging.getLogger(__name__)

# Fields considered Personally Identifiable Information (PII)
PII_FIELDS: List[str] = ['email', 'name', 'ip_address', 'phone', 'ssn']


def anonymise_record(record: Dict[str, Any]) -> Dict[str, Any]:
    """
    Anonymise a record by replacing PII fields with SHA-256 hashed values.

    Args:
        record: Dictionary containing record data

    Returns:
        Dictionary with PII fields anonymized
    """
    anonymized = record.copy()

    for field in PII_FIELDS:
        if field in anonymized and anonymized[field] is not None:
            original_value = anonymized[field]
            hashed_value = hashlib.sha256(
                str(original_value).encode('utf-8')
            ).hexdigest()
            anonymized[field] = f"HASH:{hashed_value[:16]}"
            logger.info(f"Anonymized field: {field}")

    # Also check nested structures like metadata if present
    if 'metadata' in anonymized and isinstance(anonymized['metadata'], dict):
        for field in PII_FIELDS:
            if field in anonymized['metadata'] and anonymized['metadata'][field] is not None:
                original_value = anonymized['metadata'][field]
                hashed_value = hashlib.sha256(
                    str(original_value).encode('utf-8')
                ).hexdigest()
                anonymized['metadata'][field] = f"HASH:{hashed_value[:16]}"
                logger.info(f"Anonymized nested field: metadata.{field}")

    return anonymized


def check_consent(record: Dict[str, Any]) -> bool:
    """
    Check if a record has proper GDPR consent.

    Args:
        record: Dictionary containing record data

    Returns:
        True if consent is explicitly set to True, False otherwise
    """
    consent = record.get('consent', False)
    if consent is True:
        logger.info("Consent check passed")
        return True
    else:
        logger.warning("Consent check failed: consent not explicitly granted")
        return False


def validate_gdpr_compliance(record: Dict[str, Any]) -> Dict[str, Any]:
    """
    Apply full GDPR compliance pipeline: check consent and anonymise.

    Args:
        record: Dictionary containing record data

    Returns:
        Compliant record with PII anonymized if consent is valid

    Raises:
        ValueError: If consent is not granted
    """
    if not check_consent(record):
        raise ValueError("Record does not have explicit GDPR consent")

    compliant_record = anonymise_record(record)
    logger.info(f"Record passed GDPR compliance validation: {record.get('id', 'unknown')}")
    return compliant_record
