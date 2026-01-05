# octmini: Extensible OCT File Reader Factory

A Python library providing an extensible, plugin-like factory for reading various OCT (Optical Coherence Tomography) file formats. The design prioritizes:

- **Extensibility without modification**: New readers can be added without changing core selection logic
- **Clear diagnostic failures**: Explicit error messages when file types are unsupported
- **Capability-based selection**: Readers self-report their ability to handle files
- **Testability**: Design supports comprehensive automated testing without real files

## Architecture Overview

### Core Components

#### ReaderFactory
The central component that manages reader registration and selection.

**Key Design Decisions:**

1. **Capability-based selection**: Each reader declares its ability to handle a file via `can_read_path()`. This allows readers to use any strategy (file extension, magic bytes, metadata inspection) without the factory needing to know implementation details.

2. **Registration order matters**: Readers are tried in registration order. This enables:
   - Specific readers (e.g., handling rare formats) to be registered first
   - General/greedy readers to be registered last as fallbacks
   - Predictable behavior without explicit priority fields

3. **Explicit error handling**: When no reader matches, `UnsupportedFileTypeError` is raised with:
   - The problematic file name and suffix
   - List of all attempted readers
   - Human-readable diagnostic message

4. **No string-based routing**: Unlike some factories, readers are not indexed by string keys. This means:
   - Adding new readers doesn't require a centralized registry update
   - Readers that handle multiple formats can be registered once
   - No silent failures due to typos in registry keys

### Reader Interface (OctReaderBase)

All readers must implement:

```python
class OctReaderBase(ABC):
    @classmethod
    @abstractmethod
    def can_read_path(cls, path: Path) -> bool:
        """Determine if this reader can handle the given file."""
        raise NotImplementedError

    @abstractmethod
    def read(self, path: Path) -> dict:
        """Read and return file contents as a dictionary."""
        raise NotImplementedError
```

**Design rationale:**
- `can_read_path()` is a **class method** because it should not require instantiation; capability checking happens before reader creation
- Returns a **dict** (not a custom class) for flexibility and simplicity
- Returns must include at minimum `format` and `path` keys (part of `open_oct()` contract)

### Built-in Readers

#### FdaReader
Handles `.fda` files (Heidelberg Engineering format).

```python
FdaReader.can_read_path(Path("scan.fda"))  # → True
```

#### FdsReader
Handles `.fds` files (proprietary FDS format).

```python
FdsReader.can_read_path(Path("scan.fds"))  # → True
```

## Usage

### Basic Usage with Default Factory

```python
from octmini.api import open_oct

# Automatically selects appropriate reader
result = open_oct("patient_scan.fda")
# Returns: {"format": "fda", "path": "/full/path/patient_scan.fda"}
```

### Direct Factory Usage

```python
from octmini.factory import ReaderFactory
from pathlib import Path

factory = ReaderFactory.default()
reader = factory.get_reader_for_path(Path("scan.fds"))
result = reader.read(Path("scan.fds"))
```

### Custom Reader Example

To add support for a new format:

```python
from pathlib import Path
from octmini.readers.base import OctReaderBase
from octmini.factory import ReaderFactory

class CustomReader(OctReaderBase):
    """Read custom OCT format."""

    @classmethod
    def can_read_path(cls, path: Path) -> bool:
        # Use any strategy: extension, magic bytes, etc.
        return path.suffix.lower() == ".custom"

    def read(self, path: Path) -> dict:
        # Your parsing logic here
        return {
            "format": "custom",
            "path": str(path),
            "data": parse_custom_file(path)
        }

# Register with a factory
factory = ReaderFactory.default()
factory.register(CustomReader)

# Now it works
result = factory.get_reader_for_path(Path("scan.custom"))
```

## Error Handling

### Unsupported File Types

When a file type is not supported:

```python
from octmini.factory import ReaderFactory, UnsupportedFileTypeError

factory = ReaderFactory.default()

try:
    factory.get_reader_for_path(Path("unknown.xyz"))
except UnsupportedFileTypeError as e:
    print(e)
    # Output: No reader found for 'unknown.xyz' (suffix: '.xyz',
    #         tried readers: FdaReader, FdsReader)
```

This error provides:
- **File name** and **suffix** for context
- **List of attempted readers** for debugging
- Clear message indicating the reader was not found

### Type Validation

Registering an invalid reader raises TypeError:

```python
factory.register(NotAReader)  # Raises TypeError
```

## Extension Patterns

### Pattern 1: Adding Format Support

The most common extension: supporting a new OCT format.

```python
class NewFormatReader(OctReaderBase):
    @classmethod
    def can_read_path(cls, path: Path) -> bool:
        return path.suffix.lower() == ".newformat"

    def read(self, path: Path) -> dict:
        # Implementation
        ...

factory = ReaderFactory.default()
factory.register(NewFormatReader)
```

### Pattern 2: Intelligent Format Detection

A reader can use multiple strategies:

```python
class SmartReader(OctReaderBase):
    @classmethod
    def can_read_path(cls, path: Path) -> bool:
        # Try extension first
        if path.suffix.lower() in [".oct", ".oct2"]:
            return True
        
        # Fall back to magic byte detection
        try:
            with open(path, 'rb') as f:
                header = f.read(4)
                return header == b'OCT\x00'
        except Exception:
            return False
    
    def read(self, path: Path) -> dict:
        # Implementation
        ...
```

