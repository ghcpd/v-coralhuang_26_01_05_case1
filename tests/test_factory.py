import unittest
from pathlib import Path

from octmini.factory import ReaderFactory, ReaderNotFoundError, AmbiguousReaderError
from octmini.readers.fda import FdaReader
from octmini.readers.fds import FdsReader
from octmini.readers.base import OctReaderBase


class TestReaderFactory(unittest.TestCase):
    def test_default_registers_builtins(self):
        f = ReaderFactory.default()
        self.assertIn("fda", f.registry)
        self.assertIn("fds", f.registry)
        self.assertIs(f.registry["fda"], FdaReader)
        self.assertIs(f.registry["fds"], FdsReader)

    def test_get_reader_by_extension_uses_exact_match(self):
        f = ReaderFactory.default()
        r = f.get_reader_for_path(Path("/some/path/image.fda"))
        self.assertIsInstance(r, FdaReader)
        out = r.read(Path("/some/path/image.fda"))
        self.assertEqual(out["format"], "fda")

        r2 = f.get_reader_for_path(Path("/some/path/scan.FDS"))
        self.assertIsInstance(r2, FdsReader)
        self.assertEqual(r2.read(Path("/a/b.c"))["format"], "fds")

    def test_register_extensible_reader_and_sniff(self):
        class TmpReader(OctReaderBase):
            @classmethod
            def can_read_path(cls, path: Path) -> bool:
                return path.suffix.lower() == ".tmp"

            def read(self, path: Path) -> dict:
                return {"format": "tmp", "path": str(path)}

        f = ReaderFactory.default()
        # register under a key; factory should discover it by extension
        f.register("tmp", TmpReader)

        r = f.get_reader_for_path(Path("/x/y/z.tmp"))
        self.assertIsInstance(r, TmpReader)
        self.assertEqual(r.read(Path("/x/y/z.tmp"))["format"], "tmp")

    def test_unsupported_file_raises_descriptive_error(self):
        f = ReaderFactory.default()
        with self.assertRaises(ReaderNotFoundError) as ctx:
            f.get_reader_for_path(Path("/no/such/file.unknown"))
        msg = str(ctx.exception)
        self.assertIn("file.unknown", msg)
        self.assertIn("available readers", msg)

    def test_ambiguous_match_raises(self):
        class A(OctReaderBase):
            @classmethod
            def can_read_path(cls, path: Path) -> bool:
                return True

            def read(self, path: Path) -> dict:
                return {"format": "A"}

        class B(OctReaderBase):
            @classmethod
            def can_read_path(cls, path: Path) -> bool:
                return True

            def read(self, path: Path) -> dict:
                return {"format": "B"}

        f = ReaderFactory()
        f.register("a", A)
        f.register("b", B)

        with self.assertRaises(AmbiguousReaderError):
            f.get_reader_for_path(Path("/ambiguous/file.any"))


if __name__ == "__main__":
    unittest.main()
