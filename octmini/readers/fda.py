from __future__ import annotations

from pathlib import Path

from .base import OctReaderBase


class FdaReader(OctReaderBase):
    """
    Dummy FDA reader.
    We treat files ending with .fda as FDA format.
    """

    @classmethod
    def can_read_path(cls, path: Path) -> bool:
        return path.suffix.lower() == ".fda"

    def read(self, path: Path) -> dict:
        return {"format": "fda", "path": str(path)}
