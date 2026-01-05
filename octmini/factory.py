from __future__ import annotations

from pathlib import Path
from typing import Type

from .readers.base import OctReaderBase


class UnsupportedFileTypeError(Exception):
    """Raised when a file type is not supported by any registered reader."""

    def __init__(self, path: Path, tried_readers: list[str]):
        self.path = path
        self.tried_readers = tried_readers
        readers_list = ", ".join(tried_readers) if tried_readers else "none"
        super().__init__(
            f"No reader found for '{path.name}' (suffix: '{path.suffix}', tried readers: {readers_list})"
        )


class ReaderFactory:
    """
    An extensible factory for selecting OCT readers based on file capabilities.

    The factory maintains a registry of reader classes and uses a capability-based
    selection model: each reader declares its ability to handle a file via
    can_read_path(), and the factory iterates through registered readers to find
    a compatible one.

    This design allows:
      - Registration of new readers without modifying core selection logic
      - Readers to use any strategy (extension, magic bytes, metadata) for matching
      - Graceful failure with diagnostic information when no reader is available
    """

    def __init__(self, readers: list[Type[OctReaderBase]] | None = None):
        """
        Initialize the factory with a list of reader classes.

        Args:
            readers: List of reader classes to register. If None, no readers are registered.
        """
        self._readers: list[Type[OctReaderBase]] = readers or []

    @staticmethod
    def default() -> "ReaderFactory":
        """
        Create a factory with all built-in readers registered.

        Built-in readers:
          - FdaReader: handles .fda files
          - FdsReader: handles .fds files

        Returns:
            A ReaderFactory instance with built-in readers ready to use.
        """
        # Import here to avoid circular imports
        from .readers.fda import FdaReader
        from .readers.fds import FdsReader

        return ReaderFactory(readers=[FdaReader, FdsReader])

    def register(self, reader_cls: Type[OctReaderBase]) -> None:
        """
        Register a new reader class with the factory.

        The reader class must implement the OctReaderBase interface, specifically
        the can_read_path() class method.

        Args:
            reader_cls: A class extending OctReaderBase.

        Raises:
            TypeError: If reader_cls does not extend OctReaderBase.
        """
        if not issubclass(reader_cls, OctReaderBase):
            raise TypeError(
                f"Reader class {reader_cls.__name__} must extend OctReaderBase"
            )
        if reader_cls not in self._readers:
            self._readers.append(reader_cls)

    def get_reader_for_path(self, path: Path) -> OctReaderBase:
        """
        Select and instantiate a reader capable of handling the given file.

        Selection strategy:
          1. Iterate through registered readers in order
          2. Call each reader's can_read_path() to determine capability
          3. Return an instance of the first matching reader
          4. If no reader matches, raise UnsupportedFileTypeError with diagnostics

        Args:
            path: Path to the file to be read.

        Returns:
            An instance of a reader class capable of handling the file.

        Raises:
            UnsupportedFileTypeError: If no registered reader can handle the file.
        """
        reader_names = [reader_cls.__name__ for reader_cls in self._readers]

        for reader_cls in self._readers:
            if reader_cls.can_read_path(path):
                return reader_cls()

        raise UnsupportedFileTypeError(path, reader_names)
