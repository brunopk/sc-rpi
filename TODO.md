# TODO

- Check why the application seems to hang up after catching an exception when receiving a command (try sending two commands one after the other).
- The startup test only checks the topics published; also check the state payloads (on/off, color, brightness) match each section.
- Test `save_config`, `use_config` and `reset`.
- Test forcing an error and verify this error is not raised: `mashumaro.exceptions.UnresolvedTypeReferenceError: Class Error has unresolved type reference ErrorCode in some of its fields`.
- CONTINUE the `add-section` change: create design and tasks artifacts (`/opsx:continue add-section`). Consider setting new section ids when using save_config (republishing sections and using the configuration's name as prefix for ids).
