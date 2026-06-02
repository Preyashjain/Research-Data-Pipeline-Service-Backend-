"""
Integration service for calling external REST APIs with retry logic.
"""
import logging
import time
from typing import Dict, Any, Optional

import requests
from requests.exceptions import RequestException, Timeout, ConnectionError

logger = logging.getLogger(__name__)


class IntegrationService:
    """
    Service for integrating with external REST APIs.

    Provides retry logic with exponential backoff for robust API interactions.
    """

    MAX_RETRIES = 3
    INITIAL_BACKOFF = 1  # seconds
    BACKOFF_MULTIPLIER = 2
    TIMEOUT = 30  # seconds

    @classmethod
    def call_external_api(
        cls,
        url: str,
        method: str = 'GET',
        payload: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None,
        timeout: int = None
    ) -> Dict[str, Any]:
        """
        Call an external REST API with retry logic and exponential backoff.

        Args:
            url: Target API endpoint URL
            method: HTTP method (GET, POST, PUT, DELETE, PATCH)
            payload: Request body data
            headers: Custom headers for the request
            timeout: Request timeout in seconds

        Returns:
            Dictionary containing response status and data
        """
        if timeout is None:
            timeout = cls.TIMEOUT

        method = method.upper()
        if headers is None:
            headers = {'Content-Type': 'application/json'}

        logger.info(f"Starting API call: {method} {url}")

        for attempt in range(1, cls.MAX_RETRIES + 1):
            try:
                response = cls._make_request(
                    method=method,
                    url=url,
                    payload=payload,
                    headers=headers,
                    timeout=timeout
                )

                status_code = response.status_code
                logger.info(f"API call successful: {method} {url} - Status: {status_code} (Attempt {attempt})")

                return {
                    'success': True,
                    'status_code': status_code,
                    'data': response.json() if response.text else None,
                    'text': response.text,
                    'error': None,
                    'attempts': attempt
                }

            except (RequestException, Timeout, ConnectionError) as e:
                logger.warning(
                    f"API call failed (Attempt {attempt}/{cls.MAX_RETRIES}): {method} {url} - {str(e)}"
                )

                if attempt < cls.MAX_RETRIES:
                    backoff_time = cls.INITIAL_BACKOFF * (cls.BACKOFF_MULTIPLIER ** (attempt - 1))
                    logger.info(f"Retrying in {backoff_time} seconds...")
                    time.sleep(backoff_time)
                    continue

                logger.error(f"API call failed after {cls.MAX_RETRIES} attempts: {method} {url}")
                return {
                    'success': False,
                    'status_code': None,
                    'data': None,
                    'text': None,
                    'error': str(e),
                    'attempts': attempt
                }

            except Exception as e:
                logger.error(f"Unexpected error during API call: {str(e)}")
                return {
                    'success': False,
                    'status_code': None,
                    'data': None,
                    'text': None,
                    'error': f"Unexpected error: {str(e)}",
                    'attempts': attempt
                }

    @staticmethod
    def _make_request(
        method: str,
        url: str,
        payload: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None,
        timeout: int = 30
    ) -> requests.Response:
        """
        Make an HTTP request and return the response.

        Args:
            method: HTTP method
            url: Target URL
            payload: Request body
            headers: Request headers
            timeout: Request timeout

        Returns:
            requests.Response object

        Raises:
            RequestException: If the request fails
        """
        if method == 'GET':
            return requests.get(url, headers=headers, timeout=timeout)

        elif method == 'POST':
            return requests.post(url, json=payload, headers=headers, timeout=timeout)

        elif method == 'PUT':
            return requests.put(url, json=payload, headers=headers, timeout=timeout)

        elif method == 'PATCH':
            return requests.patch(url, json=payload, headers=headers, timeout=timeout)

        elif method == 'DELETE':
            return requests.delete(url, headers=headers, timeout=timeout)

        else:
            raise ValueError(f"Unsupported HTTP method: {method}")

    @classmethod
    def call_multiple_apis(cls, api_calls: list) -> Dict[str, Any]:
        """
        Make multiple API calls and aggregate results.

        Args:
            api_calls: List of dictionaries with keys (url, method, payload, headers)

        Returns:
            Dictionary containing aggregated results for all API calls
        """
        results = {
            'total_calls': len(api_calls),
            'successful': 0,
            'failed': 0,
            'responses': []
        }

        for api_call in api_calls:
            response = cls.call_external_api(
                url=api_call.get('url'),
                method=api_call.get('method', 'GET'),
                payload=api_call.get('payload'),
                headers=api_call.get('headers')
            )

            results['responses'].append(response)

            if response['success']:
                results['successful'] += 1
            else:
                results['failed'] += 1

        logger.info(
            f"Batch API calls completed: {results['successful']} successful, {results['failed']} failed"
        )

        return results
