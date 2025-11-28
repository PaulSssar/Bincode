import os
from unittest.mock import patch

import pytest

from core.config import settings
from services.bin_base_parser import BinBaseParser


@pytest.mark.asyncio()
class TestBinBaseParser:
    @patch('db.bincode_dao.BincodeDAO.upsert_bincodes', return_value='Successfully updated')
    async def test_create_bin_obj_from_file(self, msg, bincodes_file):
        filename, _ = bincodes_file
        message = await BinBaseParser(None, filename).create_bin_objects_from_file()

        assert message == 'Successfully updated'

    async def test_check_path_invalid_format(self):
        path = 'invalid_format.doc'
        try:
            open(path, 'a').close()
            checked_path, message = await BinBaseParser(None, path).check_path()
        finally:
            os.remove(path)

        assert not checked_path
        assert message == 'Format must be csv!'

    async def test_check_path_not_exist(self):
        path = 'notexisting.csv'
        checked_path, message = await BinBaseParser(None, path).check_path()

        assert not checked_path
        assert message == f'File {os.path.join(settings.BASE_DIR, path)} not found!'

    async def test_check_path_valid(self, bincodes_file):
        filename, _ = bincodes_file
        checked_path, message = await BinBaseParser(None, filename).check_path()

        assert checked_path == os.path.join(settings.BASE_DIR, filename)
        assert message == ''

    async def test_parse_file(self, bincodes_file):
        filename, data = bincodes_file

        data = data[0].split(';')
        expected_data = {
            'bank': data[2],
            'bin': data[0],
            'card_type': data[3],
            'country': data[5],
            'is_synced': True,
            'level': data[4],
            'payment_system': data[1],
            'valid': True
        }

        path = os.path.join(settings.BASE_DIR, filename)

        result = await BinBaseParser(None, bincodes_file).parse_file(path)

        assert result[0] == expected_data
