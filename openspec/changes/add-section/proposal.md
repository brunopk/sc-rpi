# Proposal

## Why

Sections can only be created from the initial configuration (`config/default.yaml`) or a saved configuration. To get a new section, users must edit a YAML file and run `use_config` or `reset`. A command to add a section at runtime lets users grow the running configuration over MQTT.

## What Changes

- Add an `add_section` command that creates a new section in the running configuration, with `start`, `end` and, optionally, `color`, `name` and `is_on`. The command takes no id: SC RPi generates a unique id (a UUID, see `design.md`) and returns it in the result.
- Validate the new section with the rules already used for sections: range inside the strip, `end >= start`, valid color, no overlap with existing sections (`SECTION_OVERLAPPING`).
- Publish the Home Assistant discovery message, availability and state for the new section, so it appears as a light entity without a restart.
- Return the SC RPi result with the running sections, built from `hw_controller`, as the other commands do.
- Render the strip as the last step, and document the command in `doc/commands.md`.
- The section is part of the running configuration only. It is saved only if the user runs `save_config` afterwards.

## Capabilities

### New Capabilities
- `add-section`: the `add_section` command: arguments, validation and errors, running-configuration update, Home Assistant entity creation and result format.

### Modified Capabilities
<!-- None: no existing requirement changes. `status`, `save-config` and `reset` already
     describe the running sections generically, so they cover the new section. -->

## Impact

- **Code**: a new command, and support in the section handling for adding a section with a **generated id**.
- **API**: new MQTT command `add_section`. Existing commands are unchanged.
- **Docs**: `doc/commands.md`, and the `help` command output if it lists commands.
- **Tests**: tests for the new command.
