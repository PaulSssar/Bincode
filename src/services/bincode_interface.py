import enum
import logging
from dataclasses import dataclass

from fastapi import HTTPException, status
from fastapi_filters import FilterValues
from sqlalchemy.ext.asyncio import AsyncSession

from core.config import settings
from db.bincode_dao import BincodeDAO
from models import BinCode


class BinCodeWebServices(str, enum.Enum):
    BINCODE = settings.BINCODE_NAME
    BINLIST = settings.BINLIST_NAME

    @classmethod
    def get_web_service(cls, web_service):
        from services.bincode import BinCodeService
        from services.binlist import BinListService

        web_services = {
            cls.BINCODE.value: BinCodeService,
            cls.BINLIST.value: BinListService
        }
        return web_services.get(web_service)


@dataclass
class BinCodeInterface:
    session: AsyncSession
    service: str = settings.DEFAULT_BINCODES_SERVICE

    async def _get_bin(self, bincode: str) -> dict:
        bin_code_service = BinCodeWebServices.get_web_service(self.service)
        bin_from_service = await bin_code_service().get_bin_from_service(bincode)
        return bin_from_service

    async def get_bincodes_list(self, filters: FilterValues, offset: int = 0, limit: int = 50):
        return await BincodeDAO().paginate_bincodes_list(self.session, filters, limit, offset)

    async def get_by_bin(self, bin_from_query: str) -> BinCode:
        logging.info(f'Try to get exists bin code, bin:{bin_from_query}')

        bin_from_db = await BincodeDAO().get_bincode(bin_from_query, self.session)

        if bin_from_db:
            logging.info(f'Bincode {bin_from_db.bin} was found in database')
            return bin_from_db

        logging.info(f'Try to get bin code from service, bin:{bin_from_query}')

        data = await self._get_bin(bin_from_query)
        data = await self.check_data_from_service(bin_from_query, data)
        bin_object = await BincodeDAO().create_bincode(data, self.session)

        logging.info(f'Finish new bincode {bin_object}')

        return bin_object

    async def update_bincode(self, bin_from_query: str) -> BinCode:
        bin_from_db = await BincodeDAO().get_bincode(bin_from_query, self.session)

        if not bin_from_db:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Bincode not found."
            )

        data = await self._get_bin(bin_from_query)
        data = await self.check_data_from_service(bin_from_query, data)

        try:
            updated_bin = await BincodeDAO().update_bincode(data, self.session)
            return updated_bin

        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=e
            )

    @staticmethod
    async def check_data_from_service(bin_code: str, data: dict) -> dict:
        if not data.get('valid'):
            logging.info(f'CHECK DATA FROM SERVICE: data: {data} is invalid!')
            data.update(
                {
                    'valid': False,
                    'is_synced': False,
                    'bin': bin_code
                }
            )

        else:
            logging.info(f'CHECK DATA FROM SERVICE: data: {data} is valid.')
            data['is_synced'] = True

        return data
