# octmini Reader Factory

🔧 **Design summary**

- `ReaderFactory` maintains a registry of reader classes and selects the right
  reader for a given path using `reader_cls.can_read_path(path)`.
- `ReaderFactory.default()` performs *auto-discovery* of reader classes in the
  `octmini.readers` package. Adding a new reader module under
  `octmini/readers` automatically makes that reader available to the default
  factory without modifying factory code.
- Selection is explicit and deterministic: the factory asks each registered
  reader whether it can read the path, and returns a single reader instance.
- Errors are explicit and diagnostic:
  - `ReaderNotFoundError` if no reader can read a path
  - `AmbiguousReadersError` if multiple readers claim the same path

✅ **Extensibility**

To add a new reader:

1. Create a new module under `octmini/readers` (for example `myfmt.py`).
2. Implement a class that subclasses `OctReaderBase` and implements
   `can_read_path` and `read`.
3. The default `ReaderFactory` will discover and register it automatically.

You may also register readers programmatically with `ReaderFactory.register`.

📚 **Tests & How to run**

- A meaningful test suite is provided under `tests/` (uses `pytest` if
  available, otherwise falls back to the standard library `unittest` discovery).
- Run the tests with the convenience script:

  - Unix/macOS: `./run_tests`
  - Windows (PowerShell): `python run_tests`

The test suite covers:
- Built-in readers (`.fda`, `.fds`) are discovered and used
- Registering a new reader programmatically and having it selected
- Diagnostic errors for unsupported and ambiguous readers

---

If you want me to add more readers or extend discovery behavior (e.g.,
priority settings), I can update the design and tests accordingly.