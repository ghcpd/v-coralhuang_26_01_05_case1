from __future__ import annotations

from pathlib import Path

from .factory import ReaderFactory


def open_oct(path: str | Path) -> dict:
    """
    Open an OCT-like file and return a parsed dict.

    Contract:
      - returns a dict with at least "format" and "path"
      - selection of reader must go through ReaderFactory
    """
    p = Path(path)
    factory = ReaderFactory.default()
    reader = factory.get_reader_for_path(p)
    return reader.read(p)
