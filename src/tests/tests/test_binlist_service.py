import pytest

from unittest.mock import patch, AsyncMock
from http import HTTPStatus

from services import BinListService
from tests.mock_response import MockResponse
from tests.test_data import BINLIST_RESPONSE, FORMED_DATA_FROM_SERVICE


@pytest.mark.asyncio()
class TestBinlistService:
    @patch(
        'aiohttp.ClientSession.get',
        return_value=MockResponse(BINLIST_RESPONSE, HTTPStatus.OK),
        new_callable=AsyncMock
    )
    async def test_get_bin_from_service(self, service_response):
        result = await BinListService().get_bin_from_service('420000')

        assert result == FORMED_DATA_FROM_SERVICE
