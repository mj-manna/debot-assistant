"""Smoke tests for package import."""

import debot


def test_version() -> None:
    assert debot.__version__ == "0.1.0"


def test_import_app() -> None:
    from debot.core.app import Application

    assert Application is not None
