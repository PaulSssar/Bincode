import logging

from db.connection import async_session

from services.bin_base_parser import BinBaseParser


async def update_bincodes():
    async with async_session() as session:
        try:
            await BinBaseParser(session, 'bincodes.csv').create_bin_objects_from_file()
        except Exception as e:
            await session.rollback()
            logging.error(f'DATABASE ERROR: {e}')
            raise
        finally:
            await session.close()
