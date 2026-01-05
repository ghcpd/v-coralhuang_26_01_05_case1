from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Type

from .readers.base import OctReaderBase
from .readers.fda import FdaReader
from .readers.fds import FdsReader


@dataclass
class ReaderFactory:
    """
    A factory that returns a reader based on file extension and/or sniffing.

    The factory maintains a registry of reader classes. Selection is done by
    checking each registered reader's can_read_path method.
    """
    registry: Dict[str, Type[OctReaderBase]] = field(default_factory=dict)

    @staticmethod
    def default() -> "ReaderFactory":
        factory = ReaderFactory()
        factory.register("fda", FdaReader)
        factory.register("fds", FdsReader)
        return factory

    def register(self, key: str, reader_cls: Type[OctReaderBase]) -> None:
        self.registry[key] = reader_cls

    def get_reader_for_path(self, path: Path) -> OctReaderBase:
        for reader_cls in self.registry.values():
            if reader_cls.can_read_path(path):
                return reader_cls()
        raise ValueError(f"No reader found for file '{path}'. Supported extensions: {list(self.registry.keys())}")
