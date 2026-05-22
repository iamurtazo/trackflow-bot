# PiCar-4WD

A 4-wheel-drive robot car for Raspberry Pi by SunFounder. Features web-based remote control, obstacle avoidance, line tracking, object following, and keyboard control.

---

## Table of Contents

- [Hardware Requirements](#hardware-requirements)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Web Control Interface](#web-control-interface)
- [Autonomous Modes](#autonomous-modes)
- [CLI Commands](#cli-commands)
- [Python API](#python-api)
- [Configuration](#configuration)
- [Hardware Pin Mapping](#hardware-pin-mapping)
- [Project Structure](#project-structure)
- [Troubleshooting](#troubleshooting)

---

## Hardware Requirements

- **Raspberry Pi** (any model with GPIO, I2C, SPI)
- **SunFounder PiCar-4WD kit** (or equivalent: 4 DC motors, servo, HC-SR04 ultrasonic sensor, 3-channel grayscale sensor, PCA9685-like PWM driver, battery)
- **MicroSD card** with Raspberry Pi OS (or Raspbian)
- **I2C enabled** on the Raspberry Pi
- Power supply / batteries for the car

---

## Installation

Run the installer on your Raspberry Pi:

```bash
sudo python3 setup.py install
```

What it does:
1. Updates apt and installs system deps: `python3-pip`, `sysstat`, `i2c-tools`
2. Installs Python packages: `gpiozero`, `smbus2`, `websockets`
3. Enables I2C and SPI via `raspi-config`
4. Creates `~/.picar-4wd/config` with default settings
5. Copies init script to `/etc/init.d/picar-4wd-web-example`
6. Prompts to reboot

> **All commands require `sudo`** because of GPIO/I2C hardware access.
>
> Pass `--no-dep` to skip dependency installation:
> ```bash
> sudo python3 setup.py install --no-dep
> ```

### Manual Dependency Install

If you prefer to install manually:

```bash
sudo apt-get update
sudo apt-get install -y python3-pip sysstat i2c-tools
sudo pip3 install gpiozero smbus2 websockets
sudo raspi-config nonint do_i2c 0
sudo raspi-config nonint do_spi 0
```

---

## Quick Start

### 1. Drive Forward

```bash
sudo python3 examples/move_forward.py
```

### 2. Keyboard Control (WASD)

```bash
sudo python3 examples/keyboard_control.py
```

| Key | Action |
|-----|--------|
| `W` | Forward |
| `A` | Turn left |
| `S` | Backward |
| `D` | Turn right |
| `6` | Increase speed (+10) |
| `4` | Decrease speed (-10) |
| `Q` | Quit |

### 3. Obstacle Avoidance

```bash
sudo python3 examples/obstacle_avoidance.py
```

### 4. Line Tracking

Place the car on a track (dark line on light surface), then:

```bash
sudo python3 examples/track_line.py
```

### 5. Object Following

```bash
sudo python3 examples/follow.py
```

---

## Web Control Interface

The web UI gives you a browser-based dashboard with manual driving, autonomous toggles, and real-time sensor data.

### Start

```bash
sudo python3 examples/web/start.py
```

This launches:
- **HTTP server** on port 80 (serves the web UI)
- **WebSocket server** on port 8765 (receives commands)
- **WebSocket server** on port 8766 (sends sensor data)

Open `http://<raspberry-pi-ip>` in any browser.

### Start via CLI (after install)

```bash
sudo picar-4wd web-example
```

### Enable on Boot

```bash
sudo picar-4wd web-example enable    # start web UI on boot
sudo picar-4wd web-example disable   # remove from boot
```

### Run as a Service

```bash
sudo service picar-4wd-web-example start
sudo service picar-4wd-web-example stop
```

---

## Autonomous Modes

### Obstacle Avoidance

The car sweeps the ultrasonic servo (180 range), scans for obstacles within 35cm, and steers away.

```python
import picar_4wd as fc

speed = 30
while True:
    scan_list = fc.scan_step(35)
    if not scan_list:
        continue
    tmp = scan_list[3:7]
    if tmp != [2,2,2,2]:
        fc.turn_right(speed)
    else:
        fc.forward(speed)
```

### Line Tracking

Uses the 3-channel grayscale sensor. When the center sensor detects the line (value <= ref), it drives straight. When left/right sensors detect the line, it turns accordingly.

```python
gs_list = fc.get_grayscale_list()
if fc.get_line_status(400, gs_list) == 0:
    fc.forward(20)
elif fc.get_line_status(400, gs_list) == -1:
    fc.turn_left(20)
elif fc.get_line_status(400, gs_list) == 1:
    fc.turn_right(20)
```

### Object Following

Scans for the nearest object and follows it. If the object is directly ahead, it moves forward; if to the side, it turns; if too close, it reverses.

---

## CLI Commands

After installation, the `picar-4wd` command is available:

```bash
picar-4wd soft-reset           # Reset the HAT
picar-4wd power-read           # Read battery voltage
picar-4wd web-example          # Start web control interface
picar-4wd web-example enable   # Enable web UI on boot
picar-4wd web-example disable  # Disable web UI on boot
picar-4wd test motor           # Spin all motors at 50%
picar-4wd test servo           # Test servo position
picar-4wd test grayscale       # Read grayscale sensor values
```

---

## Python API

Import the library:

```python
import picar_4wd as fc
```

### Motors

```python
fc.forward(power)        # All 4 motors forward (0-100)
fc.backward(power)       # All 4 motors backward
fc.turn_left(power)      # Pivot left
fc.turn_right(power)     # Pivot right
fc.stop()                # Stop all motors
fc.set_motor_power(motor_id, power)  # Individual motor (1-4)
```

Motor IDs: 1=left_front, 2=right_front, 3=left_rear, 4=right_rear

Power mapping: 0-100 internally mapped to 50-100% PWM duty cycle. Negative values reverse direction.

### Ultrasonic Sensor

```python
fc.get_distance_at(angle)   # Get distance (cm) at given servo angle (-90 to 90)
fc.get_status_at(angle, ref1=35, ref2=10)  # 2=clear, 1=warning, 0=blocked
fc.scan_step(ref)            # Sweep servo, return status list
```

Returns `-1` on echo timeout, `-2` on echo high timeout.

### Grayscale Sensor

```python
fc.get_grayscale_list()      # Returns [left, center, right] ADC values
fc.get_line_status(ref, gs_list)  # -1=left, 0=center, 1=right
fc.is_on_edge(ref, gs_list)       # True if any sensor is on the line
```

### Servo

```python
fc.servo.set_angle(angle)    # Set servo angle (-90 to 90)
```

### Speed

```python
fc.start_speed_thread()      # Start encoder measurement threads
fc.speed_val()               # Get average speed (mm/s) of rear wheels
```

---

## Configuration

Configuration is stored in `~/.picar-4wd/config`:

```ini
left_front_reverse = False
right_front_reverse = False
left_rear_reverse = False
right_rear_reverse = False
ultrasonic_servo_offset = 0
```

Set a motor to `True` if it spins the wrong direction. Adjust `ultrasonic_servo_offset` if the servo's center is misaligned.

Edit the file directly or use the `FileDB` class:

```python
from picar_4wd.filedb import FileDB
db = FileDB()
db.set('left_front_reverse', True)
value = db.get('left_front_reverse', default_value=False)
```

---

## Hardware Pin Mapping

### GPIO Pins (BCM numbering)

| Label | BCM GPIO |
|-------|----------|
| D0    | 17       |
| D1    | 18       |
| D2    | 27       |
| D3    | 22       |
| D4    | 23       |
| D5    | 24       |
| D6    | 25       |
| D7    | 4        |
| D8    | 5        |
| D9    | 6        |
| D10   | 12       |
| D11   | 13       |
| D12   | 19       |
| D13   | 16       |
| D14   | 26       |
| D15   | 20       |
| D16   | 21       |

### Motor Connections

| Motor       | PWM Channel | Dir Pin |
|-------------|-------------|---------|
| Left Front  | P13         | D4      |
| Right Front | P12         | D5      |
| Left Rear   | P8          | D11     |
| Right Rear  | P9          | D15     |

### Speed Sensor (Encoders)

| Wheel      | GPIO Pin |
|------------|----------|
| Left Rear  | 25       |
| Right Rear | 4        |

### Sensors

| Component      | Connection       |
|----------------|------------------|
| Ultrasonic Trig| D8 (GPIO 5)      |
| Ultrasonic Echo| D9 (GPIO 6)      |
| Servo          | PWM P0           |
| Grayscale L    | ADC A5           |
| Grayscale C    | ADC A6           |
| Grayscale R    | ADC A7           |
| Battery Voltage| ADC A4           |
| Soft Reset     | D16 (GPIO 21)    |

### I2C

- Address `0x14` (falls back to `0x15`) for PWM and ADC
- Custom SunFounder HAT controller

---

## Project Structure

```
picar-4wd/
├── setup.py                      # Installer (run as root)
├── setup.cfg                     # Wheel config
├── README.md                     # This file
├── DESCRIPTION.rst               # Package description
├── data/config                   # Default hardware config
├── bin/picar-4wd-web-example     # SysV init script
├── picar_4wd/                    # Python driver library
│   ├── __init__.py               # Hardware init + high-level API
│   ├── pin.py                    # GPIO pin abstraction (RPi.GPIO)
│   ├── pwm.py                    # PWM via I2C (PCA9685-like)
│   ├── i2c.py                    # I2C communication layer
│   ├── adc.py                    # ADC read via I2C
│   ├── motor.py                  # DC motor control
│   ├── servo.py                  # Servo control
│   ├── ultrasonic.py             # HC-SR04 driver
│   ├── speed.py                  # Encoder speed measurement
│   ├── filedb.py                 # File-based config storage
│   ├── utils.py                  # Utilities + CLI main
│   └── version.py                # Version string
└── examples/
    ├── move_forward.py           # Simple forward drive
    ├── keyboard_control.py       # WASD keyboard control
    ├── obstacle_avoidance.py     # Autonomous obstacle avoidance
    ├── track_line.py             # Line following
    ├── follow.py                 # Object following
    └── web/                      # Web control interface
        ├── start.py              # Entry point
        ├── server/
        │   ├── web_server.py     # WebSocket server
        │   └── remote_control.py # Command mapping
        └── client/
            ├── index.html        # Web UI
            ├── css/
            ├── js/
            └── image/
```

---

## Troubleshooting

### I2C errors / "No module named smbus2"

Install dependencies:
```bash
sudo pip3 install smbus2
```

### Motors spin backwards

Edit `~/.picar-4wd/config` and set the offending motor to `True`:
```ini
left_front_reverse = True
```

### "Address already in use"

Another process is on port 80. Kill it:
```bash
sudo kill $(ps aux | grep 'http.server' | awk '{ print $2 }')
```

### Servo angle is off

Adjust the offset in `~/.picar-4wd/config`:
```ini
ultrasonic_servo_offset = 5
```

### "RPi.GPIO not found"

Run on a Raspberry Pi. This library is Pi-specific and won't work on a regular PC.

### Battery voltage reading is low

The ADC reads battery voltage divider. Fully charged batteries should read ~8.4V (2-cell LiPo). Check connections if reading is 0.

### Web UI not loading

- Make sure you're on the same network as the Pi
- Verify the HTTP server is running: `ps aux | grep http.server`
- Check the IP printed at startup, or find it with `hostname -I`

---

## License

GNU General Public License v2. See `LICENSE` for details.

## Contact

SunFounder - service@sunfounder.com - support@sunfounder.com
