import pytest

from fastapi import HTTPException, status
from unittest.mock import patch, AsyncMock

from core.config import settings
from services.bincode_interface import BinCodeInterface
from tests.test_data import SERVICE_RESPONSE, BIN_OBJECT, UPDATED_BIN_OBJ


@pytest.mark.asyncio()
class TestBincodeInterface:

    @patch('db.bincode_dao.BincodeDAO.get_bincode', return_value=None)
    @pytest.mark.parametrize(
        'service_name, mocked_response_function',
        [
            (settings.BINLIST_NAME, 'services.binlist.BinListService.get_bin_from_service'),
            (settings.BINCODE_NAME, 'services.bincode.BinCodeService.get_bin_from_service')
        ]
    )
    async def test_get_bin(
            self,
            bin_in_db,
            service_name,
            mocked_response_function,
            client,
            mocker
    ):
        mock_response_from_service = mocker.patch(mocked_response_function, new_callable=AsyncMock)
        mock_response_from_service.return_value = SERVICE_RESPONSE
        result = await BinCodeInterface(client, service_name)._get_bin('420000')
        assert result == SERVICE_RESPONSE

    @patch('db.bincode_dao.BincodeDAO.get_bincode', return_value=None)
    @patch('db.bincode_dao.BincodeDAO.create_bincode', return_value=BIN_OBJECT)
    @pytest.mark.parametrize(
        'service_name, mocked_response_function',
        [
            (settings.BINLIST_NAME, 'services.binlist.BinListService.get_bin_from_service'),
            (settings.BINCODE_NAME, 'services.bincode.BinCodeService.get_bin_from_service')
        ]
    )
    async def test_get_by_bin_from_service(
            self,
            bin_in_db,
            created_bin,
            service_name,
            mocked_response_function,
            client,
            mocker
    ):
        mock_response_from_service = mocker.patch(mocked_response_function, new_callable=AsyncMock)
        mock_response_from_service.return_value = SERVICE_RESPONSE
        result = await BinCodeInterface(client, service_name).get_by_bin('420000')
        assert result == BIN_OBJECT

    @patch('db.bincode_dao.BincodeDAO.get_bincode', return_value=BIN_OBJECT)
    @pytest.mark.parametrize(
        'service_name',
        [
            settings.BINLIST_NAME,
            settings.BINCODE_NAME
        ]
    )
    async def test_get_by_bin_from_db(
            self,
            bin_in_db,
            service_name,
            client
    ):
        result = await BinCodeInterface(client, service_name).get_by_bin('420000')
        assert result == BIN_OBJECT

    @patch('db.bincode_dao.BincodeDAO.get_bincode', return_value=BIN_OBJECT)
    @patch('db.bincode_dao.BincodeDAO.update_bincode', return_value=UPDATED_BIN_OBJ)
    @pytest.mark.parametrize(
        'service_name, mocked_response_function',
        [
            (settings.BINLIST_NAME, 'services.binlist.BinListService.get_bin_from_service'),
            (settings.BINCODE_NAME, 'services.bincode.BinCodeService.get_bin_from_service')
        ]
    )
    async def test_update_bincode(
            self,
            bin_in_db,
            updated_bin,
            service_name,
            mocked_response_function,
            client,
            mocker
    ):
        mock_response_from_service = mocker.patch(mocked_response_function, new_callable=AsyncMock)
        mock_response_from_service.return_value = SERVICE_RESPONSE
        result = await BinCodeInterface(client, service_name).update_bincode('420000')

        assert result == UPDATED_BIN_OBJ

    @patch('db.bincode_dao.BincodeDAO.get_bincode', return_value=None)
    @pytest.mark.parametrize(
        'service_name',
        [
            settings.BINLIST_NAME,
            settings.BINCODE_NAME
        ]
    )
    async def test_update_nonexisting_bincode(
            self,
            bin_in_db,
            service_name,
            client
    ):
        with pytest.raises(HTTPException) as e:
            await BinCodeInterface(client, service_name).update_bincode('420000')

        assert e.value.status_code == status.HTTP_404_NOT_FOUND
        assert e.value.detail == 'Bincode not found.'

    async def test_check_data_from_service(self, client):
        SERVICE_RESPONSE.update({'is_synced': False})
        result = await BinCodeInterface(client).check_data_from_service('42000', SERVICE_RESPONSE)

        assert result['is_synced']

    async def test_check_data_from_service_invalid(self, client):
        bin_ = '42000'

        result = await BinCodeInterface(client).check_data_from_service(bin_, {})

        assert not result['is_synced']
        assert not result['valid']
        assert result['bin'] == bin_
