"""Contains the `HardwareControllerTest` class."""

from __future__ import annotations

from dataclasses import replace
from unittest import TestCase

from sc_rpi.controllers.hardware_controller import HardwareController
from sc_rpi.utils.config import load_configurations
from test.paths import TEST_CONFIG_PATH


class HardwareControllerTest(TestCase):
    """Used to test `HardwareController` directly (not through a command).

    Each test gets a fresh controller from the test configuration, with no sections.
    """

    def setUp(self) -> None:
        """Build a controller without sections for each test."""
        config = load_configurations(TEST_CONFIG_PATH)
        strip = replace(config.strip, sections=[])
        self.controller = HardwareController(replace(config, strip=strip))
