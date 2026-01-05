from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Type, Iterable, List

from .readers.base import OctReaderBase


class ReaderNotFoundError(ValueError):
    """Raised when no registered reader can handle the provided path."""


class AmbiguousReaderError(RuntimeError):
    """Raised when more than one registered reader claims a path."""


@dataclass
class ReaderFactory:
    """
    Factory for OctReader implementations.

    Selection strategy (stable & extensible):
      1. Exact extension lookup: if a reader was registered under the file
         extension (without dot), return it immediately.
      2. Sniffing fallback: call `can_read_path` on each registered reader in
         registration order; accept the single match.
      3. Ambiguity raises `AmbiguousReaderError`; no match raises
         `ReaderNotFoundError` with diagnostics.

    Register new readers using `register(key, reader_cls)`; core selection
    logic does not need to change as new readers are added.
    """
    registry: Dict[str, Type[OctReaderBase]] = field(default_factory=dict)

    @staticmethod
    def default() -> "ReaderFactory":
        """Return a factory pre-populated with built-in readers.

        Built-ins: `fda` -> FdaReader, `fds` -> FdsReader.
        """
        # import here to keep module-level imports lightweight and avoid
        # circular imports during package initialization.
        from .readers.fda import FdaReader
        from .readers.fds import FdsReader

        f = ReaderFactory()
        f.register("fda", FdaReader)
        f.register("fds", FdsReader)
        return f

    def register(self, key: str, reader_cls: Type[OctReaderBase]) -> None:
        """Register a reader class under `key`.

        - `key` is a stable identifier (typically the file extension without
          leading dot, e.g. "fda" or "fds").
        - `reader_cls` must be a subclass of `OctReaderBase`.
        """
        if not isinstance(key, str) or not key:
            raise TypeError("registration key must be a non-empty string")
        if not issubclass(reader_cls, OctReaderBase):
            raise TypeError("reader_cls must be a subclass of OctReaderBase")
        self.registry[key.lower()] = reader_cls

    def _readers(self) -> Iterable[Type[OctReaderBase]]:
        """Return registered reader classes in registration order."""
        return list(self.registry.values())

    def get_reader_for_path(self, path: Path) -> OctReaderBase:
        """Return an instantiated reader able to read `path`.

        Decision flow:
          - If an exact extension key is registered, use that reader.
          - Otherwise call `can_read_path` on all registered readers.
          - If exactly one reader matches, return it.
          - If multiple match, raise AmbiguousReaderError.
          - If none match, raise ReaderNotFoundError with helpful diagnostics.
        """
        # normalize
        p = Path(path)
        ext = p.suffix.lower().lstrip(".")

        # 1) exact extension -> fast path
        if ext and ext in self.registry:
            reader_cls = self.registry[ext]
            return reader_cls()

        # 2) sniffing fallback
        matches: List[Type[OctReaderBase]] = []
        for reader_cls in self._readers():
            try:
                if reader_cls.can_read_path(p):
                    matches.append(reader_cls)
            except Exception:
                # A reader's can_read_path should not crash the factory; skip
                # the reader but include debugging information in error case
                continue

        if len(matches) == 1:
            return matches[0]()
        if len(matches) > 1:
            names = ", ".join(c.__name__ for c in matches)
            raise AmbiguousReaderError(
                f"multiple readers match {p!s}: {names}"
            )

        # nothing matched -> diagnostic error
        available = ", ".join(sorted(self.registry.keys())) or "<none>"
        raise ReaderNotFoundError(
            f"no reader registered for {p!s}; available readers: {available}"
        )

