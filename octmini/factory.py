from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Type, Iterable, Optional
import importlib
import pkgutil
import inspect

from .readers.base import OctReaderBase


class ReaderNotFoundError(ValueError):
    """Raised when no reader can be found for a given path."""


class AmbiguousReadersError(ValueError):
    """Raised when multiple readers claim they can read the same path."""


@dataclass
class ReaderFactory:
    """
    A factory that returns a reader based on file extension and/or sniffing.

    Design:
      - The factory maintains a registry of reader classes.
      - `default()` auto-discovers reader classes in the `octmini.readers`
        package so adding a new reader module does not require changing
        factory code.
      - `get_reader_for_path` asks each registered reader class whether it
        can read the path via `can_read_path` and returns a reader instance.
      - Clear errors are raised on unsupported or ambiguous matches.
    """
    registry: Dict[str, Type[OctReaderBase]] = field(default_factory=dict)

    @staticmethod
    def default() -> "ReaderFactory":
        # Auto-discover readers under the `octmini.readers` package and
        # register them by module-qualified name. This allows adding new
        # readers without touching factory logic.
        factory = ReaderFactory(registry={})
        # Import the package to ensure its modules are discoverable
        package = importlib.import_module("octmini.readers")
        package_path = getattr(package, "__path__", None)
        if package_path is None:
            return factory
        for finder, name, ispkg in pkgutil.iter_modules(package_path):
            module_name = f"{package.__name__}.{name}"
            try:
                module = importlib.import_module(module_name)
            except Exception:
                # Ignore modules that fail to import; they are not part of
                # the core reader set for this factory.
                continue
            for _, obj in inspect.getmembers(module, inspect.isclass):
                if obj is OctReaderBase:
                    continue
                if issubclass(obj, OctReaderBase):
                    key = f"{obj.__module__}.{obj.__name__}"
                    factory.register(key, obj)
        # Also check attributes exported directly on the package (e.g., when
        # reader classes are imported into `octmini.readers.__init__`).
        for _, obj in inspect.getmembers(package, inspect.isclass):
            if obj is OctReaderBase:
                continue
            if issubclass(obj, OctReaderBase):
                key = f"{obj.__module__}.{obj.__name__}"
                factory.register(key, obj)
        return factory

    def register(self, key: str, reader_cls: Type[OctReaderBase]) -> None:
        if not inspect.isclass(reader_cls) or not issubclass(reader_cls, OctReaderBase):
            raise TypeError("reader_cls must be a subclass of OctReaderBase")
        self.registry[key] = reader_cls

    def _iter_readers(self) -> Iterable[Type[OctReaderBase]]:
        return list(self.registry.values())

    def get_reader_for_path(self, path: Path) -> OctReaderBase:
        """Return an instantiated reader that can handle `path`.

        Raises:
          - ReaderNotFoundError if no reader supports the path
          - AmbiguousReadersError if multiple readers claim the path
        """
        candidates: list[Type[OctReaderBase]] = []
        for reader_cls in self._iter_readers():
            try:
                if reader_cls.can_read_path(path):
                    candidates.append(reader_cls)
            except Exception:
                # If a reader raises during sniffing, skip it but keep going;
                # we don't want a single broken reader to take the whole system
                # down during discovery.
                continue
        if not candidates:
            suffix = path.suffix or ""
            available = ", ".join(sorted(self.registry.keys())) or "<none>"
            raise ReaderNotFoundError(
                f"No reader found for path '{path}' (suffix='{suffix}'). Registered readers: {available}"
            )
        if len(candidates) > 1:
            names = ", ".join(f"{c.__module__}.{c.__name__}" for c in candidates)
            raise AmbiguousReadersError(
                f"Multiple readers claim path '{path}': {names}"
            )
        reader_cls = candidates[0]
        return reader_cls()
