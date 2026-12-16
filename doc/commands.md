# Commands

## Introduction

The topics that define the MQTT API to interact with SC RPi are the following :

- **Command topic: `scrpi/command`**
- **Result topic: `scrpi/result`**

Note that there's one **command topic** for all sections in the strip (see [`/src/sc_rpi/utils/topics.py`](/src/sc_rpi/utils/topics.py)). The result topic is for both, successful and failed command results. All messages, on the command or result topic, are **JSON-formatted** messages. For example commands have this format:

```json
{
  "command_name": "command_name",
  "command_args": {}
}
```

All commands, will return a result through the **result topic**:

```json
{
    "status": 201,
    "command_name": "command_name"
}
```

Also [messages](/doc/homeassistant.md) from Home Assitant will have a result on the result topic. 

Example of a failed command result :

```json
{
    "status": 400,
    "command_name": "command_name",
    "error": {
      "code": "ALREADY_ON",
      "description": "Section already on"
    }
}
```

Where :

- colors are represented as an array of three values (RGB).
- `status` is an integer that adheres to the same semantics as in HTTP.
- `code` is the error code (string).
- Successful SC RPi results will have a `payload` field with is a nested JSON.
- Failed command messages will have an `error` field (instead of `payload`) with a nested JSON.

## Commands

### `edit_section`

Change attributes of a section.

Required arguments:

- `section_id` : id of the section to edit (string)

#### Example 1
  
```json
{
  "command_name": "edit_section",
  "command_args": {
    "section_id": "section_1",
    "end": 40
  }
}
```

Returns:

```json
{
  "status": 201,
  "command_name": "edit_section",
  "payload": {
    "sections": [{
        "id": "section_1",
        "start": 0,
        "end": 40,
        "color": [255, 0, 0],
        "is_on": true
      }, {
        "id": "section_2",
        "start": 150,
        "end": 299,
        "color": [0, 255, 0],
        "is_on": true
    }]
  }
}
```

#### Example 2
  
```json
{
  "command_name": "edit_section",
  "command_args": {
    "section_id": "section_1",
    "end": 40,
    "start": 10
  }
}
```
  
Returns:

```json
{
  "status": 201,
  "command_name": "edit_section",
  "data": {
    "sections": [{
        "id": "section_1",
        "start": 10,
        "end": 40,
        "color": [255, 0, 0],
        "is_on": true
      }, {
        "id": "section_2",
        "start": 150,
        "end": 299,
        "color": [0, 255, 0],
        "is_on": true
    }]
  }
}
```

#### Example 3
  
```json
{
  "command_name": "edit_section",
  "command_args": {
    "section_id": "section_1",
    "color": [123, 123, 123]
  }
}
```

Returns:
  
```json
{
  "status": 201,
  "command_name": "edit_section",
  "data": {
    "sections": [{
        "id": "section_1",
        "start": 10,
        "end": 40,
        "color": [123, 123, 123],
        "is_on": true
      }, {
        "id": "section_2",
        "start": 150,
        "end": 299,
        "color": [0, 255, 0],
        "is_on": true
    }]
  }
}
```

### `get_config`

