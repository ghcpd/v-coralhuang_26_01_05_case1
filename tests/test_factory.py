"""
Comprehensive tests for ReaderFactory.

Tests cover:
  - Core selection logic with built-in readers
  - Error handling for unsupported file types
  - Extensibility with custom readers
  - Factory initialization and default behavior
  - Edge cases and diagnostic information
"""

import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from octmini.factory import ReaderFactory, UnsupportedFileTypeError
from octmini.readers.base import OctReaderBase
from octmini.readers.fda import FdaReader
from octmini.readers.fds import FdsReader


class TestReaderFactoryDefault(unittest.TestCase):
    """Test default factory initialization with built-in readers."""

    def test_default_factory_creates_instance(self):
        """Test that default() returns a ReaderFactory instance."""
        factory = ReaderFactory.default()
        self.assertIsInstance(factory, ReaderFactory)

    def test_default_factory_has_built_in_readers(self):
        """Test that default factory includes both built-in reader types."""
        factory = ReaderFactory.default()
        # Access internal state to verify readers are registered
        reader_classes = factory._readers
        self.assertGreaterEqual(len(reader_classes), 2)
        self.assertIn(FdaReader, reader_classes)
        self.assertIn(FdsReader, reader_classes)


class TestReaderSelection(unittest.TestCase):
    """Test reader selection logic for various file types."""

    def setUp(self):
        """Set up a default factory for each test."""
        self.factory = ReaderFactory.default()

    def test_fda_file_selected(self):
        """Test that FDA files are correctly selected."""
        path = Path("test_file.fda")
        reader = self.factory.get_reader_for_path(path)
        self.assertIsInstance(reader, FdaReader)

    def test_fds_file_selected(self):
        """Test that FDS files are correctly selected."""
        path = Path("test_file.fds")
        reader = self.factory.get_reader_for_path(path)
        self.assertIsInstance(reader, FdsReader)

    def test_case_insensitive_extension(self):
        """Test that file extension matching is case-insensitive."""
        for ext in [".FDA", ".Fda", ".FdA"]:
            path = Path(f"test_file{ext}")
            reader = self.factory.get_reader_for_path(path)
            self.assertIsInstance(reader, FdaReader, f"Failed for extension {ext}")

    def test_unsupported_file_type_raises_error(self):
        """Test that unsupported file types raise UnsupportedFileTypeError."""
        path = Path("test_file.unknown")
        with self.assertRaises(UnsupportedFileTypeError) as context:
            self.factory.get_reader_for_path(path)
        self.assertIn("test_file.unknown", str(context.exception))

    def test_unsupported_file_error_message_informative(self):
        """Test that error message includes attempted readers."""
        path = Path("data.xyz")
        try:
            self.factory.get_reader_for_path(path)
            self.fail("Expected UnsupportedFileTypeError")
        except UnsupportedFileTypeError as e:
            error_msg = str(e)
            self.assertIn("data.xyz", error_msg)
            self.assertIn("FdaReader", error_msg)
            self.assertIn("FdsReader", error_msg)

    def test_no_extension_raises_error(self):
        """Test that files without recognized extensions raise error."""
        path = Path("test_file")
        with self.assertRaises(UnsupportedFileTypeError):
            self.factory.get_reader_for_path(path)


