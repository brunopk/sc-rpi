# MQTT

## Mosquitto broker

SC RPi connects to an MQTT broker as a client. The broker used in this project is [Eclipse Mosquitto](https://mosquitto.org/).

### Installation

There are two ways to install it:

1. [Through Home Assistant](#option-1-home-assistant-app)
2. [Manually with `apt`](#option-2-manual-installation-with-apt), on another PC, a virtual machine or an LXC container

#### Option 1: Home Assistant app

Install Mosquitto as a Home Assistant app. See [Mosquitto broker](homeassistant.md#mosquitto-broker) for the installation and configuration steps. The rest of this document applies only to the manual installation.

#### Option 2: Manual installation with `apt`

Use this option if you do not run Home Assistant, or if you prefer to run the broker on a separate machine (Debian or Ubuntu based). A minimal LXC container (1 vCPU, 256 MB RAM, 4 GB disk) is enough.

1. Install Mosquitto and its command-line clients:

   ```bash
   sudo apt update
   sudo apt install mosquitto mosquitto-clients
   ```
2. Enable and start the service:

   ```bash
   sudo systemctl enable --now mosquitto
   ```

### Configuration

1. Create the file `/etc/mosquitto/conf.d/default.conf`:

   ```conf
   # `listener <port> <address>`: 1883 is the default MQTT port (without TLS)
   # and 0.0.0.0 means all network interfaces
   listener 1883 0.0.0.0

   allow_anonymous false
   password_file /etc/mosquitto/passwd

   persistence true
   persistence_location /var/lib/mosquitto/

   log_dest syslog
   ```
2. Create the first user. `-c` creates the password file (and overwrites it if it already exists), so use it only for the first user:

   ```bash
   sudo mosquitto_passwd -c /etc/mosquitto/passwd <username>
   ```
3. Add more users without `-c` (use a different user for each client: SC RPi, Home Assistant, MQTT Explorer):

   ```bash
   sudo mosquitto_passwd /etc/mosquitto/passwd <another username>
   ```
4. Let the broker read the password file:

   ```bash
   sudo chown root:mosquitto /etc/mosquitto/passwd
   sudo chmod 640 /etc/mosquitto/passwd
   ```
5. Restart Mosquitto:

   ```bash
   sudo systemctl restart mosquitto
   ```

> Port 1883 is not encrypted. Keep it inside a trusted LAN and never expose it to the internet.

### Troubleshooting

#### Check the service

```bash
sudo systemctl status mosquitto
sudo journalctl -u mosquitto -n 50 --no-pager
```

#### Check the password file permissions

If the service fails to start and the log mentions the password file (for example `Unable to open pwfile`), check that the file exists and that the `mosquitto` group can read it:

```bash
ls -l /etc/mosquitto/passwd
```

The output should look like `-rw-r----- 1 root mosquitto ...`. If not, fix it:

```bash
sudo chown root:mosquitto /etc/mosquitto/passwd
sudo chmod 640 /etc/mosquitto/passwd
```

#### Check the listening port

```bash
sudo ss -lntp | grep 1883
```

The output should show `0.0.0.0:1883`. If it shows `127.0.0.1:1883` only local connections are accepted: check the `listener` line in the [configuration](#configuration).

#### Test the broker locally

Run these commands inside the machine where Mosquitto runs. In one terminal subscribe to all topics:

```bash
mosquitto_sub -h localhost -p 1883 -u <username> -P '<password>' -t '#' -v
```

In another terminal publish a message:

```bash
mosquitto_pub -h localhost -p 1883 -u <username> -P '<password>' -t test/hello -m 'Hello'
```

The subscriber should print `test/hello Hello`.

#### Test the connection from another machine

Replace `<broker ip>` with the IP of the broker:

```bash
telnet <broker ip> 1883
```

- `Connected to ...`: the port is reachable.
- `Connection refused`: nothing listens on that address/port (see [Check the listening port](#check-the-listening-port)).
- `Connection timed out`: a firewall or the network is dropping packets.

#### Check connection attempts

Follow the log while a client connects:

```bash
sudo journalctl -u mosquitto -f
```

- No log entry: the connection does not reach Mosquitto (wrong IP/port, firewall, network).
- `not authorised`: wrong username or password.
- `New client connected`: the connection and the login work.

#### `mosquitto_passwd` fails with `Unable to open file`

Check that `/etc/mosquitto` exists (`sudo mkdir -p /etc/mosquitto`) and run the command with `sudo`.

For more information refer to the [Mosquitto documentation](https://mosquitto.org/documentation/).

## MQTT Explorer

[MQTT Explorer](https://mqtt-explorer.com/) ([GitHub repository](https://github.com/thomasnordquist/MQTT-Explorer)) is a graphical MQTT client to browse topics and publish messages. It is recommended for development and troubleshooting, for example to send [commands](commands.md) to SC RPi and see the results.

### Installation

- **Desktop application** (Windows, macOS, Linux): download the installer from the [official site](https://mqtt-explorer.com/).
- **Docker** (browser version, amd64, arm64 and arm/v7):

  ```bash
  docker run -d \
    -p 3000:3000 \
    -e MQTT_EXPLORER_USERNAME=admin \
    -e MQTT_EXPLORER_PASSWORD=your_secure_password \
    -v mqtt-explorer-data:/app/data \
    ghcr.io/thomasnordquist/mqtt-explorer:latest
  ```

  To start Docker and this container automatically after a reboot, refer to [`docker.md`](docker.md).


