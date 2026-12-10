# TODO

- Check why the application seems to hang up after catching an exception when receiving a command (try sending two commands one after the other).
- The startup test only checks the topics published; also check the state payloads (on/off, color, brightness) match each section.
- Test `save_config`, `use_config` and `reset`.
- Test forcing an error and verify this error is not raised: `mashumaro.exceptions.UnresolvedTypeReferenceError: Class Error has unresolved type reference ErrorCode in some of its fields`.
- CONTINUE the `add-section` change: create the specs, design and tasks artifacts (`/opsx:continue add-section`). Open points for `design.md`: how the result returns the generated id, UUID format in Home Assistant topics, default for `name`.
