from __future__ import annotations

from pathlib import Path

from .base import OctReaderBase


class FdsReader(OctReaderBase):
    """
    Dummy FDS reader.
    We treat files ending with .fds as FDS format.
    """

    @classmethod
    def can_read_path(cls, path: Path) -> bool:
        return path.suffix.lower() == ".fds"

    def read(self, path: Path) -> dict:
        return {"format": "fds", "path": str(path)}
