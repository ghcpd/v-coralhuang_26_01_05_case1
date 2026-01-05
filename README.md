# octmini — reader factory

Summary
-------
octmini provides a tiny, extensible reader-dispatch mechanism for OCT-like
files. The core feature added in this change is an extensible `ReaderFactory`
that discovers built-in readers and allows runtime registration of new readers
without modifying core selection logic.

Design highlights
-----------------
- Auto-discovery: any `OctReaderBase` subclass placed in `octmini.readers`
  (each reader typically lives in its own module, e.g. `fda.py`) is discovered
  and registered automatically by `ReaderFactory.default()`.
- Open/closed: to add support for a new format you can either:
  - drop a new reader module into `octmini/readers` (it will be discovered), or
  - register a reader at runtime with `ReaderFactory.register` or
    `ReaderFactory.register_reader` (decorator).
- Selection strategy: fast-path lookup by extension (e.g. `.fda`) followed by
  calling `can_read_path()` on registered readers. If nothing matches, a
  diagnostic `UnsupportedFormatError` is raised.

Extending with a new reader (example)
-------------------------------------
1. Create `octmini/readers/xyz.py`::

    from octmini.readers.base import OctReaderBase
    from pathlib import Path

    class XyzReader(OctReaderBase):
        @classmethod
        def can_read_path(cls, path: Path) -> bool:
            return path.suffix.lower() == ".xyz"

        def read(self, path: Path) -> dict:
            return {"format": "xyz", "path": str(path)}

2. No changes to `ReaderFactory` or `octmini.api` are required — the new
   reader will be discovered automatically.

Runtime registration example
----------------------------

    from octmini.factory import ReaderFactory

    class MemReader(OctReaderBase):
        ...

    f = ReaderFactory.default()
    f.register('mem', MemReader)

Testing and developer workflow
------------------------------
- Run the full test-suite with the provided `run_tests` helper (creates/reuses
  a venv and runs pytest):

    ./run_tests

- The test-suite exercises discovery, selection, error diagnostics, and
  runtime registration.

Error handling
--------------
If no reader claims a path, `ReaderFactory.get_reader_for_path` raises
`UnsupportedFormatError` with a message containing the path, the suffix, and
known registered formats to make debugging straightforward.
