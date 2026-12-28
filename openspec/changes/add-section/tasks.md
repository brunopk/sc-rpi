# Tasks

## 1. Section names in results

- [ ] 1.1 Add `name` to `Section` in `commands/results.py` and fill it in `map_section_list` (`utils/mappings.py`), as
  in [decision 6](design.md#6-name-is-added-to-the-shared-result-section).
  - Verify with:
    - A test in `test/commands/test_status_cmd.py`: a running section named `Shelf` is listed with `name` `Shelf`.
    - `python -m unittest discover` passes.
- [ ] 1.2 Add `name` to every section entry in the result examples of `doc/commands.md`.
  - Check that:
    - Each listed section of `edit_section`, `reset`, `status`, `turn_section_off`, `turn_section_on` and
      `use_config` has a `name`.

## 2. Section ids, names and duplicate check

- [ ] 2.1 Add helpers in a new `utils/sections.py` for the formats of
  [decision 7](design.md#7-save_config-changes-ids-and-names-in-the-saved-file-only):
  `build_section_id`, `is_generated_section_id` and `build_section_name`.
  The suffix of a generated id is its last part, `XXXXXX`: `a1b2c3` in `scrpi_night_section_a1b2c3`.
  `build_section_id` takes a configuration name and an optional suffix.
  Without a suffix, it takes one from a UUID (`uuid4().hex[:6]`).
  - Verify with:
    - A test in `test/utils/test_sections.py` covers the cases below.
    - With `uuid4` mocked to start with `a1b2c3`, the id built for `night` is `scrpi_night_section_a1b2c3`.
    - `scrpi_night_section_a1b2c3` is recognized as generated, and `shelf` is not.
    - The suffixes `a1b2c` (too short), `a1b2c3d` (too long), `A1B2C3` and `a1b2cz` are not recognized.
    - `scrpi_my_night-2_section_a1b2c3` is recognized, as configuration names can have `_` and `-`.
    - The name for `scrpi_night_section_a1b2c3` is `Section a1b2c3 from SC RPi night configuration`.
    - The name for `shelf` is `Section shelf from SC RPi night configuration`.
- [ ] 2.2 Add `SECTION_ALREADY_EXISTS` to `ErrorCode`, and add the duplicate id check and a `name` argument to
  `HardwareController.new_section`, as in
  [decision 3](design.md#3-the-duplicate-check-lives-in-hardwarecontrollernew_section).
  - Verify with:
    - A test in `test/controllers/hardware_controller/test_creating_sections.py` covers the next three cases.
    - Creating a second section with the id `shelf`, on free leds, raises 409 `SECTION_ALREADY_EXISTS`.
    - After that error, there is only the first `shelf` section, with its original range and color.
    - A section created with the `name` `Shelf` has that name when read back.
    - The existing tests in `test/controllers/` pass.

## 3. `add_section` command

- [ ] 3.1 Create the `commands/add_section/` package with `AddSectionArgs`, including the type checks of
  [decision 1](design.md#1-arguments-are-checked-in-two-places).
  - Verify with:
    - A test in `test/commands/test_add_section_cmd.py`: omitted `color` is white, omitted `name` and `section_id`
      are accepted.
    - A test: a command without `start` or without `end` fails to build.
    - A test: a string, boolean or `null` for `start`, `end` or a color component fails to build.
    - A test: a `name` or `section_id` that is not text, including `null`, fails to build.
- [ ] 3.2 Add the `AddSection` command with `validate()` and `run()`, import it in `commands/__init__.py`, and add
  `build_add_section_result` to `utils/commands/results.py`,
  building the missing id and name with the helpers of task 2.1.
  The command builds the id again while a running section uses it
  (decisions [2](design.md#2-the-command-generates-the-id-and-the-name),
  [4](design.md#4-state-changes-after-all-checks-and-the-strip-renders-last) and
  [5](design.md#5-messages-and-results-reuse-the-existing-helpers)).
  - Verify with:
    - A test: with all arguments, the section has that id, range, color and name, and is on.
    - A test: a generated id and name use the active configuration name, also after `use_config`.
    - A test: if the first generated id is already in use, the new section gets another one (`uuid4` mocked).
    - A test: a given `section_id` without `name` produces `Section <id> from SC RPi <name> configuration`.
    - A test: the result has status 202, the `status` fields and `section_id`, and comes first in the dict.
    - A test: discovery, `online` and state (ON, color, default brightness) follow the result, in that order.
    - A test: the leds from `start` to `end` show the color and all other leds are unchanged.
    - A test: no file in `config/` is created, modified or deleted.
    - `test_result_ignores_initial_config` passes, as required by `CLAUDE.md`.
- [ ] 3.3 Cover rejected commands with tests, one case per row of the
  [error table](specs/add-section/spec.md#requirement-invalid-sections-are-rejected).
  - Verify with:
    - Each case gives the `status` and code of its row.
    - A command without `command_args` gives 400 `BAD_REQUEST`, not 500.
    - A `section_id` of 85 characters is accepted and one of 86 is rejected.
    - After each rejected command the sections and the strip are unchanged and nothing is rendered.
    - A test in `test/other/test_worker.py`: a wrong argument type publishes only an error result with
      `BAD_REQUEST`.
- [ ] 3.4 Cover the new section's behavior with other commands.
  - Verify with:
    - A test: a Home Assistant `OFF` command on the new section's topic turns it off.
    - A test: `reset` removes the added section and publishes `offline` for it.
    - A test: the `help` result lists `add_section`.
- [ ] 3.5 Document `add_section` in `doc/commands.md` and `doc/homeassistant.md`, and add it to the command list in
  `CLAUDE.md`.
  - Check that:
    - `doc/commands.md` states the arguments, their defaults, the id and name formats and an example result that
      matches the real output.
    - The error table has `SECTION_ALREADY_EXISTS` and names `add_section` under `INVALID_COLOR`.
    - The error table's `SECTION_OVERLAPPING` and `BAD_REQUEST` descriptions cover `add_section`.
    - The text states that the section is lost on `reset` or restart unless saved.
    - The text states that an unsaved section's entity still looks available after a restart.
    - `doc/homeassistant.md` states that `add_section` publishes discovery, `online` and state.

## 4. `save_config` ids and names

- [ ] 4.1 Change `SaveConfig.run` to set new ids and names in a copy of the running configuration, as in
  [decision 7](design.md#7-save_config-changes-ids-and-names-in-the-saved-file-only), and replace
  `test_ids_and_names_kept`.
  For each id that `is_generated_section_id` recognizes, `build_section_id` builds the new one with the same suffix.
  If another saved section has that id, `build_section_id` is called without a suffix until the id is free.
  Ids that are not generated, such as `shelf`, are saved unchanged.
  `build_section_name` builds a new name for every section, whether its id is generated or not.
  - Verify with:
    - A test in `test/commands/test_save_config_cmd.py`: other ids are kept and all names are generated.
    - A test: `scrpi_default_section_a1b2c3` is saved as `scrpi_party_section_a1b2c3`.
    - A test: a section already named after the target keeps its id and the colliding one gets a new suffix.
    - A test: two generated ids with the same suffix and different configuration names are saved as different ids.
    - A test: saving twice under the same name keeps the ids.
    - A test: running ids and names are unchanged and only the SC RPi result is published.
    - A test: an invalid `name` still gives `INVALID_CONFIG_NAME` and writes no file.
    - A test: a section added by `add_section` is restored by `use_config` after `save_config`.
- [ ] 4.2 Update the `save_config` section of `doc/commands.md`, and `doc/configurations.md` if it describes saved
  content.
  - Check that:
    - The text no longer says that sections keep their names.
    - The text states when ids change, with the `party` example.
    - The text states that saving does not change the running ids, names or Home Assistant.
    - The text states that the new ids and names take effect only when the saved file is loaded.
    - The text states that loading a file with renamed ids creates new Home Assistant entities, marks the old ones
      unavailable and requires updating automations and clients.
    - The example result shows a generated name.

## 5. Integration checks

- [ ] 5.1 Run the full checks.
  - Verify with:
    - `python -m unittest discover` passes.
    - `ruff check .` reports no new findings compared with `master`.
    - `openspec validate add-section` passes.