### Pattern 3: Version-Specific Readers

Handle multiple versions of a format:

```python
class LegacyFdaReader(OctReaderBase):
    """Handle old FDA format versions."""
    
    @classmethod
    def can_read_path(cls, path: Path) -> bool:
        if path.suffix.lower() != ".fda":
            return False
        # Check internal format version
        return is_legacy_fda(path)

class ModernFdaReader(OctReaderBase):
    """Handle new FDA format versions."""
    
    @classmethod
    def can_read_path(cls, path: Path) -> bool:
        if path.suffix.lower() != ".fda":
            return False
        return is_modern_fda(path)

# Register specific readers first, then fallback
factory = ReaderFactory(readers=[
    LegacyFdaReader,
    ModernFdaReader,
    # ... other readers
])
```

### Pattern 4: Creating Specialized Factories

For specific workflows or environments:

```python
class ClinicFactory(ReaderFactory):
    """Factory for clinical workstation with extra formats."""
    
    @staticmethod
    def default() -> "ClinicFactory":
        factory = ClinicFactory(readers=[
            ClinicProprietaryReader,
            FdaReader,
            FdsReader,
            LegacyReader,
        ])
        return factory

# Usage
factory = ClinicFactory.default()
result = factory.get_reader_for_path(path)
```

## Design Principles

### Why Not String-Based Registry?

Traditional factories use string keys:

```python
# ❌ Not used here (for good reasons)
factory.register("fda", FdaReader)
reader = factory.get_reader("fda")
```

**Problems:**
- Silent failures from typos: `factory.get_reader("fDA")` returns None
- Requires centralized documentation of all keys
- Doesn't work for readers handling multiple formats without duplication
- No way to express "try these readers in order"

**Our approach:**
- Readers decide if they can handle a file
- Factory asks all readers; no string lookup needed
- Adding a reader is just calling `register()` with the class
- Order is explicit and predictable

### Why can_read_path() as Class Method?

**Alternative 1:** Instantiate every reader to check capability
```python
# ❌ Inefficient
reader_instance = FdaReader()
if reader_instance.can_read_path(path):
    result = reader_instance.read(path)
```

**Why not:**
- Wasteful instantiation for readers that won't be used
- Readers might fail to instantiate for unrelated reasons
- Capability check shouldn't require full initialization

**Our approach:**
- `can_read_path()` is a class method (lightweight check)
- Only instantiate if the reader claims capability
- Separation of concerns: capability vs. instantiation

### Why Return Dict Instead of Custom Class?

**Alternative:** Custom dataclass or named tuple
```python
# ❌ Less flexible
class OctData:
    def __init__(self, format, path, metadata):
        self.format = format
        ...
```

**Why not:**
- Constrains all readers to same structure
- Makes it harder to add reader-specific metadata
- Adds validation burden to base class

**Our approach:**
- Return `dict` for maximum flexibility
- Contract only specifies required keys (`format`, `path`)
- Each reader can include format-specific data
- Easy to serialize (JSON, pickle)

## Testing

The project includes comprehensive tests covering:

- **Factory initialization**: Verify built-in readers are registered
- **Reader selection**: Each reader is selected for its file type
- **Error handling**: Unsupported files raise informative errors
- **Extensibility**: Custom readers work correctly
- **Selection order**: Readers tried in registration order
- **Edge cases**: Multiple dots in filename, no extension, empty factory
- **Integration**: Works correctly with `open_oct()` API

Run tests with:

```bash
.\run_tests.ps1
```

This script:
1. Creates/reuses a Python virtual environment
2. Installs no external dependencies (uses unittest)
3. Runs all tests with detailed output
4. Reports pass/fail status

## File Structure

```
octmini/
├── __init__.py           # Package initialization
├── api.py                # Public API (open_oct)
├── factory.py            # ReaderFactory implementation
└── readers/
    ├── __init__.py
    ├── base.py           # OctReaderBase abstract class
    ├── fda.py            # FdaReader implementation
    └── fds.py            # FdsReader implementation

tests/
├── __init__.py
├── test_factory.py       # Comprehensive test suite
└── README.md             # Testing documentation

run_tests.ps1            # One-command test runner
README.md                # This file
```

## Future Enhancements

Potential extensions to the architecture:

1. **Reader metadata**: Readers could expose capabilities (supported channels, formats, versions) for more sophisticated selection
2. **Async readers**: Support for async I/O in `read()` for large files
3. **Caching**: Optional result caching at factory level
4. **Plugin system**: Dynamic loading of readers from external modules
5. **Validation**: Optional schema validation of parsed results
6. **Telemetry**: Track which readers are used most frequently

All these could be added without modifying core selection logic, demonstrating the extensibility of the design.

## Summary

octmini provides a clean, extensible architecture for reading OCT files. The factory pattern with capability-based selection allows:

- Adding new formats without modifying core logic
- Clear error messages for debugging
- Testable design without real files
- Flexible reader implementation strategies
- Predictable behavior through explicit ordering

The design prioritizes clarity and maintainability, making it suitable for production use and easy for other developers to extend.
