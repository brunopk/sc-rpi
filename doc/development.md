# Development

## Development dependencies

To install development dependencies run `uv` with the `--only-group` argument :

```bash
uv sync --only-group dev 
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

**To know which OpenSpec command to use (e.g. `/opsx:continue`) at each step :**

See the [Workflow at a Glance](https://github.com/Fission-AI/OpenSpec/blob/main/docs/workflows.md#workflow-at-a-glance) section of OpenSpec's `workflows.md`. It shows which command to run in Claude Code at each stage of a change.


## Ruff

**To check linting rules in the current folder**

```bash
ruff check .
```

**To check and fix rules in a file**

```bash
ruff check file.py --fix
```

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


