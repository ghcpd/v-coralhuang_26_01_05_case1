from pathlib import Path
import pytest

from octmini.factory import ReaderFactory, UnsupportedFormatError
from octmini.readers.fda import FdaReader
from octmini.readers.fds import FdsReader


def test_default_registers_builtins_and_selects_by_suffix():
    f = ReaderFactory.default()
    # builtin readers discovered from the package
    assert "fda" in f.registry
    assert "fds" in f.registry

    r = f.get_reader_for_path(Path("some/file.FDA"))
    assert isinstance(r, FdaReader)
    assert r.read(Path("some/file.fda"))["format"] == "fda"

    r2 = f.get_reader_for_path(Path("other/file.fds"))
    assert isinstance(r2, FdsReader)


def test_unknown_extension_raises_with_diagnostic():
    f = ReaderFactory.default()
    with pytest.raises(UnsupportedFormatError) as exc:
        f.get_reader_for_path(Path("nope.unknownext"))
    msg = str(exc.value)
    assert "no reader" in msg.lower() or "no reader available" in msg.lower()
    assert "unknownext" in msg
    assert "fda" in msg and "fds" in msg


def test_dynamic_registration_and_decorator():
    class XyzReader(FdaReader):
        @classmethod
        def can_read_path(cls, path: Path) -> bool:
            return path.suffix.lower() == ".xyz"

        def read(self, path: Path) -> dict:
            return {"format": "xyz", "path": str(path)}

    f = ReaderFactory.default()
    # register via key and via decorator
    f.register("xyz", XyzReader)

    r = f.get_reader_for_path(Path("a/file.xyz"))
    assert r.read(Path("a/file.xyz"))["format"] == "xyz"

    # decorator-style registration (runtime)
    @f.register_reader("zzz")
    class ZzzReader(FdsReader):
        @classmethod
        def can_read_path(cls, path: Path) -> bool:
            return path.suffix.lower() == ".zzz"

        def read(self, path: Path) -> dict:
            return {"format": "zzz", "path": str(path)}

    r2 = f.get_reader_for_path(Path("a/file.zzz"))
    assert r2.read(Path("a/file.zzz"))["format"] == "zzz"
