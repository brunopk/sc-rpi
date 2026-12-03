"""Tests for the Home Assistant availability topics and discovery message."""

import json
from unittest import TestCase

from sc_rpi.models.homeassistant import HAMQTTDiscoveryMessage
from sc_rpi.utils.topics import build_ha_availability_topic


class TestAvailability(TestCase):
    """Tests for availability topics."""

    def test_availability_topic(self) -> None:
        """Topic follows the documented format."""
        self.assertEqual(
            "scrpi/homeassistant/section_1/availability",
            build_ha_availability_topic("section_1"),
        )

    def test_discovery_omits_availability_when_not_set(self) -> None:
        """The fields are optional."""
        message = HAMQTTDiscoveryMessage(
            "Desk",
            brightness=True,
            command_topic="c",
            default_entity_id="light.x",
            state_topic="s",
            unique_id="x",
        )
        data = json.loads(message.to_json())
        self.assertNotIn("availability", data)
        self.assertNotIn("availability_mode", data)
