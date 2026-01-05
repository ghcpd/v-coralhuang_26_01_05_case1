from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Type

from .readers.base import OctReaderBase


@dataclass
class ReaderFactory:
    """
    A factory that returns a reader based on file extension and/or sniffing.

    Baseline is intentionally incomplete. The agent must implement:
      - a registration mechanism
      - default() registering built-in readers
      - get_reader_for_path selection logic
      - proper error handling
      - extensibility for future readers without modifying core selection logic
    """
    registry: Dict[str, Type[OctReaderBase]] = field(default_factory=dict)

    @staticmethod
    def default() -> "ReaderFactory":
        # Intentionally incomplete: does not register built-in readers.
        return ReaderFactory(registry={})

    def register(self, key: str, reader_cls: Type[OctReaderBase]) -> None:
        # Minimal placeholder; agent may redesign but must keep extensibility.
        self.registry[key] = reader_cls

    def get_reader_for_path(self, path: Path) -> OctReaderBase:
        # Intentionally unimplemented: agent must implement.
        raise NotImplementedError("ReaderFactory.get_reader_for_path is not implemented")
