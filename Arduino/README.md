# Arduino wiring guide for the medicine trays and doors

This guide describes the combined sketch [`Cua_Khay.ino`](Cua_Khay/Cua_Khay.ino), which is the one the web app talks to. The folder also has two single-purpose sketches: [`Khay.ino`](Khay/Khay.ino) for the tray only and [`Cua.ino`](Cua/Cua.ino) for the doors only. In Vietnamese, *khay* means tray and *cửa* means door.

The Arduino controls:

- one stepper motor that rotates the medicine tray, through a `STEP/DIR` driver;
- three DC motors for three doors, through L298N modules;
- six limit switches, one for "open" and one for "closed" on each door.

> Door 3, the medical-supply door, is locked in the current firmware. Its wiring is listed below, but every command for it returns `ERROR:supply door temporarily locked`.

## 1. Pin map

| Function | Arduino pin | Connects to |
| --- | --- | --- |
| Tray step | `D3` | `STEP` / `PUL` on the stepper driver |
| Tray direction | `D2` | `DIR` on the stepper driver |
| Tray enable | `D4` | `ENA-` on the TB6600 (`ENA+` goes to `5V`) |
| Door 1 IN1 | `D5` | L298N module 1, `IN1` |
| Door 1 IN2 | `D6` | L298N module 1, `IN2` |
| Door 2 IN1 | `D9` | L298N module 1, `IN3` |
| Door 2 IN2 | `D10` | L298N module 1, `IN4` |
| Door 3 IN1 | `D11` | L298N module 2, `IN1` |
| Door 3 IN2 | `D12` | L298N module 2, `IN2` |
| Door 1 open switch | `A0` | One side of the switch, the other side to `GND` |
| Door 1 closed switch | `A1` | One side of the switch, the other side to `GND` |
| Door 2 open switch | `A2` | One side of the switch, the other side to `GND` |
| Door 2 closed switch | `A3` | One side of the switch, the other side to `GND` |
| Door 3 open switch | `A4` | One side of the switch, the other side to `GND` |
| Door 3 closed switch | `A5` | One side of the switch, the other side to `GND` |

## 2. Tray stepper motor

The sketch does not drive the stepper through an L298N. Use a driver with `STEP` and `DIR` inputs, such as an A4988, DRV8825 or TB6600.

Connections:

- Arduino `D3` to driver `STEP` / `PUL`
- Arduino `D2` to driver `DIR`
- Arduino `D4` to driver `ENA-`, and driver `ENA+` to Arduino `5V`
- Arduino `GND` to driver `GND`
- Separate motor supply to the driver's power input
- The two motor coils to the driver's motor outputs

The sketch uses `MOTOR_PULSES_PER_REV = 1600`, so set the driver's microstepping to 1600 pulses per motor revolution. `GEAR_RATIO_X = 2.30` is the ratio between the motor and the tray.

After a reset, `D4` puts the driver in the released state, so the tray can be turned slowly by hand. `CALIBRATE:1` enables the driver and holds the tray. `TRAY:RELEASE` clears the K1 reference and releases the motor. If your TB6600 uses the opposite enable logic, change `STEPPER_ENABLE_ACTIVE_LEVEL` in `Cua_Khay.ino` after a test without load. The enable pin only switches off the motor outputs. It does not cut the driver's power.

## 3. L298N module for doors 1 and 2

| Arduino | L298N module 1 | Device |
| --- | --- | --- |
| `D5` | `IN1` | Door 1 |
| `D6` | `IN2` | Door 1 |
| Door 1 motor | `OUT1/OUT2` | Door 1 motor |
| `D9` | `IN3` | Door 2 |
| `D10` | `IN4` | Door 2 |
| Door 2 motor | `OUT3/OUT4` | Door 2 motor |

Keep the `ENA` and `ENB` jumpers on the L298N, or wire both to 5V, because the sketch controls the speed with PWM directly on the `IN` pins.

## 4. L298N module for door 3

| Arduino | L298N module 2 | Device |
| --- | --- | --- |
| `D11` | `IN1` | Door 3 |
| `D12` | `IN2` | Door 3 |
| Door 3 motor | `OUT1/OUT2` | Door 3 motor |

