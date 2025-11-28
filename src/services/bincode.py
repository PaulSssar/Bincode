import logging
import aiohttp

from http import HTTPStatus
from traceback import format_exc
from fastapi import HTTPException, status

from core.config import settings
from services.abstract.base_bin_code import AbstractBinService


class BinCodeService(AbstractBinService):
    api_url = settings.BINCODE_URL
    api_key = settings.BINCODE_API_KEY
    format = 'json'
    params = {
        'format': format,
        'api_key': api_key,
    }

    async def get_bin_from_service(self, bin_code) -> dict:
        if not await self._is_active():
            raise HTTPException(
                status.HTTP_503_SERVICE_UNAVAILABLE,
                f'Service {settings.BINCODE_NAME} unavailable!'
            )

        resp_data = {}
        params = {'bin': bin_code, **self.params}

        try:
            async with aiohttp.ClientSession() as request_session:
                resp = await request_session.get(
                    url=self.api_url,
                    params=params,
                    timeout=settings.REQUESTS_TIMEOUT
                )

                if resp.status == HTTPStatus.OK:
                    resp_data = await resp.json()
                    logging.info(f'Get data from bincode service {resp_data}')

        except Exception:
            logging.error(
                'Error when try to get bin info from bincode service, bin:%s. %s',
                bin_code,
                format_exc()
            )

        formed_data = await self._form_data(resp_data)

        return formed_data

    @classmethod
    async def _is_active(cls) -> bool:
        return cls.api_url and cls.api_key

    @staticmethod
    async def _form_data(data: dict) -> dict:
        data_bincode = {
            'bin': data.get('bin'),
            'card_type': data.get('type', ''),
            'level': data.get('level', ''),
            'valid': data.get('valid', 'false') == 'true',
            'bank': data.get('bank', ''),
            'country': data.get('countrycode', ''),
            'payment_system': data.get('card', ''),
        }

        return data_bincode
