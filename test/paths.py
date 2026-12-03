"""Paths shared by the tests (not a test module)."""

from pathlib import Path

TEST_CONFIG_PATH = Path(__file__).parent / "fixtures" / "config_test.yaml"
"""Test configuration, resolved from this module so it ignores the working directory."""
