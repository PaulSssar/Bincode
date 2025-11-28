from http import HTTPStatus
from typing import Annotated
from fastapi import APIRouter, Depends, Query
from fastapi_filters import create_filters_from_model, FilterValues

from db.connection import get_session
from services.bincode_interface import BinCodeInterface

from core.config import settings
from services.bincode_interface import BinCodeWebServices
from services.check_sign import Signature
from api.schemas.bincodes import BinInDB, PaginatedBinCodes, Bincodes

bincodes_router = APIRouter()


@bincodes_router.get(
    '/all',
    response_model=PaginatedBinCodes,
    status_code=HTTPStatus.OK
)
async def get_list_bincodes(
        offset: Annotated[int, Query(gte=0, lt=10000000)] = 0,
        limit: Annotated[int, Query(gt=0, lt=10000)] = 50,
        #check_sign=Depends(Signature()),
        session=Depends(get_session),
        filters: FilterValues = Depends(create_filters_from_model(Bincodes)),
):
    bincodes = await BinCodeInterface(session).get_bincodes_list(filters, offset, limit)
    return bincodes


@bincodes_router.get(
    '/get_by_bin',
    response_model=BinInDB,
    status_code=HTTPStatus.OK
)
async def get_by_bin(
        bin_code: Annotated[
            str,
            Query(pattern='^[0-9]{6,8}$')
        ],
        #check_sign=Depends(Signature()),
        session=Depends(get_session),
        bin_code_service: Annotated[BinCodeWebServices, Query()] = settings.DEFAULT_BINCODES_SERVICE):
    data = await BinCodeInterface(session, bin_code_service).get_by_bin(bin_code)
    return data


@bincodes_router.get(
    '/update_bin',
    response_model=BinInDB,
    status_code=HTTPStatus.OK
)
async def update_bin(
        bin_code: Annotated[
            str,
            Query(pattern='^[0-9]{6,8}$')
        ],
        check_sign=Depends(Signature()),
        session=Depends(get_session),
        bin_code_service: Annotated[BinCodeWebServices, Query()] = settings.DEFAULT_BINCODES_SERVICE
):
    data = await BinCodeInterface(session, bin_code_service).update_bincode(bin_code)
    return data
