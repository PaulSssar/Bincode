import pytest

from core.config import settings
from fastapi import status
from unittest.mock import patch, AsyncMock
from urllib import parse

from tests.test_data import SERVICE_RESPONSE, SERVICE_RESPONSE_LIST, BIN_OBJECT


@pytest.mark.asyncio()
class TestBincodesApi:
    URL_LIST_BINCODES = '/api/v1/bincodes/all'
    URL_GET_BY_BIN = '/api/v1/bincodes/get_by_bin'
    URL_UPDATE_BIN = '/api/v1/bincodes/update_bin'

    @patch(
        'services.bincode_interface.BinCodeInterface.get_by_bin',
        return_value=BIN_OBJECT,
        new_callable=AsyncMock
    )
    @pytest.mark.parametrize('service_name', [settings.BINLIST_NAME, settings.BINCODE_NAME])
    async def test_get_by_bin(
            self,
            bin_from_db,
            client,
            service_name,
            create_sign,
    ):
        params = {
            'bin_code': '420000',
            'bin_code_service': service_name
        }
        response = await self.get_response(create_sign, client, params, self.URL_GET_BY_BIN)

        assert response.status_code == status.HTTP_200_OK
        assert response.json() == SERVICE_RESPONSE

    @patch('db.bincode_dao.BincodeDAO.get_bincode', return_value=None)
    async def test_update_nonexistent_in_db_bin(self, bin_ib_db, client, create_sign):
        params = {
            'bin_code': '420000'
        }
        response = await self.get_response(create_sign, client, params, self.URL_UPDATE_BIN)

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == {'detail': 'Bincode not found.'}

    @patch(
        'services.bincode_interface.BinCodeInterface.update_bincode',
        return_value=BIN_OBJECT,
        new_callable=AsyncMock
    )
    @pytest.mark.parametrize('service_name', [settings.BINLIST_NAME, settings.BINCODE_NAME])
    async def test_update_bin_from_bincode(
            self,
            updated_bin_obj,
            client,
            service_name,
            create_sign,
    ):
        params = {
            'bin_code': '420000',
            'bin_code_service': service_name
        }
        response = await self.get_response(create_sign, client, params, self.URL_UPDATE_BIN)

        assert response.status_code == status.HTTP_200_OK
        assert response.json() == SERVICE_RESPONSE

    @patch(
        'db.bincode_dao.BincodeDAO.paginate_bincodes_list',
        return_value=SERVICE_RESPONSE_LIST,
        new_callable=AsyncMock
    )
    async def test_get_bincodes_list(self, mock_response, client, create_sign):
        params = {'limit': 2, 'offset': 2}
        response = await self.get_response(create_sign, client, params, self.URL_LIST_BINCODES)

        assert response.status_code == status.HTTP_200_OK
        assert response.json() == SERVICE_RESPONSE_LIST

    async def test_missing_sign_in_headers(self, client):
        response = await client.get(self.URL_LIST_BINCODES)

        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert response.json() == {'detail': 'HTTP_API_SIGN is missing!'}

    async def test_invalid_sign(self, client, create_sign):
        params = {'page': 1, 'size': 1}
        invalid_sign = await create_sign(self.URL_LIST_BINCODES[::-1], parse.urlencode(params))
        headers = {'HTTP_API_SIGN': invalid_sign}

        response = await client.get(self.URL_LIST_BINCODES, params=params, headers=headers)

        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert response.json() == {'detail': f'Invalid HTTP_API_SIGN {invalid_sign}'}

    @staticmethod
    async def get_response(create_sign, client, params, url):
        sign = await create_sign(url, parse.urlencode(params))
        headers = {'HTTP_API_SIGN': sign}

        return await client.get(url, headers=headers, params=params)
