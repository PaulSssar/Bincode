import hashlib
import os
import aiocsv
import aiofiles
import pytest_asyncio

from httpx import AsyncClient, ASGITransport
from typing import AsyncGenerator

from core.config import settings
from main import app
from tests.factory import BincodeFactory, fake


@pytest_asyncio.fixture()
async def client() -> AsyncGenerator[AsyncClient, None]:
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://testserver") as async_client:
        yield async_client


@pytest_asyncio.fixture()
async def create_sign():
    async def inner(url_path, query_params):
        string = settings.SECRET_KEY + url_path + query_params
        sign = hashlib.sha256(string.encode()).hexdigest()
        return sign

    return inner


@pytest_asyncio.fixture(name="bincodes_file")
async def create_bincodes_file():
    bins = []
    for i in range(50):
        while True:
            bin_ = fake.credit_card_number()[:6]
            if bin_ not in bins:
                break
        bin_obj = BincodeFactory.build(
            bin=bin_,
        )
        bin_columns = (
            bin_obj.bin,
            bin_obj.payment_system,
            bin_obj.bank, bin_obj.card_type,
            bin_obj.level,
            bin_obj.country
        )
        row = (';'.join(bin_columns),)
        bins.append(row)

    path = os.path.join(settings.BASE_DIR, 'tests/bincodes.csv')
    async with aiofiles.open(path, 'a') as file:
        writer = aiocsv.AsyncWriter(file)
        await writer.writerows(bins)

    yield path, bins[0]

    os.remove(path)
