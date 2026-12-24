# Development

## Development dependencies

To install the project and its development dependencies (`dev` group) run :

```bash
uv sync
```

The [rpi-ws281x](http://github.com/richardghirst/rpi_ws281x) which is the library used to control the strip, only works on the Raspberry which means its necessary to mock its method sin order to be run on any other system like macOS. So for this reason this project it's provided with a [mocked implementation](../lib/rpi-ws281x/) of this library, this is an example of some mocked libraries used in SC RPi. **Mocked libraries are located in the [`/lib`](/lib) folder.**

## OpenSpec

**To use [OpenSpec](https://github.com/Fission-AI/OpenSpec/) install `@fission-ai/openspec@latest` globally with `npm` :**

```bash
npm install -g @fission-ai/openspec@latest
```

**To install the OpenSpec skills in `.claude` directory :**

```bash
openspec init
```

For more information about how to install OpenSpec refer to the [Quick Start](https://github.com/Fission-AI/openspec#quick-start) of the official documentation.

**To update OpenSpec skills :**

Update the `@fission-ai/openspec` module :

```bash
npm install -g @fission-ai/openspec@latest
```

And then refresh the generated skills :

```bash
openspec update
```

To know which OpenSpec command to run in Claude Code (e.g. `/opsx:continue`) at each stage of a change, see the [Workflow at a Glance](https://github.com/Fission-AI/OpenSpec/blob/main/docs/workflows.md#workflow-at-a-glance) section of OpenSpec's `workflows.md`.


## MCP servers

[`.mcp.json`](../.mcp.json) configures the MCP servers used by Claude Code. It is shared, so it must not contain
secrets: set them as environment variables in your shell profile (e.g. `~/.zshrc`). Then start `claude`, approve the
servers and check them with `/mcp`.

### GitHub

Gives access to issues and projects. Create a
[personal access token (classic)](https://github.com/settings/tokens) with the `repo` and `project` scopes
(fine-grained tokens cannot access projects owned by a user account), set an expiration date, and export it:

```bash
export GITHUB_SCRPI_MCP_ACCESS_TOKEN="<your token>"
```

## Ruff

**To check linting rules in the current folder**

```bash
ruff check .
```

**To check and fix rules in a file**

```bash
ruff check file.py --fix
```

**To format code**

```bash
ruff format .
```

The order matters: run `ruff check --fix` before `ruff format`, as the [pre-commit hook](#pre-commit-hook) does. The rule `COM812` (trailing commas) makes `ruff check --fix` add trailing commas, and then `ruff format` explodes the brackets that have them, one item per line.

## Pre-commit hook

A [pre-commit](https://pre-commit.com/) hook, configured in [`.pre-commit-config.yaml`](../.pre-commit-config.yaml), runs `ruff check --fix` and then `ruff format` on the staged files. If a file does not meet the Ruff rules, or the hooks modify it, the commit is aborted: review the changes, stage them again (`git add`) and commit again.

The `rev` of the hook in `.pre-commit-config.yaml` must match the `ruff` version pinned in [`pyproject.toml`](../pyproject.toml).

## Code conventions

Some conventions, such as the order of the members of a class, are not enforced by Ruff. They are described in the [Code conventions](../CLAUDE.md#code-conventions) section of [`CLAUDE.md`](../CLAUDE.md).

## Visual Code

### Running Python applications with Visual Code

In order to run the application as a Python module :

1. Create the `launch.json` configuration file into `.vscode/`:

    ```json
    {
     "version": "0.2.0",
      "configurations": [
        {
          "name": "Run",
          "type": "debugpy",
          "request": "launch",
          "module": "sc_rpi.main"
        }
      ]
    }
    ```

2. Create the `settings.json` configuration file into `.vscode/`:

    ```json
    {
      "python.analysis.extraPaths": ["src"]
    }
    ```

## Links

- [A Beginner’s Guide to MQTT: Understanding MQTT, Mosquitto Broker, and Paho Python MQTT Client](https://medium.com/@potekh.anastasia/a-beginners-guide-to-mqtt-understanding-mqtt-mosquitto-broker-and-paho-python-mqtt-client-990822274923)
- [Mashumaro](https://pypi.org/project/mashumaro/)
- [Paho PyPI website](https://pypi.org/project/paho-mqtt/)
- [Paho documentation](https://eclipse.dev/paho/files/paho.mqtt.python/html/client.html)
- [Python virtual environments](virtual_environments.md)
- [uv package manager official site](https://docs.astral.sh)


