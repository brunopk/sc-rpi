# Home Assistant

## SC RPi integration with Home Assistant

SC RPi integrates with Home Assistant by creating [`light`](https://www.home-assistant.io/integrations/light.mqtt/) entities through the [MQTT discovery mechanism](https://www.home-assistant.io/integrations/mqtt/#mqtt-discovery). This mechanism is part of the official [MQTT integration](https://www.home-assistant.io/integrations/mqtt/). To install the MQTT integration follow [this](https://my.home-assistant.io/redirect/config_flow_start?domain=mqtt) link.

> In Home Assistant jargon, there are different *platforms* for devices, such as `light`, `sensor`, and many others. SC RPi generates and provides `light` entities.

### Discovery message

For each section of the strip, SC RPi publishes a discovery message. This example is for the section `ws2812b_strip_section_1`.

Topic:

```text
homeassistant/light/ws2812b_strip_section_1/config
```

Payload:

```json
{
  "name": "WS2812B Strip Section 1",
  "brightness": true,
  "command_topic": "scrpi/homeassistant/ws2812b_strip_section_1/command",
  "state_topic": "scrpi/homeassistant/ws2812b_strip_section_1/state",
  "unique_id": "ws2812b_strip_section_1",
  "default_entity_id": "light.ws2812b_strip_section_1",
  "availability": [
    {"topic": "scrpi/availability"},
    {"topic": "scrpi/homeassistant/ws2812b_strip_section_1/availability"}
  ],
  "availability_mode": "all",
  "schema": "json",
  "supported_color_modes": ["rgb"]
}
```

- `unique_id`: used internally, it identifies the entity in Home Assistant. It must be unique and stable: if it changes, Home Assistant creates a new entity.
- `default_entity_id`: entity id shown in the HA UI (suggested only on creation; needs `light.`), it does not have to match `unique_id`. Newer Home Assistant versions replace `object_id` with `default_entity_id`. 
- With `"schema": "json"`, Home Assistant reads the state, color and brightness as keys of one JSON object on `state_topic`.
- The `availability` list and `availability_mode` are explained in [Entities and availability](#entities-and-availability).

The message is built from [`HAMQTTDiscoveryMessage`](../src/sc_rpi/models/homeassistant/ha_mqtt_discovery_message.py) by `build_ha_refresh_messages` in [`utils/homeassistant.py`](../src/sc_rpi/utils/homeassistant.py).

### Entities and availability

Each section of the strip is one `light` entity. Its id (the object id) is the section id, for example `section_1`.

SC RPi has a global availability topic, and every entity also has its own:

```text
scrpi/availability
scrpi/homeassistant/<section id>/availability
```

The payloads are the plain strings `online` and `offline` (Home Assistant's defaults).

The [discovery message](#discovery-message) of each entity declares both topics with `availability_mode: "all"`, so the entity is available only when **both** are `online`:

```json
"availability_mode": "all",
"availability": [
  {"topic": "scrpi/availability"},
  {"topic": "scrpi/homeassistant/<section id>/availability"}
]
```

#### Global topic (`scrpi/availability`)

It is always **retained**, so Home Assistant knows the current value even if it starts after SC RPi. All entities become unavailable when it is `offline`.

- Last Will and Testament (LWT): `offline`, set before connecting. The broker publishes it if SC RPi dies or loses the connection abruptly.
- Birth: `online`, published after each connection (also after a reconnection).
- Shutdown: `offline`, published before disconnecting. A clean disconnect makes the broker discard the LWT, so without this message `online` would stay.

#### Entity topic (`scrpi/homeassistant/<section id>/availability`)

It is **retained** (like the discovery and state messages), so Home Assistant gets the value even if it subscribes after the message was published. It marks one entity as available or unavailable, as described below.

At startup, and each time a config is applied (`use_config`, or `reset`), SC RPi publishes, in this order:

1. `offline` for each entity that was running and whose section id is not in the applied config. The entity is only marked unavailable, it is **not** deleted, so its history and UI customization are kept.
2. The discovery message of each section of the applied config (including the `availability` list).
3. `online` for each section of the applied config.
4. The state of each section (ON/OFF, color and brightness).

At startup there are no previous entities, so there are no `offline` messages.

> To delete an entity for good, publish an empty retained payload to its `homeassistant/light/<section id>/config` topic.

## Mosquitto broker

### Installation

To install Mosquitto broker add-on:

1. Follow [this](https://my.home-assistant.io/redirect/supervisor_addon/?addon=core_mosquitto) link
2. Set your Home Assistance URL
3. Click "Open link"

### Configuration

Go to the add-on configuration page and set the "Logins" field like this :

```yaml
- username: appdaemon
  password: appdaemon
```

## Grafana

Refer to [Grafana app for Home Assistant](https://github.com/hassio-addons/addon-grafana).

## Glances

It's optional but recommended to install the [Glances add-on for Home Assistant](https://github.com/hassio-addons/addon-glances) to visualize [Glances](https://nicolargo.github.io/glances/) metrics.

## MQTT Explorer

For development and troubleshooting, it is also strongly recommended to install [MQTT Explorer](https://mqtt-explorer.com/). It can be installed on macOS using Homebrew, or as a Home Assistant add-on (see the [Gollum add-on repository for Home Assistant](https://github.com/GollumDom/addon-repository) and [this](https://community.home-assistant.io/t/addon-mqtt-explorer-new-version/603739/5) post on the Home Assistant forum).

## Links

- [Glances - App for Home Assistant](https://github.com/hassio-addons/addon-glances)
- [Glances - Official site](https://nicolargo.github.io/glances/)
- [Grafana - App for Home Assistant](https://github.com/hassio-addons/addon-grafana)
- [MQTT Discovery mechanism](https://www.home-assistant.io/integrations/mqtt/#mqtt-discovery)
- [MQTT Explorer - Home Assistant forum thread](https://community.home-assistant.io/t/addon-mqtt-explorer-new-version/603739/5)
- [MQTT Explorer - Gollum add-on repository for Home Assistant](https://github.com/GollumDom/addon-repository)
- [MQTT Explorer - Official site](https://mqtt-explorer.com/)
