# Proposal

## Why

Sections can only be created from the initial configuration (`config/default.yaml`) or a saved configuration.
To get a new section, users must edit a YAML file and run `use_config` or `reset`.
A command to add a section at runtime lets users grow the running configuration over MQTT.

## What Changes

- Add an `add_section` command that creates a new section in the running configuration.
  - The client can choose the section id; otherwise SC RPi generates one, which includes the active configuration name.
  - The section name is optional; without one, SC RPi generates it from the id and the active configuration name.
- Change `save_config` to rename generated section ids after the configuration being saved.
  - Every section is saved with a newly generated name, even if the client chose its name.
  - Example: saving as `party` writes `scrpi_default_section_a1b2c3` as `scrpi_party_section_a1b2c3`.
  - Only the saved file changes. The running sections keep their ids until that file is loaded.
- Validate the new section with the rules already used for sections, and reject an id already in use.
- Publish these Home Assistant messages for the new section, so it appears as a light entity without a restart:
  - Discovery message.
  - Availability.
  - State.
- Return the SC RPi result with the running sections, built from `hw_controller`, as the other commands do.
- Return the `name` of each section in every result that lists sections.
- Render the strip as the last step.
- The section is part of the running configuration only. It is saved only if the user runs `save_config` afterwards.

## Capabilities

### New Capabilities
- `add-section`: the `add_section` command:
  - Arguments.
  - Validation and errors.
  - Running-configuration update.
  - Home Assistant entity creation.
  - Result format.

### Modified Capabilities
- `status`: the listed sections also include `name`.
- `save-config`: generated section ids, and the names of all sections, are saved with the name of the
  configuration being saved.
  - Example: saving as `party` writes `scrpi_default_section_a1b2c3` as `scrpi_party_section_a1b2c3`.

## Impact

- **API**:
  - New MQTT command `add_section`.
  - New error code `SECTION_ALREADY_EXISTS`.
  - Results that list sections gain a `name` field.
  - `save_config` can save a section under an id that differs from its running id.
