from abc import abstractmethod, ABC
from dataclasses import dataclass


@dataclass
class AbstractBinService(ABC):

    @classmethod
    @abstractmethod
    async def get_bin_from_service(cls, bin_code: str) -> dict:
        raise NotImplementedError()

    @classmethod
    @abstractmethod
    async def _is_active(cls) -> bool:
        raise NotImplementedError()

    @staticmethod
    @abstractmethod
    async def _form_data(bincode: dict) -> dict:
        raise NotImplementedError()
