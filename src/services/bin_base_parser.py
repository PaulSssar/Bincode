import os
import aiofiles

from aiocsv import AsyncReader
from dataclasses import dataclass
from mimetypes import guess_type

from sqlalchemy.ext.asyncio import AsyncSession
from typing_extensions import Optional

from core.config import settings
from db.bincode_dao import BincodeDAO


@dataclass
class BinBaseParser:
    session: Optional[AsyncSession]
    filename: str

    async def create_bin_objects_from_file(self) -> str:
        path, message = await self.check_path()
        if path:
            data = await self.parse_file(path)
            message = await BincodeDAO.upsert_bincodes(data, self.session)
        return message

    async def check_path(self) -> tuple:
        path = os.path.join(settings.BASE_DIR, self.filename)

        if not os.path.isfile(path):
            return None, f'File {path} not found!'

        if not guess_type(path)[0] == 'text/csv':
            return None, f'Format must be csv!'

        return path, ''

    @staticmethod
    async def parse_file(path: str) -> list:
        bins_in_data = set()
        data = []

        async with aiofiles.open(path, mode='r', encoding='utf-8', newline='') as reader:
            async for row in AsyncReader(reader, delimiter=','):
                row = row[0].split(';')

                if not row[0] in bins_in_data:
                    data.append({
                        'bin': row[0] if len(row) > 0 else None,
                        'payment_system': row[1] if len(row) > 1 else '',
                        'bank': row[2] if len(row) > 2 else '',
                        'card_type': row[3] if len(row) > 3 else '',
                        'level': row[4] if len(row) > 4 else '',
                        'country': row[5] if len(row) > 5 else '',
                        'valid': True,
                        'is_synced': True
                    })

                bins_in_data.add(row[0])

        return data
