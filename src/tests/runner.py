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
dir = str(Path(__file__).resolve().parent)
sys.path.insert(0, dir)

def build_suite() -> unittest.TestSuite:
    """ Discover tests in the directory containing this file. """
    loader = unittest.TestLoader()
    return loader.discover(start_dir=dir, pattern="test_*.py", top_level_dir=dir)


def main() -> int:
    """Run the suite and return a process exit code."""
    suite = build_suite()
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    if result.wasSuccessful():
        return True

    return False


if __name__ == "__main__":
    sys.exit(main())