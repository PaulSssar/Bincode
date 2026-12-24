from typing import Optional

from pydantic import BaseModel, ConfigDict


class Bincodes(BaseModel):
    bin: str
    bank: str
    card_type: str
    level: str
    country: str
    payment_system: str
    valid: bool
    is_synced: bool


class BinInDB(Bincodes):
    model_config = ConfigDict(from_attributes=True)


class PaginatedBinCodes(BaseModel):
    page: int
    size: int
    result: Optional[list[BinInDB]]
