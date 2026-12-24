# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this project is

SC RPi controls a WS2812B LED strip attached to a Raspberry Pi. It runs as an MQTT
client/server: it receives JSON commands over MQTT (either directly, via SC RPi's own
topic, or translated from Home Assistant light entity commands) and drives the strip
hardware in response.

## Commands

```bash
# Install dependencies
uv sync --group dev          # development (uses mocked GPIO/ws281x libs from /lib)
uv sync --group rpi          # on an actual Raspberry Pi (real hardware libs)

# Run the app
source .venv/bin/activate
python -m sc_rpi.main

# Lint
ruff check .
ruff check file.py --fix

# Tests (must be run from repo root; uses test/fixtures/config_test.yaml)
python -m unittest discover
python -m unittest test.commands.test_turn_section_on_cmd   # single module
python -m unittest test.commands.test_turn_section_on_cmd.TestTurnSectionOnCmd.test_x  # single test
```

On non-Raspberry-Pi systems (e.g. macOS dev), `rpi-ws281x` and `RPi.GPIO` are unavailable;
the `dev` dependency group substitutes editable mock packages from `lib/rpi-ws281x-mock`
and `lib/rpi-gpio-mock` instead, so the whole app runs and tests pass without real hardware.

## Architecture

### Command pattern + dynamic discriminated dispatch

Every API operation (`turn_section_on`, `turn_section_off`, `edit_section`, `get_config`,
`help`, `reset`, `status`, `version`) lives in its own subpackage under
`src/sc_rpi/commands/<name>/` with a `command.py` (the `Command` subclass) and usually an
`args.py` (its typed argument dataclass). All commands subclass `Command`
(`src/sc_rpi/commands/base.py`), a mashumaro `DataClassJSONMixin` dataclass that uses a
**Discriminator on the `command_name` field** to deserialize incoming JSON directly into
the right concrete subclass — there is no manual if/elif dispatch on command name.

Key rules when adding or touching a command (see the docstring in `commands/base.py` for
the full list):
- The subclass must set `command_name` to the snake_case command name (this is the
  discriminator value), and must be imported somewhere so mashumaro registers it.
- Build instances via `Command.from_dict_wrapper(data, config, hw_controller)`, never
  `from_dict`/`to_dict` directly — those would miss/leak the private `_config` and
  `_hw_controller` attributes.
- `run()` returns a `CommandResult`:
  - It is a dict mapping **MQTT topic name -> payload** (the payload may be a
    `DataClassJSONMixin` or a raw string).
  - The caller (`Worker`) publishes one message per topic in the dict.
  - Each kind of topic carries a different payload:
    - SC RPi result topic: the command's status result (`status`, `command_name`,
      `payload`), intended for SC RPi users.
    - Home Assistant topics: only HA-format messages (such as state), never the SC RPi
      result.
- Results must be built from `hw_controller` (`list_sections()` or
  `get_current_config()`), never from `config.strip.sections`: `config` is the initial
  configuration and does not reflect live changes.
- Rendering the physical strip (`hw_controller.render()`) must be the last call in `run()`
  so nothing is pushed to the hardware before validation/logic has had a chance to raise.
- Keep `Command` subclasses stateless beyond their dataclass fields. Do not cache or
  mutate values on `self` inside `run()`/`validate()` — `_config` and `_hw_controller`
  are shared across threads.
- Commands never touch MQTT directly — that's the `Worker`'s job. All hardware state
  (sections: start/end LED range, color, on/off) is owned by `SectionsController`
  (`controllers/sections_controller.py`); `HardwareController` wraps it plus the actual
  strip-rendering calls.

### Request flow

1. `main.py` loads config, wires up a Paho MQTT `Client`, and starts a `Worker` thread.
2. `paho/callbacks.py` handles `on_connect`/`on_message` and pushes incoming MQTT messages
   onto the `Worker`'s internal queue (`worker.put_message`).
3. `Worker.run()` (single dedicated thread, `src/sc_rpi/worker.py`) pulls messages off the
   queue, decides whether the topic matches an HA command topic or the SC RPi command
   topic (`utils/topics.py`), parses the JSON into a `Command` (via HA mapping or
   directly), calls `validate()` then `run()`, and publishes each topic/payload pair from
   the result. Exceptions (including `ApiError`) are caught and translated into an error
   result published to the SC RPi result topic via `utils/mappings.map_exception`.

### Config and models

