from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path


class OctReaderBase(ABC):
    """
    Base class for OCT readers.
    """

    @classmethod
    @abstractmethod
    def can_read_path(cls, path: Path) -> bool:
        raise NotImplementedError

    @abstractmethod
    def read(self, path: Path) -> dict:
        raise NotImplementedError
