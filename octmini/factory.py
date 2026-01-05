from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Type, Iterable, Optional
import importlib
import pkgutil

from .readers.base import OctReaderBase


class UnsupportedFormatError(ValueError):
    """Raised when no registered reader can handle a given path.

    The message is intentionally diagnostic (path, suffix, known formats).
    """


@dataclass
class ReaderFactory:
    """Extensible factory for OctReader implementations.

    Design goals:
    - built-in readers under the `octmini.readers` package are auto-discovered
      (no change to factory required to add new readers in that package).
    - callers may register additional readers at runtime via `register` or the
      `register_reader` decorator.
    - selection tries (in order): exact-suffix lookup -> registered sniffing
      (calling `can_read_path`) -> final diagnostic error.
    """
    registry: Dict[str, Type[OctReaderBase]] = field(default_factory=dict)
    _discovered: bool = field(default=False, init=False, repr=False)

    # -- construction / discovery ------------------------------------------------
    @staticmethod
    def default() -> "ReaderFactory":
        """Return a factory pre-populated with built-in readers.

        Scans the `octmini.readers` package for modules that define
        OctReaderBase subclasses and registers them. Registration keys include
        the reader module name (useful for extension-by-extension lookups)
        and the reader class name (lowercased) for discoverability.
        """
        f = ReaderFactory()
        f._discover_builtin_readers()
        return f

    def _discover_builtin_readers(self) -> None:
        """Import all modules in octmini.readers and register any reader classes.

        This method is idempotent.
        """
        if self._discovered:
            return
        try:
            import octmini.readers as readers_pkg
        except Exception:  # pragma: no cover - extremely unlikely
            self._discovered = True
            return

        for finder, mod_name, ispkg in pkgutil.iter_modules(readers_pkg.__path__):
            full_name = f"{readers_pkg.__name__}.{mod_name}"
            try:
                mod = importlib.import_module(full_name)
            except Exception:
                # don't fail discovery because of one bad module
                continue

            # Register any OctReaderBase subclasses found in the module
            for obj_name in dir(mod):
                obj = getattr(mod, obj_name)
                if (
                    isinstance(obj, type)
                    and issubclass(obj, OctReaderBase)
                    and obj is not OctReaderBase
                ):
                    # register under module name (often the extension) and
                    # under the class name for convenience
                    self.register(mod_name.lower(), obj)
                    self.register(obj.__name__.lower(), obj)

        self._discovered = True

    # -- registration ------------------------------------------------------------
    def register(self, key: str, reader_cls: Type[OctReaderBase]) -> None:
        """Register a reader class under `key`.

        `key` is a simple string used for direct lookups (commonly the
        file-extension without leading dot, or a short name). Multiple keys
        may map to the same class.
        """
        if not isinstance(key, str) or not key:
            raise TypeError("registration key must be a non-empty string")
        if not (isinstance(reader_cls, type) and issubclass(reader_cls, OctReaderBase)):
            raise TypeError("reader_cls must be a subclass of OctReaderBase")
        self.registry[key.lower()] = reader_cls

    def register_reader(self, key: str):
        """Decorator to register a reader class at import-time.

        Usage:
            @factory.register_reader('xyz')
            class XyzReader(OctReaderBase):
                ...
        """

        def _decorator(cls: Type[OctReaderBase]) -> Type[OctReaderBase]:
            self.register(key, cls)
            return cls

        return _decorator

    # -- selection ---------------------------------------------------------------
    def get_reader_for_path(self, path: Path) -> OctReaderBase:
        """Return a reader instance able to read `path` or raise UnsupportedFormatError.

        Selection strategy (in descending priority):
        1. Exact extension lookup using the registry (fast-path).
        2. Ask all registered reader classes whether they can read the path.
        3. If discovery hasn't been done, attempt discovery and repeat step 2.
        4. Fail with an informative UnsupportedFormatError listing known formats.
        """
        if not isinstance(path, Path):
            path = Path(path)

        # ensure built-ins are available for selection
        self._discover_builtin_readers()

        suffix = path.suffix.lower()
        if suffix.startswith("."):
            key = suffix[1:]
            reader_cls = self.registry.get(key)
            if reader_cls is not None:
                inst = reader_cls()
                if inst.can_read_path(path):
                    return inst
                # fall through to sniffing if the fast-path lied

        # sniffing: iterate registered reader classes
        for name, reader_cls in list(self.registry.items()):
            try:
                if reader_cls.can_read_path(path):
                    return reader_cls()
            except Exception:
                # reader's sniffing must not break factory selection; skip
                continue

        # nothing matched — provide a diagnostic error
        available = sorted({k for k in self.registry.keys()})
        hint = (
            f"known formats: {', '.join(available)}" if available else "no readers registered"
        )
        raise UnsupportedFormatError(
            f"No reader available for path '{path}' (suffix='{suffix}'). {hint}"
        )

    # -- helpers ---------------------------------------------------------------
    def list_registered_formats(self) -> Iterable[str]:
        """Return the list of registered keys (useful for diagnostics)."""
        self._discover_builtin_readers()
        return sorted(self.registry.keys())

