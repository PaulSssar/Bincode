import asyncio
import logging

from itertools import islice
from typing import Optional

from fastapi import HTTPException, status
from fastapi_filters import FilterValues
from fastapi_filters.ext.sqlalchemy import apply_filters
from sqlalchemy import select, update, func
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from core.config import settings
from models import BinCode


class BincodeDAO:

    @classmethod
    async def get_bincode(cls, bin_code: str, session: AsyncSession) -> Optional[BinCode]:
        bincode_obj = await session.scalar(select(BinCode).filter_by(bin=bin_code))

        return bincode_obj

    @classmethod
    async def create_bincode(cls, data: dict, session: AsyncSession) -> BinCode:
        try:
            logging.info('CREATE BINCODE OBJECT: try create bincode object.')

            bincode = BinCode(**data)
            session.add(bincode)
            await session.commit()

            logging.info('CREATE BINCODE OBJECT: Successfully!')

            return bincode

        except Exception as e:
            logging.info(f'CREATE BINCODE OBJECT: Failed! {e}')
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=e
            )

    @classmethod
    async def update_bincode(cls, data, session: AsyncSession) -> BinCode:
        query = update(BinCode).where(
            BinCode.bin == data.get('bin')
        ).values(**data).returning(BinCode)

        bincode = await session.execute(query)
        await session.commit()

        bin_obj = bincode.scalar()

        logging.info(f'Manual request for information on card bin {bin_obj.bin} ({bin_obj})')

        return bin_obj

    @classmethod
    async def upsert_bincodes(cls, data: list, session: AsyncSession) -> str:
        iter_data = iter(data)

        while chunk := list(islice(iter_data, settings.INSERT_BINCODES_CHUNK_SIZE)):
            stmt = insert(BinCode).values(chunk)

            await session.execute(
                stmt.on_conflict_do_update(
                    index_elements=[BinCode.__table__.c.bin],
                    set_={
                        'payment_system': stmt.excluded.payment_system,
                        'bank': stmt.excluded.bank,
                        'card_type': stmt.excluded.card_type,
                        'level': stmt.excluded.level,
                        'country': stmt.excluded.country,
                        'valid': stmt.excluded.valid,
                        'is_synced': stmt.excluded.is_synced
                    }
                )
            )
            await session.commit()
            await asyncio.sleep(1)

        return 'Successfully updated'

    @classmethod
    async def paginate_bincodes_list(
            cls,
            session: AsyncSession,
            filters: FilterValues,
            limit: int = 50,
            offset: int = 0,
            *args,
            **kwargs
    ) -> dict:
        all_bincodes_query = apply_filters(select(BinCode.__table__.c).order_by(BinCode.id), filters)

        paginated_bincodes = await session.execute(all_bincodes_query.limit(limit).offset(offset))
        size = await session.scalar(select(func.count()).select_from(all_bincodes_query.subquery()))

        return {
            'page': offset // limit + 1,
            'size': size,
            'result': paginated_bincodes.all(),
        }
