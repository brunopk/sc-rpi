# TODO

- Check why the application seems to hang up after catching an exception when receiving a command (try sending two commands one after the other).
- The startup test only checks the topics published; also check the state payloads (on/off, color, brightness) match each section.
- Test `save_config`, `use_config` and `reset`.
- Test forcing an error and verify this error is not raised: `mashumaro.exceptions.UnresolvedTypeReferenceError: Class Error has unresolved type reference ErrorCode in some of its fields`.
- CONTINUE the `add-section` change: create tasks artifacts (`/opsx:continue add-section`).
- Create the `fix-invalid-color-errors` change (`/opsx:new fix-invalid-color-errors`):
  - `edit_section` and `turn_section_on` report `BAD_REQUEST` for a bad color, not `INVALID_COLOR`. Make
    `_parse_sc_rpi_cmd` keep the code of an `ApiError` wrapped by Mashumaro.
  - `turn_section_on` never checks blue: it validates `(r, g, g)` instead of `(r, g, b)`.
- Reject duplicate section ids in config files: they load today (`SectionsController.new_section` does not check them).
- After a restart, sections that are no longer loaded still look available in Home Assistant (for example after
  `use_config` or `add_section`). At startup, read the retained availability topics and publish `offline` for
  every id that is not a loaded section.
