from pathlib import Path
import pytest

from octmini.api import open_oct
from octmini.factory import ReaderNotFoundError


def test_open_oct_with_known_formats():
    res = open_oct(Path("sample.fda"))
    assert res["format"] == "fda"

    res = open_oct(Path("sample.fds"))
    assert res["format"] == "fds"


def test_open_oct_unknown_raises():
    with pytest.raises(ReaderNotFoundError):
        open_oct(Path("file.unknown_ext"))