class TestFactoryExtensibility(unittest.TestCase):
    """Test extensibility mechanisms for adding custom readers."""

    def setUp(self):
        """Set up a base factory without built-ins."""
        self.factory = ReaderFactory(readers=[])

    def test_register_custom_reader(self):
        """Test that a custom reader can be registered and used."""

        class CustomReader(OctReaderBase):
            @classmethod
            def can_read_path(cls, path: Path) -> bool:
                return path.suffix.lower() == ".custom"

            def read(self, path: Path) -> dict:
                return {"format": "custom", "path": str(path)}

        self.factory.register(CustomReader)
        path = Path("test.custom")
        reader = self.factory.get_reader_for_path(path)
        self.assertIsInstance(reader, CustomReader)

    def test_register_multiple_readers(self):
        """Test that multiple readers can coexist in the same factory."""

        class ReaderA(OctReaderBase):
            @classmethod
            def can_read_path(cls, path: Path) -> bool:
                return path.suffix.lower() == ".a"

            def read(self, path: Path) -> dict:
                return {"format": "a", "path": str(path)}

        class ReaderB(OctReaderBase):
            @classmethod
            def can_read_path(cls, path: Path) -> bool:
                return path.suffix.lower() == ".b"

            def read(self, path: Path) -> dict:
                return {"format": "b", "path": str(path)}

        self.factory.register(ReaderA)
        self.factory.register(ReaderB)

        reader_a = self.factory.get_reader_for_path(Path("file.a"))
        reader_b = self.factory.get_reader_for_path(Path("file.b"))

        self.assertIsInstance(reader_a, ReaderA)
        self.assertIsInstance(reader_b, ReaderB)

    def test_register_duplicate_reader_idempotent(self):
        """Test that registering the same reader twice is idempotent."""

        class CustomReader(OctReaderBase):
            @classmethod
            def can_read_path(cls, path: Path) -> bool:
                return path.suffix.lower() == ".custom"

            def read(self, path: Path) -> dict:
                return {"format": "custom", "path": str(path)}

        self.factory.register(CustomReader)
        self.factory.register(CustomReader)
        self.assertEqual(self.factory._readers.count(CustomReader), 1)

    def test_register_invalid_reader_raises_error(self):
        """Test that registering a non-OctReaderBase class raises TypeError."""

        class NotAReader:
            pass

        with self.assertRaises(TypeError):
            self.factory.register(NotAReader)

    def test_selection_priority_respects_registration_order(self):
        """Test that readers are tried in registration order."""

        class GreedyReader(OctReaderBase):
            """A reader that claims to handle any file."""

            @classmethod
            def can_read_path(cls, path: Path) -> bool:
                return True

            def read(self, path: Path) -> dict:
                return {"format": "greedy", "path": str(path)}

        class SpecialReader(OctReaderBase):
            @classmethod
            def can_read_path(cls, path: Path) -> bool:
                return path.suffix.lower() == ".special"

            def read(self, path: Path) -> dict:
                return {"format": "special", "path": str(path)}

        # Register greedy first, then special
        self.factory.register(GreedyReader)
        self.factory.register(SpecialReader)

        # GreedyReader should win because it's registered first
        reader = self.factory.get_reader_for_path(Path("file.special"))
        self.assertIsInstance(reader, GreedyReader)


class TestReaderIntegration(unittest.TestCase):
    """Integration tests with actual reader implementations."""

    def test_fda_reader_read_method_works(self):
        """Test that FdaReader.read() returns expected structure."""
        path = Path("test_file.fda")
        reader = FdaReader()
        result = reader.read(path)

        self.assertIsInstance(result, dict)
        self.assertEqual(result["format"], "fda")
        self.assertEqual(result["path"], str(path))

    def test_fds_reader_read_method_works(self):
        """Test that FdsReader.read() returns expected structure."""
        path = Path("test_file.fds")
        reader = FdsReader()
        result = reader.read(path)

        self.assertIsInstance(result, dict)
        self.assertEqual(result["format"], "fds")
        self.assertEqual(result["path"], str(path))


class TestEdgeCases(unittest.TestCase):
    """Test edge cases and boundary conditions."""

    def setUp(self):
        """Set up a default factory for each test."""
        self.factory = ReaderFactory.default()

    def test_path_with_multiple_dots(self):
        """Test file paths with multiple dots in the filename."""
        path = Path("file.data.backup.fda")
        reader = self.factory.get_reader_for_path(path)
        self.assertIsInstance(reader, FdaReader)

    def test_path_with_no_suffix(self):
        """Test that files without extension raise error."""
        path = Path("nosuffix")
        with self.assertRaises(UnsupportedFileTypeError):
            self.factory.get_reader_for_path(path)

    def test_empty_factory_unsupported_error(self):
        """Test that empty factory reports no attempted readers gracefully."""
        factory = ReaderFactory(readers=[])
        path = Path("file.fda")
        try:
            factory.get_reader_for_path(path)
            self.fail("Expected UnsupportedFileTypeError")
        except UnsupportedFileTypeError as e:
            error_msg = str(e)
            self.assertIn("No reader found", error_msg)
            self.assertIn("none", error_msg.lower() or error_msg.count("none") >= 0)


class TestOpenOctIntegration(unittest.TestCase):
    """Test integration with open_oct API function."""

    def test_open_oct_with_fda_file(self):
        """Test that open_oct successfully reads an FDA file."""
        from octmini.api import open_oct

        # We're using a mock path since the file doesn't need to exist
        result = open_oct(Path("test.fda"))

        self.assertIsInstance(result, dict)
        self.assertEqual(result["format"], "fda")

    def test_open_oct_with_fds_file(self):
        """Test that open_oct successfully reads an FDS file."""
        from octmini.api import open_oct

        result = open_oct(Path("test.fds"))

        self.assertIsInstance(result, dict)
        self.assertEqual(result["format"], "fds")

    def test_open_oct_with_unsupported_file_raises_error(self):
        """Test that open_oct raises error for unsupported files."""
        from octmini.api import open_oct

        with self.assertRaises(UnsupportedFileTypeError):
            open_oct(Path("test.unknown"))


if __name__ == "__main__":
    unittest.main()
