# Glossary

## Configurations

Terminology for configurations (code, docs and specs):

### Initial configuration

`config/default.yaml`, the `Config` loaded at startup. Do not call it "boot config".

### Running configuration

The live state (`HardwareController.get_current_config()`), which changes with commands.

### Saved configuration

`config/<name>.yaml`.

### Active configuration

The name of the configuration last loaded by `use_config` or a named `reset` (`default`
at startup, in memory only). `reset` without a name reloads it, and `save_config` without
a name saves to it.
