from pathlib import Path

from octmini.api import open_oct


def test_open_oct_delegates_to_factory_for_known_formats():
    r = open_oct(Path("/tmp/something.fda"))
    assert r["format"] == "fda"
    assert r["path"].endswith("something.fda")

    r2 = open_oct(Path("/another/path/data.FDS"))
    assert r2["format"] == "fds"


def test_open_oct_raises_for_unknown_format():
    from octmini.factory import ReaderFactory, UnsupportedFormatError

    f = ReaderFactory.default()
    try:
        f.get_reader_for_path(Path("nope.unknownfile"))
    except UnsupportedFormatError:
        pass
    else:
        raise AssertionError("expected UnsupportedFormatError for unknown suffix")
