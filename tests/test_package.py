"""Smoke tests for the project package."""

import python


def test_package_imports() -> None:
    """Verify that the package is importable after installation."""
    assert python.__doc__
