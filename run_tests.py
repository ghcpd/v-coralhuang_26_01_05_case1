#!/usr/bin/env python3
"""
One-command test script for octmini project.
Sets up/reuses environment and runs tests.
"""

import sys
import subprocess
from pathlib import Path

def main():
    # Ensure we're in the project root
    project_root = Path(__file__).parent
    sys.path.insert(0, str(project_root))

    # Run tests using unittest
    result = subprocess.run([sys.executable, "-m", "unittest", "discover", "tests", "-v"],
                          cwd=project_root, capture_output=True, text=True)

    print(result.stdout)
    if result.stderr:
        print(result.stderr, file=sys.stderr)

    return result.returncode

if __name__ == "__main__":
    sys.exit(main())