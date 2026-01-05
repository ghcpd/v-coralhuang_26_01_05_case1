import unittest
from pathlib import Path
from unittest.mock import patch

from octmini.api import open_oct
from octmini.factory import ReaderFactory
from octmini.readers.base import OctReaderBase


class TestReaderFactory(unittest.TestCase):
    def test_default_factory_registers_builtin_readers(self):
        factory = ReaderFactory.default()
        self.assertIn("fda", factory.registry)
        self.assertIn("fds", factory.registry)
        self.assertEqual(factory.registry["fda"].__name__, "FdaReader")
        self.assertEqual(factory.registry["fds"].__name__, "FdsReader")

    def test_register_adds_reader(self):
        factory = ReaderFactory()
        factory.register("test", TestReader)
        self.assertIn("test", factory.registry)
        self.assertEqual(factory.registry["test"], TestReader)

    def test_get_reader_for_fda_path(self):
        factory = ReaderFactory.default()
        path = Path("test.fda")
        reader = factory.get_reader_for_path(path)
        self.assertIsInstance(reader, factory.registry["fda"])

    def test_get_reader_for_fds_path(self):
        factory = ReaderFactory.default()
        path = Path("test.fds")
        reader = factory.get_reader_for_path(path)
        self.assertIsInstance(reader, factory.registry["fds"])

    def test_get_reader_for_unsupported_path_raises_error(self):
        factory = ReaderFactory.default()
        path = Path("test.xyz")
        with self.assertRaises(ValueError) as cm:
            factory.get_reader_for_path(path)
        self.assertIn("No reader found for file 'test.xyz'", str(cm.exception))
        self.assertIn("Supported extensions: ['fda', 'fds']", str(cm.exception))

    def test_get_reader_uses_can_read_path(self):
        factory = ReaderFactory()
        factory.register("test", TestReader)
        path = Path("test.custom")
        reader = factory.get_reader_for_path(path)
        self.assertIsInstance(reader, TestReader)


class TestOpenOct(unittest.TestCase):
    def test_open_oct_fda(self):
        path = Path("dummy.fda")
        result = open_oct(path)
        self.assertEqual(result, {"format": "fda", "path": str(path)})

    def test_open_oct_fds(self):
        path = Path("dummy.fds")
        result = open_oct(path)
        self.assertEqual(result, {"format": "fds", "path": str(path)})

    def test_open_oct_unsupported_raises_error(self):
        path = Path("dummy.xyz")
        with self.assertRaises(ValueError):
            open_oct(path)


class TestReader(OctReaderBase):
    @classmethod
    def can_read_path(cls, path: Path) -> bool:
        return path.suffix.lower() == ".custom"

    def read(self, path: Path) -> dict:
        return {"format": "test", "path": str(path)}


if __name__ == "__main__":
    unittest.main()