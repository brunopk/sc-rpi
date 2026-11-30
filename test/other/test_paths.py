"""Tests for `test.paths`."""

import os
import tempfile
from pathlib import Path
from unittest import TestCase

from sc_rpi.config import Config
from sc_rpi.utils.config import load_configurations
from test.paths import TEST_CONFIG_PATH


class TestPaths(TestCase):
    """Tests for the shared test paths."""

    def test_test_config_path_ignores_working_directory(self) -> None:
        """The test configuration is found even after changing the directory."""
        old_cwd = Path.cwd()
        with tempfile.TemporaryDirectory() as tmp:
            os.chdir(tmp)
            try:
                self.assertTrue(TEST_CONFIG_PATH.is_file())
            finally:
                os.chdir(old_cwd)

    def test_test_config_path_is_a_valid_config(self) -> None:
        """The test configuration loads as a `Config`."""
        self.assertIsInstance(load_configurations(TEST_CONFIG_PATH), Config)
