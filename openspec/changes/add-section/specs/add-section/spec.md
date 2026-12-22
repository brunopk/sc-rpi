# Spec Delta

## Purpose

Lets users add a section to the running configuration over MQTT,
without editing a config file or restarting the service.

## ADDED Requirements

### Requirement: Add a section to the running configuration
The system SHALL provide an `add_section` command.

- `start` and `end` are required. They are led positions, both inclusive.
- `color` (`r`, `g`, `b`) is optional. When omitted, it SHALL be black (`0, 0, 0`).
- `name` (text) is optional. When omitted, it SHALL be the id of the new section.
- `is_on` (boolean) is optional. When omitted, it SHALL be `true`.

The command SHALL add one section with these values to the running configuration.
It SHALL NOT change any existing section.

#### Scenario: All arguments given
- **WHEN** those leds are free and an `add_section` command is received with:
  - `start` `10` and `end` `19`
  - `color` `{"r": 0, "g": 255, "b": 0}`
  - `name` `Shelf`
  - `is_on` `false`
- **THEN** the running configuration has a new section with that range, color, name and off state

#### Scenario: Optional arguments omitted
- **WHEN** an `add_section` command is received with only `start` and `end`
- **THEN** the new section is on, its color is `0, 0, 0` and its name is its id

#### Scenario: Existing sections unchanged
- **WHEN** an `add_section` command succeeds after an existing section was changed by an earlier command
- **THEN** every existing section keeps its current id, name, range, color and on/off state

### Requirement: SC RPi generates the section id
The system SHALL generate the id of the new section as a UUID, different from the id of every running section.
The command SHALL NOT take an id as an argument.

#### Scenario: Unique ids
- **WHEN** two `add_section` commands with different free ranges succeed
- **THEN** the two new sections have different UUID ids

### Requirement: Invalid sections are rejected
The system SHALL reject an invalid `add_section` command and publish an error result to the SC RPi result topic.

| Condition | `status` | Code |
|---|---|---|
| `start` or `end` is missing | 400 | `BAD_REQUEST` |
| An argument has the wrong type | 400 | `BAD_REQUEST` |
| `start` is below `0` | 400 | `BAD_REQUEST` |
| `end` is below `start` | 400 | `BAD_REQUEST` |
| `end` is not below the strip length | 400 | `BAD_REQUEST` |
| A `color` component is outside `0` to `255` | 400 | `INVALID_COLOR` |
| The range shares a led with an existing section, on or off | 409 | `SECTION_OVERLAPPING` |

A rejected command SHALL leave the sections, the strip, the config files and the Home Assistant entities unchanged.

#### Scenario: Missing limit
- **WHEN** an `add_section` command is received without `end`
- **THEN** an error result with `status` 400 and code `BAD_REQUEST` is published and no section is added

#### Scenario: Range outside the strip
- **WHEN** an `add_section` command is received with an `end` equal to the strip length
- **THEN** an error result with `status` 400 and code `BAD_REQUEST` is published and no section is added

#### Scenario: End before start
- **WHEN** an `add_section` command is received with `start` `10` and `end` `9`
- **THEN** an error result with `status` 400 and code `BAD_REQUEST` is published and no section is added

#### Scenario: Invalid color
- **WHEN** an `add_section` command is received with a `color` component of `256`
- **THEN** an error result with `status` 400 and code `INVALID_COLOR` is published and no section is added

#### Scenario: Overlap by a single led
- **WHEN** an existing section ends at led `9` and an `add_section` command is received with `start` `9`
- **THEN** an error result with `status` 409 and code `SECTION_OVERLAPPING` is published and no section is added

### Requirement: Result identifies the new section
On success the SC RPi result topic SHALL receive `status` 202 and `command_name` `add_section`.

The `payload` SHALL hold:

- The same fields as the `payload` of a `status` result:
  - `sections`: the running sections, including the new one.
  - `active_configuration`.
  - `description`.
- `section_id`: the id of the new section.

#### Scenario: New id returned
- **WHEN** an `add_section` command succeeds
- **THEN** `payload.section_id` is the id of exactly one entry of `payload.sections`
- **AND** that entry has the requested range, color and on/off state

#### Scenario: Active configuration unchanged
- **WHEN** the active configuration is `night` and an `add_section` command succeeds
- **THEN** `payload.active_configuration` is `night`

### Requirement: New section appears in Home Assistant
On success the system SHALL publish these retained messages, in this order:

1. The discovery message of the new section, with the cross availability list of the `ha-availability` capability.
2. `online` on the availability topic of the section.
3. The state of the section:
   - ON or OFF, matching `is_on`.
   - The color of the section.
   - The default section brightness.

The entity SHALL accept Home Assistant commands like the entity of any other section.

#### Scenario: Entity created
- **WHEN** an `add_section` command succeeds
- **THEN** the discovery message, the availability and the state of the new section are published, without a restart

#### Scenario: Section added off
- **WHEN** an `add_section` command with `is_on` `false` succeeds
- **THEN** the state of the new entity is OFF

#### Scenario: Control from Home Assistant
- **WHEN** Home Assistant sends an OFF command to the entity of an added section
- **THEN** that section is turned off

### Requirement: Strip shows the new section
On success the system SHALL re-render the strip.
The leds of the new section SHALL show its color when it is on. They SHALL be unlit when it is off.

#### Scenario: Leds updated
- **WHEN** an `add_section` command with a color and `is_on` `true` succeeds
- **THEN** the leds from `start` to `end` show that color and all other leds are unchanged

### Requirement: Added sections are not saved automatically
The `add_section` command SHALL NOT create, modify or delete any config file.
The new section is part of the running configuration only, until a `save_config` command saves it.

#### Scenario: Lost on reset
- **WHEN** a section is added and a `reset` command is received without a `save_config` in between
- **THEN** the added section is no longer in the running configuration and its entity is marked unavailable

#### Scenario: Kept by save_config
- **WHEN** a section is added, `save_config` saves the running configuration as `party` and `use_config` loads `party`
- **THEN** the section is restored with the same id, name, range, color and on/off state
