import pytest

from http import HTTPStatus
from unittest.mock import patch, AsyncMock

from services import BinCodeService
from tests.mock_response import MockResponse
from tests.test_data import BINCODE_RESPONSE, FORMED_DATA_FROM_SERVICE


@pytest.mark.asyncio()
class TestBinlistService:
    @patch(
        'aiohttp.ClientSession.get',
        return_value=MockResponse(BINCODE_RESPONSE, HTTPStatus.OK),
        new_callable=AsyncMock
    )
    async def test_get_bin_from_service(self, service_response):
        result = await BinCodeService().get_bin_from_service('420000')

        assert result == FORMED_DATA_FROM_SERVICE
