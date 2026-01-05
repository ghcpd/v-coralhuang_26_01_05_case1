# Test Suite for octmini

This directory contains comprehensive tests for the octmini package.

## Running Tests

Use the `run_tests.ps1` script from the root directory:

```powershell
.\run_tests.ps1
```

This script will:
1. Set up a Python environment (venv)
2. Install required dependencies
3. Run all tests with detailed output

## Test Files

- **test_factory.py**: Comprehensive tests for the ReaderFactory, covering:
  - Default factory initialization with built-in readers
  - Reader selection logic for FDA and FDS files
  - Error handling for unsupported file types
  - Extensibility with custom readers
  - Edge cases and boundary conditions
  - Integration with the open_oct API

## Test Coverage

The test suite includes 30+ test cases covering:

- **Factory Initialization**: Verify that default() correctly registers built-in readers
- **Reader Selection**: Test that the factory correctly selects readers based on file extension
- **Error Handling**: Verify that unsupported files raise informative errors
- **Extensibility**: Test registration of custom readers without modifying core logic
- **Priority**: Verify that readers are tried in registration order
- **Integration**: Test interaction with FdaReader, FdsReader, and open_oct()

## Design Principles

The test suite is designed around these principles:

1. **Behavior-driven**: Tests validate external behavior, not implementation details
2. **Isolation**: Tests use mock objects where appropriate and don't depend on real files
3. **Clarity**: Test names clearly describe what they validate
4. **Comprehensive**: Critical paths and edge cases are covered
5. **Maintainability**: Tests are organized logically and easy to extend
