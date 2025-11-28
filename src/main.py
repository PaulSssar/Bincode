from contextlib import asynccontextmanager
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from fastapi import FastAPI
from fastapi.responses import ORJSONResponse

from api.bin_codes import bincodes_router
from core.config import settings
from tasks.update_bin_codes import update_bincodes


@asynccontextmanager
async def lifespan(app: FastAPI):
    scheduler = AsyncIOScheduler()
    scheduler.add_job(update_bincodes, 'cron', day_of_week='mon', hour=0, minute=0)
    scheduler.start()

    yield

    scheduler.shutdown()


app = FastAPI(
    title=settings.PROJECT_NAME,
    docs_url='/api/v1/openapi',
    openapi_url='/api/v1/openapi.json',
    default_response_class=ORJSONResponse,
    lifespan=lifespan,
)

app.include_router(bincodes_router, prefix='/api/v1/bincodes', tags=['bincodes'])
