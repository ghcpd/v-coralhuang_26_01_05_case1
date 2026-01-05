# OctMini Reader Factory

OctMini is a Python library for reading OCT-like files using an extensible reader factory pattern.

## Design Overview

The core component is the `ReaderFactory` class, which manages a registry of reader classes. Each reader inherits from `OctReaderBase` and implements:

- `can_read_path(path: Path) -> bool`: Determines if the reader can handle the given file path
- `read(path: Path) -> dict`: Parses the file and returns a dictionary with at least "format" and "path" keys

The factory uses a plugin-like architecture where readers are registered by a string key. The `default()` method creates a factory pre-registered with built-in readers (FDA and FDS).

Selection logic iterates through registered readers, calling `can_read_path` on each until a match is found. This allows for flexible matching (e.g., by extension, content sniffing) without modifying core logic.

## Usage

```python
from octmini import open_oct

# Open supported files
data = open_oct("file.fda")  # {"format": "fda", "path": "file.fda"}
data = open_oct("file.fds")  # {"format": "fds", "path": "file.fds"}
```

## Extending the System

To add a new reader:

1. Create a class inheriting from `OctReaderBase`
2. Implement `can_read_path` and `read` methods
3. Register with the factory:

```python
from octmini.factory import ReaderFactory
from octmini.readers.base import OctReaderBase

class MyReader(OctReaderBase):
    @classmethod
    def can_read_path(cls, path):
        return path.suffix.lower() == ".myext"

    def read(self, path):
        # Your parsing logic here
        return {"format": "myformat", "path": str(path), ...}

# Register the reader
factory = ReaderFactory.default()
factory.register("my", MyReader)

# Now open_oct can handle .myext files
```

The design ensures that adding new readers doesn't require changes to the core selection logic in `get_reader_for_path`.

## Error Handling

Unsupported file types raise a `ValueError` with a diagnostic message listing supported extensions:

```
ValueError: No reader found for file 'unknown.xyz'. Supported extensions: ['fda', 'fds']
```

## Running Tests

Execute the test suite with:

```bash
python run_tests.py
```

This script sets up the environment and runs all tests using Python's built-in unittest module.