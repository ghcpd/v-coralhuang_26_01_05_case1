from pathlib import Path
import pytest

from octmini.factory import ReaderFactory, ReaderNotFoundError, AmbiguousReadersError
from octmini.readers.fda import FdaReader
from octmini.readers.fds import FdsReader


def test_default_factory_registers_builtins():
    factory = ReaderFactory.default()
    # At least the built-in readers should be registered and able to read
    r1 = factory.get_reader_for_path(Path("/tmp/sample.fda"))
    assert isinstance(r1, FdaReader)
    assert r1.read(Path("/tmp/sample.fda"))["format"] == "fda"

    r2 = factory.get_reader_for_path(Path("/tmp/other.fds"))
    assert isinstance(r2, FdsReader)
    assert r2.read(Path("/tmp/other.fds"))["format"] == "fds"


def test_register_new_reader_and_selection():
    class XReader(FdaReader):
        # pretend to read .x files
        @classmethod
        def can_read_path(cls, path: Path) -> bool:
            return path.suffix.lower() == ".x"

        def read(self, path: Path) -> dict:
            return {"format": "x", "path": str(path)}

    factory = ReaderFactory()
    factory.register("test.XReader", XReader)

    r = factory.get_reader_for_path(Path("a.x"))
    assert r.read(Path("a.x"))["format"] == "x"


def test_no_reader_raises_error():
    factory = ReaderFactory.default()
    with pytest.raises(ReaderNotFoundError) as exc:
        factory.get_reader_for_path(Path("unknown.bin"))
    assert "No reader found" in str(exc.value)


def test_ambiguous_readers_raise():
    class AReader(FdaReader):
        @classmethod
        def can_read_path(cls, path: Path) -> bool:
            return True

        def read(self, path: Path) -> dict:
            return {"format": "a"}

    class BReader(FdsReader):
        @classmethod
        def can_read_path(cls, path: Path) -> bool:
            return True

        def read(self, path: Path) -> dict:
            return {"format": "b"}

    factory = ReaderFactory()
    factory.register("a", AReader)
    factory.register("b", BReader)

    with pytest.raises(AmbiguousReadersError):
        factory.get_reader_for_path(Path("whatever"))
