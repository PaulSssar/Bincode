import hashlib
import logging

from fastapi import Request, HTTPException, status

from core.config import settings


class Signature:

    async def __call__(self, request: Request):
        await self._check_sign(request)

    @staticmethod
    async def _create_sign(data_str: str) -> str:
        pre_sign_str = f'{settings.SECRET_KEY}{data_str}'.lower()
        sign = hashlib.sha256(pre_sign_str.encode()).hexdigest()
        return sign

    async def _check_sign(self, request: Request):
        sign = request.headers.get('HTTP_API_SIGN')
        string = f'{request.url.path}{str(request.query_params)}'

        if not sign:
            message = 'HTTP_API_SIGN is missing!'
            logging.info(message)
            raise HTTPException(status.HTTP_403_FORBIDDEN, message)

        expected_sign = await self._create_sign(str(string).lower())

        if not expected_sign == sign:
            message = f'Invalid HTTP_API_SIGN {sign}'
            logging.info(message)
            raise HTTPException(status.HTTP_403_FORBIDDEN, message)