`Config` and friends (`src/sc_rpi/config/`) are mashumaro dataclasses loaded from YAML
(`config/default.yaml` for normal use, `test/fixtures/config_test.yaml` for tests) via
`utils/config/main.load_configurations`. `config/` is git-ignored (it holds MQTT
credentials) except `config/default.example.yaml`: on a fresh clone run
`cp config/default.example.yaml config/default.yaml`. Home Assistant wire-format types
(`HACommand`, `HAState`, `HAMQTTDiscoveryMessage`) live under `models/homeassistant/` and
are kept separate from SC RPi's own command/result models (`commands/results.py`,
`models/section_internal_representation.py`).

### Logging

The project is mid-migration from the standard `logging` module to `structlog` (see the
TODOs in `main.py`/`worker.py`) — new code in `main.py` and anything touching logging
should prefer `structlog.get_logger(__name__)`, but most existing modules still use
`logging.getLogger(__name__)`.

## Code conventions

### Code

- Class members are ordered: `__init__`, then public methods, then private methods
  (`_name`) at the end. Within each group, methods are sorted alphabetically. A comment
  placed directly above a method stays with it when sorting.
- Module-level private helpers (`_name`) go above the class that uses them, as in
  `worker.py` and `controllers/hardware_controller.py`.
- Keep instance state private: store it in `_name` attributes and read it through
  `get_<name>()` methods. Only the fields of dataclasses that are
  plain data (`Command` subclasses, config models, results) are public.

### Tests

- The same member ordering applies to test classes: `setUp`/`tearDown` first, then the
  `test_*` methods, then private helper methods (`_name`) at the end, each group sorted
  alphabetically. Helper methods that are not tests start with an underscore.
- `test/` mirrors `src/sc_rpi/` (`commands/`, `config/`, `controllers/`, `utils/`), with
  `test_*.py` files (`test_<name>_cmd.py` for commands). Tests that do not belong to a
  single source package (they cross several, or cover a top-level module such as
  `worker.py`) go in `test/other/`. 

Shared test bases live at the root of `test/` and are not collected as tests:

  - `command_test.py` (`CommandTest`): loads `test/fixtures/config_test.yaml` and builds a fresh
    `HardwareController` for every test (so a test can change it freely); use it for
    commands that do not touch `config/`.
  - `config_dir_test.py` (`ConfigDirTest`): extends `CommandTest` and runs each test in a
    temporary working directory with an empty `config/`; use it for anything that reads
    or writes saved configs, so tests never touch the real `config/`.
  - `hardware_controller_test.py` (`HardwareControllerTest`): builds a fresh
    `HardwareController` without sections for every test; use it for tests of the
    controller itself (`test/controllers/`).
- Every command whose result shows the running sections needs a
  `test_result_ignores_initial_config` test in its own `test_<name>_cmd.py` (not
  `get_config`, which only reads saved files):
  - Call `CommandTest.tamper_initial_config()` first. It replaces the values of every
    section in the initial configuration (`hw_controller._config`) and checks that the
    replaced values differ from the live ones.
  - Change section A, so the live state differs from the initial configuration: the
    command under test does it if it changes sections, otherwise an earlier command
    does, such as `edit_section`.
  - Run the command.
  - Check that the result shows the change for A, and with
    `assert_other_sections_unchanged` that every section the test did not change (B)
    shows the same values as `hw_controller`, never the replaced ones.

### Documentation

- Use the terminology defined in [doc/glossary.md](doc/glossary.md) in code, docs and
  specs.
- In docs and OpenSpec artifacts, keep lines to 120 characters or fewer. Split a longer line into
  sub-points when it lists several items or conditions; otherwise wrap it.
- Every new file under `doc/` must be linked from the [Documentation](README.md#documentation) section of `README.md` (a bullet, in alphabetical order,
  in the format ``- [`doc/<name>.md`](doc/<name>.md): <short description>``).
- In any markdown file (docs, specs, OpenSpec `tasks.md`, `design.md`), do not refer to
  another part of the project in plain text ("decision 4", "see Risks"):
  link to the exact part with a relative path and heading anchor, for example
  `[decision 4](design.md#4-apply-a-config-in-two-steps-prepare_config-then-apply_prepared)`.
  Build the anchor from the heading: lowercase, spaces to hyphens, punctuation removed
  (backticks, colons, commas, slashes; underscores stay).

## GitHub issues

When updating an "In Progress" issue that tracks an OpenSpec change (not other issues), use this format:

```markdown
Title: OpenSpec <change-name> change

OpenSpec change in `openspec/changes/<change-name>/` (branch `<branch>`).

**Last change** (<YYYY-MM-DD>, commit <hash>): <what was done, briefly>.

**Next:** <what to do> (`<command>`).
```

## Documentation map

The list of docs lives only in the [Documentation](README.md#documentation) section of `README.md`; see it for every file under `doc/`.
