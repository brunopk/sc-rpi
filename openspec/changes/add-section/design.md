# Design

## Context

See [the proposal](proposal.md#why) for motivation, and the specs for requirements:

- [`add-section`](specs/add-section/spec.md#added-requirements).
- [`status`](specs/status/spec.md#modified-requirements).

Current state that shapes the approach:

- `SectionsController.new_section` checks the range and overlaps, but not duplicate ids.
- `SectionsController` also uses `new_section` to build sections from a config.
- `HardwareController.new_section` takes no name. It always creates the section on.
- The worker turns any error raised while parsing a command into `BAD_REQUEST`.
- Mashumaro converts argument types: `"10"` becomes `10`, and `null` becomes the name `"None"`.
- `build_ha_refresh_messages` already builds discovery, availability and state, in the required order.
- Result sections have no `name` field.

## Goals / Non-Goals

**Goals:**
- A rejected command changes nothing.
- Existing helpers build the Home Assistant messages and the status payload.

**Non-Goals:**
- Removing or renaming sections.
- Validating the ids and names of sections that come from a config file.

## Decisions

### 1. Arguments are checked in two places

A new `commands/add_section/` package holds the command, its arguments and its result.

- While parsing, `AddSectionArgs` rejects wrong JSON types, before Mashumaro converts them.
  - A `__pre_deserialize__` hook reads the raw values.
  - A boolean is not accepted as a number.
- `validate()` checks the values: blank `name`, `section_id` characters and color range.
  - An `ApiError` raised here keeps its code, such as `INVALID_COLOR`.

Alternative: check the color in `__post_init__`, as `edit_section` does. Rejected: the worker would report
`BAD_REQUEST` instead of `INVALID_COLOR`.

### 2. The command generates the id

Without a `section_id`, the command builds one as the spec describes, from `uuid4().hex[:6]`.
It generates again while a running section has that id.

Alternative: generate it in `SectionsController`. Rejected: the controller stores sections, and needs no id format.

### 3. The duplicate check lives in `HardwareController.new_section`

It raises `SECTION_ALREADY_EXISTS`, a new `ErrorCode`, before the section is inserted.
The method also gains a `name` argument.

Alternative: check inside `SectionsController.new_section`. Rejected: it would also change how config files load.

### 4. State changes after all checks, and the strip renders last

The range and overlap checks already run before the insertion, so a rejected command leaves no partial state.
The command then builds the result and messages, and calls `render()`.

Alternative: `prepare_config` and `apply_prepared`, as `use_config` does. Rejected: it rebuilds every section
to add one.

### 5. Messages and results reuse the existing helpers

- The SC RPi result comes first in the returned dict.
- `build_ha_refresh_messages([], [new_section], brightness)` supplies the Home Assistant messages.
- The result payload extends `StatusResultPayload` with `section_id`.

### 6. `name` is added to the shared result section

`commands/results.Section` gains `name`, and `map_section_list` fills it.
Every command that lists sections then returns it.

Alternative: return `name` only from `add_section`. Rejected: clients would get two shapes of section.

## Risks / Trade-offs

- [An unsaved section keeps its retained Home Assistant messages after a restart]
  → Accepted. The entity looks available, but its commands fail with `SECTION_NOT_FOUND`.
- [`render()` fails after the section was added]
  → Accepted, as in `edit_section`. The section stays, and no messages are published.
- [A client reads result sections with a fixed set of fields]
  → The change only adds a field. Document it in `doc/commands.md`.
