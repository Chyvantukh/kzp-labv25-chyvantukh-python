"""Smoke tests for the project package."""

import kzp_lab06


def test_package_imports() -> None:
    """Verify that the package is importable after installation."""
    assert kzp_lab06.__doc__
