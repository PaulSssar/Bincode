import logging

from http import HTTPStatus
from traceback import format_exc

import aiohttp
from fastapi import HTTPException, status

from core.config import settings
from services.abstract.base_bin_code import AbstractBinService


class BinListService(AbstractBinService):
    api_url = settings.BINLIST_URL
    api_key = settings.BINLIST_API_KEY

    async def get_bin_from_service(self, bin_code: str) -> dict:
        if not await self._is_active():
            raise HTTPException(
                status.HTTP_503_SERVICE_UNAVAILABLE,
                f'Service {settings.BINLIST_NAME} unavailable!'
            )

        resp_data = None

        try:
            async with aiohttp.ClientSession() as request_session:
                resp = await request_session.get(
                    url=self.api_url,
                    params={'bin': bin_code},
                    headers={'X-API-Key': self.api_key},
                    timeout=settings.REQUESTS_TIMEOUT,
                )
                if resp.status == HTTPStatus.OK:
                    resp_data = await resp.json()
                    logging.info(f'Get data from binlist service {resp_data}')

        except Exception:
            logging.error(
                'Error when try to get bin info from binlist service, bin:%s. %s',
                bin_code,
                format_exc()
            )

        resp_data = resp_data or {}
        if not resp_data.get('count', 0) or not resp_data.get('_embedded'):
            logging.warning('Bin not found in binlist service, bin:%s.', bin_code)

        resp_data = resp_data.get('_embedded', {}).get('cards', [])

        try:
            resp_data = resp_data[0]
            resp_data.update({'bin': bin_code})
        except Exception:
            resp_data = {'bin': bin_code}

        formed_data = await self._form_data(resp_data)

        return formed_data

    @classmethod
    async def _is_active(cls) -> bool:
        return cls.api_url and cls.api_key

    @staticmethod
    async def _form_data(data: dict) -> dict:
        account = data.get('account') or {}

        data_bincode = {
            'card_type': account.get('funding', '').upper(),
            'bin': data.pop('bin', ''),
            'valid': bool(data),
            'bank': data.get('issuer', {}).get('name', ''),
            'country': account.get('country', {}).get('code', ''),
            'payment_system': data.get('scheme', {}).get('name', ''),
            'level': data.get('product', {}).get('name', '')
        }

        return data_bincode
