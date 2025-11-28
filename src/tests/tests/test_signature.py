import hashlib
import pytest

from unittest.mock import Mock
from fastapi import Request, HTTPException, status

from core.config import settings
from services.check_sign import Signature


@pytest.mark.asyncio()
class TestSignature:

    @pytest.mark.parametrize(
        'headers, response',
        [
            ({'HTTP_API_SIGN': 'wrong_signature'}, 'Invalid HTTP_API_SIGN wrong_signature'),
            ({}, 'HTTP_API_SIGN is missing!')
        ]
    )
    async def test_check_sign_invalid(self, headers, response):
        mock_request = Mock(spec=Request)
        mock_request.headers = headers

        with pytest.raises(HTTPException) as exception:
            await Signature().__call__(mock_request)

        assert exception.value.detail == response
        assert exception.value.status_code == status.HTTP_403_FORBIDDEN

    async def test_check_sign_valid(self):
        data = 'some data'
        url_path = '/api/v1/'
        string = f'{settings.SECRET_KEY}{url_path}{data}'.lower()
        sign = hashlib.sha256(string.encode()).hexdigest()

        mock_request = Mock(spec=Request)
        mock_request.headers = {'HTTP_API_SIGN': sign}
        mock_request.query_params = data
        mock_request.url.path = url_path

        await Signature().__call__(mock_request)
