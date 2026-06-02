"""
Test suite for multi-system API integration functionality.
"""
import pytest
import requests_mock
import json

from app.services.integration_service import IntegrationService


class TestIntegration:
    """Test cases for API integration service."""

    def test_call_external_api_get_success(self):
        """Test successful GET request to external API."""
        with requests_mock.Mocker() as m:
            expected_response = {'status': 'ok', 'data': 'test'}
            m.get('https://api.example.com/status', json=expected_response)

            result = IntegrationService.call_external_api(
                url='https://api.example.com/status',
                method='GET'
            )

        assert result['success'] is True
        assert result['status_code'] == 200
        assert result['data'] == expected_response
        assert result['attempts'] == 1

    def test_call_external_api_post_success(self):
        """Test successful POST request to external API."""
        with requests_mock.Mocker() as m:
            expected_response = {'id': '123', 'created': True}
            m.post('https://api.example.com/records', json=expected_response)

            payload = {'name': 'Test Record', 'value': 100}
            result = IntegrationService.call_external_api(
                url='https://api.example.com/records',
                method='POST',
                payload=payload
            )

        assert result['success'] is True
        assert result['status_code'] == 200
        assert result['data'] == expected_response

    def test_call_external_api_put_success(self):
        """Test successful PUT request to external API."""
        with requests_mock.Mocker() as m:
            expected_response = {'id': '123', 'updated': True}
            m.put('https://api.example.com/records/123', json=expected_response)

            payload = {'name': 'Updated Record'}
            result = IntegrationService.call_external_api(
                url='https://api.example.com/records/123',
                method='PUT',
                payload=payload
            )

        assert result['success'] is True
        assert result['status_code'] == 200

    def test_call_external_api_delete_success(self):
        """Test successful DELETE request to external API."""
        with requests_mock.Mocker() as m:
            m.delete('https://api.example.com/records/123', json={'deleted': True})

            result = IntegrationService.call_external_api(
                url='https://api.example.com/records/123',
                method='DELETE'
            )

        assert result['success'] is True
        assert result['status_code'] == 200

    def test_call_external_api_patch_success(self):
        """Test successful PATCH request to external API."""
        with requests_mock.Mocker() as m:
            expected_response = {'id': '123', 'patched': True}
            m.patch('https://api.example.com/records/123', json=expected_response)

            payload = {'status': 'active'}
            result = IntegrationService.call_external_api(
                url='https://api.example.com/records/123',
                method='PATCH',
                payload=payload
            )

        assert result['success'] is True
        assert result['status_code'] == 200

    def test_call_external_api_custom_headers(self):
        """Test API call with custom headers."""
        with requests_mock.Mocker() as m:
            m.get('https://api.example.com/secure', json={'data': 'secure'})

            headers = {'Authorization': 'Bearer token123', 'X-Custom': 'value'}
            result = IntegrationService.call_external_api(
                url='https://api.example.com/secure',
                method='GET',
                headers=headers
            )

        assert result['success'] is True
        assert result['data'] == {'data': 'secure'}

    def test_call_external_api_retry_on_failure(self):
        """Test retry logic on API failure."""
        with requests_mock.Mocker() as m:
            # First two attempts fail, third succeeds
            m.get(
                'https://api.example.com/unstable',
                [
                    {'exc': requests.exceptions.ConnectionError},
                    {'exc': requests.exceptions.Timeout},
                    {'json': {'data': 'success'}, 'status_code': 200}
                ]
            )

            result = IntegrationService.call_external_api(
                url='https://api.example.com/unstable',
                method='GET'
            )

        assert result['success'] is True
        assert result['attempts'] == 3
        assert result['data'] == {'data': 'success'}

    def test_call_external_api_max_retries_exceeded(self):
        """Test max retries exceeded."""
        with requests_mock.Mocker() as m:
            m.get(
                'https://api.example.com/failing',
                exc=requests.exceptions.ConnectionError('Connection failed')
            )

            result = IntegrationService.call_external_api(
                url='https://api.example.com/failing',
                method='GET'
            )

        assert result['success'] is False
        assert result['attempts'] == IntegrationService.MAX_RETRIES
        assert 'Connection failed' in result['error']

    def test_call_external_api_http_error(self):
        """Test handling of HTTP error responses."""
        with requests_mock.Mocker() as m:
            m.get(
                'https://api.example.com/not-found',
                status_code=404,
                json={'error': 'Not found'}
            )

            result = IntegrationService.call_external_api(
                url='https://api.example.com/not-found',
                method='GET'
            )

        assert result['success'] is True  # Status code is returned regardless
        assert result['status_code'] == 404

    def test_call_external_api_timeout(self):
        """Test handling of request timeout."""
        with requests_mock.Mocker() as m:
            m.get(
                'https://api.example.com/slow',
                exc=requests.exceptions.Timeout('Request timeout')
            )

            result = IntegrationService.call_external_api(
                url='https://api.example.com/slow',
                method='GET',
                timeout=5
            )

        assert result['success'] is False
        assert 'timeout' in result['error'].lower()

    def test_call_multiple_apis(self):
        """Test batch API calls."""
        with requests_mock.Mocker() as m:
            m.get('https://api.example.com/status', json={'status': 'ok'})
            m.post('https://api.example.com/records', json={'id': '123'})
            m.get('https://api.example.com/invalid', status_code=500)

            api_calls = [
                {
                    'url': 'https://api.example.com/status',
                    'method': 'GET'
                },
                {
                    'url': 'https://api.example.com/records',
                    'method': 'POST',
                    'payload': {'name': 'test'}
                },
                {
                    'url': 'https://api.example.com/invalid',
                    'method': 'GET'
                }
            ]

            result = IntegrationService.call_multiple_apis(api_calls)

        assert result['total_calls'] == 3
        assert result['successful'] >= 2
        assert 'responses' in result

    def test_call_external_api_empty_response(self):
        """Test handling of empty response."""
        with requests_mock.Mocker() as m:
            m.get('https://api.example.com/empty', text='', status_code=204)

            result = IntegrationService.call_external_api(
                url='https://api.example.com/empty',
                method='GET'
            )

        assert result['success'] is True
        assert result['status_code'] == 204

    def test_call_external_api_invalid_method(self):
        """Test handling of invalid HTTP method."""
        with pytest.raises(ValueError):
            IntegrationService._make_request(
                method='INVALID',
                url='https://api.example.com/test'
            )

    def test_exponential_backoff_timing(self):
        """Test exponential backoff increases between retries."""
        # This test verifies the backoff calculation
        backoff_1 = IntegrationService.INITIAL_BACKOFF * (
            IntegrationService.BACKOFF_MULTIPLIER ** 0
        )
        backoff_2 = IntegrationService.INITIAL_BACKOFF * (
            IntegrationService.BACKOFF_MULTIPLIER ** 1
        )
        backoff_3 = IntegrationService.INITIAL_BACKOFF * (
            IntegrationService.BACKOFF_MULTIPLIER ** 2
        )

        assert backoff_1 < backoff_2 < backoff_3
        assert backoff_1 == 1
        assert backoff_2 == 2
        assert backoff_3 == 4


# Import requests to use in test
import requests
