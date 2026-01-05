# octmini — ReaderFactory and extensible OCT readers

🔧 Overview

This project provides a very small framework for "OCT-like" readers. The
ReaderFactory is responsible for selecting the correct reader for a file path
and is intentionally designed to be extensible without modifying core logic.

Key goals delivered

- Pluggable reader registration via `ReaderFactory.register(key, reader_cls)`
- Deterministic selection: exact-extension lookup then `can_read_path()` sniffing
- Explicit, diagnostic errors for unsupported or ambiguous files
- Unit tests covering built-ins, extension registration, error cases


Design summary

- Registration
  - Readers are registered under a string `key` (conventionally the file
    extension without the dot, e.g. `fda`, `fds`). Register with
    `ReaderFactory.register(key, reader_cls)`.

- Selection algorithm
  1. Exact extension lookup: if the file extension matches a registered key,
     that reader is returned immediately (fast, deterministic).
  2. Sniffing fallback: call `can_read_path(path)` on all registered readers
     in registration order; if exactly one matches, use it.
  3. If multiple readers match, an `AmbiguousReaderError` is raised.
  4. If none match, a `ReaderNotFoundError` is raised with a diagnostic
     message listing available registered keys.

- Extensibility
  - To add a new reader, implement a subclass of `OctReaderBase` and call
    `ReaderFactory.register("your-key", YourReaderClass)`. No change in
    `ReaderFactory` is required.


Files added / modified

- `octmini/factory.py` — ReaderFactory implementation, custom errors
- `tests/test_factory.py` — comprehensive unit tests (unittest)
- `README.md` — design + extension instructions
- `run_tests` and `run_tests.cmd` — convenience scripts to run tests


Running tests

- Windows (PowerShell):
  ./run_tests.cmd

- Unix / WSL / macOS:
  ./run_tests

Both run `python -m unittest discover -v` and return non-zero on failure.


Example: adding a new reader

```py
from octmini.readers.base import OctReaderBase
from pathlib import Path

class MyReader(OctReaderBase):
    @classmethod
    def can_read_path(cls, path: Path) -> bool:
        return path.suffix.lower() == ".myext"

    def read(self, path: Path) -> dict:
        return {"format": "myext", "path": str(path)}

factory = ReaderFactory.default()
factory.register("myext", MyReader)
```

This will allow `open_oct("file.myext")` to return the parsed dict from
`MyReader`.