On an Arduino Uno, `D12` is not a PWM pin, so the reverse direction of door 3 can only be switched fully on or off.

## 5. Limit switches

The switch pins are declared as `INPUT_PULLUP`, so no external pull-up resistors are needed. Wire each switch like this:

- one side to its Arduino pin, `A0` to `A5`;
- the other side to `GND`;
- use the `COM` and `NO` contacts.

The sketch expects:

- switch not pressed: the pin reads `HIGH`;
- switch pressed: the pin reads `LOW`.

With `NC` contacts the logic is reversed, so the code or the wiring has to change.

## 6. Power and common ground

- Do not power any motor from the Arduino's 5V pin.
- Use a separate supply that suits the DC motors and the stepper motor.
- Connect all `GND` lines together: Arduino, both L298N modules and the stepper driver.
- If a module has its own 5V logic pin, follow that module's documentation. Never connect the motor supply to the Arduino's 5V pin.

## 7. Behaviour at start-up

When the Arduino starts, the sketch calls `closeAllDoorsOnStartup()`:

- Door 1 closes until switch `A1` is pressed.
- Door 2 closes until switch `A3` is pressed.
- A door whose "closed" switch is already pressed is skipped, and its motor does not run.

It then prints `READY`, or `READY:ERROR` if a door did not close. Install the "closed" switches before powering the motors for a test. Without them, a motor can run until the 15-second timeout.

## 8. Test commands in the Serial Monitor

Settings: baud rate `9600`, line ending "Newline".

| Command | Action | Expected reply |
| --- | --- | --- |
| `PING` | Check the connection | `DONE:PONG` |
| `STATUS` | Read the doors, the six switches and the tray | `STATUS:D1=...,D2=...,D3=...,A0=...` |
| `CALIBRATE:1` | Confirm that the tray has been turned to K1 by hand | `DONE:CALIBRATE` |
| `TRAY:RELEASE` | Clear the K1 reference and release the motor | `DONE:TRAY_RELEASE` |
| `HOME` | Close doors 1 and 2, one after the other | `DONE:HOME` |
| `TRAY:1` | Rotate the tray to slot 1 | `DONE:TRAY` |
| `DOOR:1:OPEN` | Open door 1 | `DONE:DOOR` |
| `DOOR:1:CLOSE` | Close door 1 | `DONE:DOOR` |
| `DISPENSE:1:1` | Rotate to slot 1 and open door 1 | `DONE:DISPENSE` |

`STATUS` also reports the tray: `T` is the current slot, `TCAL` shows whether K1 has been confirmed, `TEN` shows whether the driver holds the tray (`1`) or has released it (`0`), and `TBUSY` shows whether the tray is moving.

After every reset, the web app must send `CALIBRATE:1` once a doctor has checked that the tray is at K1. Until then, `TRAY` and `DISPENSE` commands are rejected. The tray also refuses to move while a door is open.

Short commands for quick tests:

- `O1`, `C1`, `O2`, `C2`: open or close door 1 or 2.
- `1` to `8`, or `K1` to `K8`: rotate the tray to that slot.

## 9. Troubleshooting

- A door moves the wrong way: swap the two motor wires on that door's `OUT` pair, or swap the pin logic in the sketch.
- A motor stops with a timeout: check that the limit switch pulls its pin to `GND` when pressed.
- The tray turns the wrong way: change `DIR_INVERT`, or swap one motor coil as described in the driver's documentation.
- No reply on the serial port: check the port name and the `9600` baud rate, and wait for the Arduino to finish resetting after the port opens.

## 10. Connection to the web app

The web app reads the port from `.env` first, for example:

```text
ARDUINO_PORT=/dev/ttyACM0
ARDUINO_TIMEOUT_MS=30000
```

`python server.py` opens the serial connection in the background. If the Arduino resets when the port opens, the sketch closes doors 1 and 2 again and skips any door that is already closed.

In the doctor area:

- each door button controls only its own door;
- the button *Đóng tất cả* ("Close all") sends `HOME`;
- the door states come from the `STATUS` reply.