Returns the [saved configuration](glossary.md#saved-configuration) `config/<name>.yaml`, with the same structure as the file, without applying it. 

- Secret values (e.g. MQTT password) are replaced by `********`.
- To see the running state of the strip, use [`status`](#status).

Arguments:

- `name` (required): name of a [saved configuration](glossary.md#saved-configuration) (letters, digits, `-` and `_`, 1 to 64 characters).

#### Example

```json
{
  "command_name": "get_config",
  "command_args": { "name": "party" }
}
```

Returns (shortened to one section):

```json
{
  "status": 202,
  "command_name": "get_config",
  "payload": {
    "connection_timeout": 0.25,
    "default_gateway": "192.168.0.1",
    "default_network_interface": "en0",
    "env": "dev",
    "log_level": "DEBUG",
    "mqtt": {
      "broker": {
        "host": "homeassistant.local",
        "password": "********",
        "port": 1883,
        "username": "test"
      }
    },
    "status_led": 17,
    "strip": {
      "brightness": 255,
      "channel": 0,
      "default_section_brightness": 100,
      "dma": 10,
      "freq_hz": 800000,
      "invert": false,
      "pin": 18,
      "strip_length": 300,
      "sections": [
        {
          "color": { "r": 0, "g": 255, "b": 0 },
          "end": 9,
          "id": "p1",
          "is_on": true,
          "name": "P1",
          "start": 0
        }
      ]
    },
    "description": "Friday lights"
  }
}
```


### `help`

Return available commands.

#### Example

```json
{
  "command_name": "help"
}
```

Returns:

```json
{
  "status": 201,
  "command_name": "help",
  "payload": {
    "commands": [
      "command_1",
      "command_2"
    ]
  }
}
```

### `reset`

Reset the strip sections using the configuration named in `active_configuration` (see the [`status`](#status) command), or the [saved configuration](glossary.md#saved-configuration) given in the `name` argument. 

- Validation, errors and Home Assistant state updates are the same as in [`use_config`](#use_config).

**Arguments**:

- `name` (optional): name of a [saved configuration](glossary.md#saved-configuration). Defaults to the [active configuration](glossary.md#active-configuration). When given, this configuration will become the active configuration.

**Result**

The result has the same `payload` as [`status`](#status) right after the command.

#### Example 1

```json
{
  "command_name": "reset"
}
```

#### Example 2

Returns (for a default configuration with one section):

```json
{
  "status": 202,
  "command_name": "reset",
  "payload": {
    "sections": [
      {
        "id": "section_1",
        "start": 0,
        "end": 99,
        "color": { "r": 0, "g": 255, "b": 0 },
        "is_on": true
      }
    ],
    "active_configuration": "default",
    "description": ""
  }
}
```

### `save_config`

Save the [running configuration](glossary.md#running-configuration) (sections with their range, color and on/off state, plus the description) as `config/<name>.yaml`, so it can be loaded later with [`use_config`](#use_config) or [`reset`](#reset).

- The [active configuration](glossary.md#active-configuration) is not changed.
- Sections are saved with the ids and names they have, ordered by `start`.
- The saved file keeps the MQTT password (it must be a valid configuration); the result shows it masked.
- The strip is not re-rendered, no section changes and no Home Assistant message is published.

Arguments:

- `name` (optional): name for the [saved configuration](glossary.md#saved-configuration) (letters, digits, `-` and `_`, 1 to 64 characters). When the `name` argument is omitted, the [active configuration](glossary.md#active-configuration)'s name is used. The `.yaml` extension is added automatically so it's not necessary to be included in the `name` value.
- `description` (optional, default: empty string): a text description of the configuration.
- `overwrite` (optional, default `false`): an existing [saved configuration](glossary.md#saved-configuration) is only replaced when `overwrite` is `true`; otherwise saving with a name that is already taken may fail with `CONFIG_ALREADY_EXISTS`.

#### Example

```json
{
  "command_name": "save_config",
  "command_args": { "name": "party", "description": "Friday night lights" }
}
```

The `payload` is the [saved configuration](glossary.md#saved-configuration) (same structure as returned by [`get_config`](#get_config)):

```json
{
  "status": 202,
  "command_name": "save_config",
  "payload": {
    "connection_timeout": 0.25,
    "default_gateway": "192.168.0.1",
    "default_network_interface": "en0",
    "env": "dev",
    "log_level": "DEBUG",
    "mqtt": {
      "broker": {
        "host": "homeassistant.local",
        "password": "********",
        "port": 1883,
        "username": "test"
      }
    },
    "status_led": 17,
    "strip": {
      "brightness": 255,
      "channel": 0,
      "default_section_brightness": 100,
      "dma": 10,
      "freq_hz": 800000,
      "invert": false,
      "pin": 18,
      "strip_length": 300,
      "sections": [
        {
          "color": { "r": 0, "g": 255, "b": 0 },
          "end": 9,
          "id": "desk",
          "is_on": true,
          "name": "Desk",
          "start": 0
        }
      ]
    },
    "description": "Friday night lights"
  }
}
```


### `status`

Return information of the current status of SC RPI: 

- The running sections
- The name of the [active configuration](glossary.md#active-configuration)
- Description.

#### Example
  
```json
{
  "command_name": "status"
}
```

Returns:

```json
{
  "status": 201,
  "command_name": "status",
  "payload": {
    "sections": [{
        "id": "123e4567-e89b-12d3-a456-426614174001",
        "start": 150,
        "end": 299,
        "color": "#00ff00",
        "is_on": true
    }],
    "active_configuration": "default",
    "description": ""
  }
}
```

### `turn_section_off`

Turn off specific sections or the whole strip

#### Example 1
  
```json
{
  "command_name": "turn_section_off"
}
```

#### Example 2

```json
{
  "command_name": "turn_off",
  "command_args": {
    "section_id": "section_1"
  }
}
```

Returns:

```json
{
  "status": 201,
  "command_name": "turn_section_off",
  "data": {
    "sections": [{
          "id": "section_1",
          "start": 0,
          "end": 149,
          "color": [255, 0, 0],
          "is_on": false
        }, {
          "id": "section_2",
          "start": 150,
          "end": 299,
          "color": [0, 255, 0],
          "is_on": true
    }]
  }
}
```

### `turn_section_on`

Turn on specific sections or the whole strip

#### Example 1

```json
{
  "command_name": "turn_section_on",
  "command_args": {
    "section_id": "section_1"
  }
}
```

Returns:

```json
{
  "status": 201,
  "command_name": "turn_section_on",
  "data": {
    "sections": [{
          "id": "section_1",
          "start": 0,
          "end": 149,
          "color": [255, 0, 0],
          "is_on": true
        }, {
          "id": "section_2",
          "start": 150,
          "end": 299,
          "color": [0, 255, 0],
          "is_on": true
    }]
  }
}
```

#### Example 2

```json
{
  "command_name": "turn_section_on",
  "command_args": {
    "section_id": "section_1",
    "color": [123, 123, 123]
  }
}
```

Returns:

```json
{
  "status": 201,
  "command_name": "turn_section_on",
  "data": {
    "sections": [{
          "id": "section_1",
          "start": 0,
          "end": 149,
          "color": [123, 123, 123],
          "is_on": true
        }, {
          "id": "section_2",
          "start": 150,
          "end": 299,
          "color": [0, 255, 0],
          "is_on": true
    }]
  }
}
```

### `use_config`

Apply the [saved configuration](glossary.md#saved-configuration) indicated in the `name` argument (`config/<name>.yaml`). 

- Sections (ranges, colors, on/off state) and the description are replaced and the strip is re-rendered. 
- Hardware (strip) and MQTT settings of the loaded file are **not** applied. 
- The previous Home Assistant entities are marked unavailable (`offline`, not deleted) and entities for the loaded sections are published and marked available.
- On success the `name` argument becomes the [active configuration](glossary.md#active-configuration); on failure it is unchanged.

Arguments:

- `name` (required): name of a [saved configuration](glossary.md#saved-configuration) (letters, digits, `-` and `_`, 1 to 64 characters).

#### Example

```json
{
  "command_name": "use_config",
  "command_args": { "name": "night" }
}
```

Returns:

```json
{
  "status": 202,
  "command_name": "use_config",
  "payload": {
    "sections": [
      {
        "id": "night_section_1",
        "start": 0,
        "end": 9,
        "color": { "r": 0, "g": 255, "b": 0 },
        "is_on": false
      }
    ],
    "active_configuration": "night",
    "description": ""
  }
}
```


### `version`

#### Example
  
```json
{
  "command_name": "version"
}
```

Returns :

```json
{
  "status": 202,
  "command_name": "version",
  "payload": {
      "python_version": "3.8.18",
      "sc_rpi_version": "0.1.0"
  }
}
```

## Errors

A failed command is answered on the result topic with an `error` field (see the [introduction](#introduction)). These are the errors of all commands. When a command fails, the strip, the sections and the [active configuration](glossary.md#active-configuration) are left unchanged and no file is written.

| `status` | `code`                  | Description                                                                                                                                                                                      |
|----------|-------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| 400      | `BAD_REQUEST`           | The message is not valid JSON or has invalid arguments (for example `edit_section` without `start`, `end` or `color`, or a range with `end < start`, `start < 0` or `end` beyond the strip)      |
| 400      | `INVALID_COLOR`         | A color value is not valid (`edit_section`, `turn_section_on`)                                                                                                                                   |
| 400      | `INVALID_COMMAND`       | A Home Assistant command cannot be mapped to an SC RPi command                                                                                                                                   |
| 400      | `INVALID_CONFIG_NAME`   | The `name` argument has characters other than letters, digits, `-`, `_` (`get_config`, `save_config`, `use_config`, `reset`)                                                                     |
| 400      | `MISSING_CONFIG_NAME`   | The `name` argument is missing (`get_config`, `use_config`)                                                                                                                                      |
| 400      | `RESERVED_CONFIG_NAME`  | The name used by `save_config` (given, or the active one) is `default` (in any letter case), also with `overwrite`                                                                               |
| 404      | `CONFIG_NOT_FOUND`      | No [saved configuration](glossary.md#saved-configuration) has that name. In `reset` without the `name` argument, the [active configuration](glossary.md#active-configuration)'s file was deleted |
| 404      | `SECTION_NOT_FOUND`     | No section has that `section_id`                                                                                                                                                                 |
| 409      | `CONFIG_ALREADY_EXISTS` | A [saved configuration](glossary.md#saved-configuration) with that name already exists and `overwrite` is not `true` (`save_config`)                                                             |
| 409      | `SECTION_OVERLAPPING`   | The new range overlaps another section (sharing a single LED is an overlap)                                                                                                                      |
| 500      | `INTERNAL_SERVER_ERROR` | Any unexpected error                                                                                                                                                                             |
| 500      | `INVALID_CONFIG`        | The configuration file cannot be parsed, or a section overlaps or exceeds the strip (`get_config`, `use_config`, `reset`)                                                                        |

## Links

- [A Beginner’s Guide to MQTT: Understanding MQTT, Mosquitto Broker, and Paho Python MQTT Client](https://medium.com/@potekh.anastasia/a-beginners-guide-to-mqtt-understanding-mqtt-mosquitto-broker-and-paho-python-mqtt-client-990822274923)
- [Home Assistant - MQTT Discovery mechanism](https://www.home-assistant.io/integrations/mqtt/#mqtt-discovery)
- [MQTT Explorer - Official site](https://mqtt-explorer.com/)
- [MQTT protocol - Official site](https://mqtt.org/)
- [Paho](https://pypi.org/project/paho-mqtt/)
