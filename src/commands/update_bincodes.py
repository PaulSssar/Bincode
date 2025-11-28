import typer
import asyncio

from db.connection import async_session
from services.bin_base_parser import BinBaseParser

app = typer.Typer()


@app.command()
def update_bincodes(
        filename: str
):
    asyncio.run(_update_bincodes(filename))


async def _update_bincodes(
        filename: str,
):
    async with async_session() as session:
        try:
            message = await BinBaseParser(session, filename).create_bin_objects_from_file()
            typer.echo(message)
        except Exception as e:
            await session.rollback()
            typer.echo(f'DATABASE ERROR: {e}')
            raise
        finally:
            await session.close()


if __name__ == "__main__":
    app()
