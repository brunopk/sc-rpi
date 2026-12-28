# Spec Delta

## REMOVED Requirements

### Requirement: Saved sections keep their ids and names
**Reason**: `save_config` now renames generated section ids and generates a new name for every section.

**Migration**: See the added requirement `Saved section ids and names`.
Clients that use a renamed id must use the new one after loading the saved file.

## ADDED Requirements

### Requirement: Saved section ids and names
The `save_config` command SHALL save the sections of the running config, ordered by `start`.
It SHALL save each section with its running id, except for ids in the generated format
`scrpi_<configuration name>_section_XXXXXX` of the `add-section` capability:

- `<configuration name>` SHALL be replaced with the name the configuration is saved as.
- `XXXXXX` SHALL be kept, unless the new id is the id of another saved section.
  In that case a different value SHALL be generated.

It SHALL save each section with a new name, whatever its running name is. The new name SHALL be generated as
the `add-section` capability does, from the saved id and the name the configuration is saved as.

The running sections SHALL keep their ids and names. No Home Assistant entity is published or changed.

#### Scenario: Ids kept and names generated
- **WHEN** a `save_config` command is received with `name` `party` and the strip has two sections with ids `desk`
  and `shelf` and names `Desk` and `Shelf`
- **THEN** the saved sections have ids `desk` and `shelf`
- **AND** their names are `Section desk from SC RPi party configuration` and
  `Section shelf from SC RPi party configuration`
- **AND** the running sections keep the names `Desk` and `Shelf`

#### Scenario: Generated id renamed
- **WHEN** a `save_config` command is received with `name` `party` and a section has the id
  `scrpi_default_section_a1b2c3`
- **THEN** the saved section has the id `scrpi_party_section_a1b2c3`
- **AND** the running section keeps the id `scrpi_default_section_a1b2c3`

#### Scenario: Renamed id already used
- **WHEN** a `save_config` command is received with `name` `party` and two sections have the ids
  `scrpi_default_section_a1b2c3` and `scrpi_party_section_a1b2c3`
- **THEN** the two saved sections have different ids, both with the prefix `scrpi_party_section_`

#### Scenario: Home Assistant untouched
- **WHEN** a `save_config` command succeeds
- **THEN** no message is published to any Home Assistant topic
