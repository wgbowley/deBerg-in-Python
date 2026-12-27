# pylint: skip-file
"""
File: runner.py

Reference commands:
    coverage run src/tests/runner.py
    coverage report -m

"""

import sys
import unittest
from pathlib import Path

# Allow running from repo root: python src/tests/runner.py
sys.path.insert(0, str(Path(__file__).resolve().parent))

def build_suite() -> unittest.TestSuite:
    """Discover all tests in the directory containing this file."""
    loader = unittest.TestLoader()
    return loader.discover(
        start_dir=str(Path(__file__).resolve().parent),
        pattern="test_*.py",
        top_level_dir=str(Path(__file__).resolve().parent),
    )


def main() -> int:
    """Run the suite and return a process exit code."""
    suite = build_suite()
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())