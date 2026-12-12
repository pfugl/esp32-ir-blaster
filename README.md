# ESP32-S3 IR Blaster for ESPHome / Home Assistant

A small, cheap IR blaster and receiver built on an ESP32-S3 dev board and flashed with
[ESPHome](https://esphome.io). It lets Home Assistant control devices that only have an
infrared remote, learn codes from existing remotes, and even brute-force codes for
devices that came without a remote.

![Schematic](docs/schematic.png)

## Features

- **IR transmitter** with two 940 nm LEDs in series, driven by an NPN transistor from 5 V for good range.
- **IR receiver** (38 kHz) that dumps every received code to the ESPHome log, so you can capture codes from your own remotes.
- **Template buttons** in Home Assistant for each code (sent 3x for reliability).
- **Built-in code scanner** that steps through all 256 NEC commands on a chosen address, for devices without a remote.
- **Example automation** that turns IR devices on/off together with a media player (Apple TV).

## Hardware

| Ref | Part | Notes |
|-----|------|-------|
| — | ESP32-S3 DevKitC-1 (8 MB flash) | Any ESP32 works with small config changes |
| D1, D2 | 5 mm IR LED, 940 nm | In series |
| R1 | 10 Ω, ≥0.5 W | LED current limit (~150–180 mA peak, pulsed) |
| Q1 | S8050 NPN (2N2222 also fine) | Low-side switch |
| R2 | 330 Ω | Base resistor |
| C1 | 100–470 µF electrolytic | On the 5 V rail, + to 5 V |
| U1 | VS1838B or TSOP38238 | 38 kHz IR receiver module |
| C2 | 10 µF | Decoupling for the receiver |

## Wiring

**Transmitter (5 V):**
`5V` → D1 → D2 → R1 (10 Ω) → Q1 collector. Q1 emitter → `GND`. `GPIO4` → R2 (330 Ω) → Q1 base. C1 between `5V` and `GND`.

**Receiver (3.3 V):**
U1 VCC → `3V3`, GND → `GND`, OUT → `GPIO5`. C2 between `3V3` and `GND`.

The 5 V pin may be labelled `5V`, `5Vin` or `VBUS` on your board (it is powered from USB).
Check the pinout of your VS1838B module: pin order differs between bare parts and breakout boards.

A printable PDF of the schematic with build notes (in Danish) is in
[`docs/IR-blaster-diagram-da.pdf`](docs/IR-blaster-diagram-da.pdf).

## Flashing

1. In the ESPHome Device Builder (Home Assistant add-on or standalone), create a new device and replace its YAML with [`esphome/ir-blaster.yaml`](esphome/ir-blaster.yaml).
2. Add the secrets from [`esphome/secrets.yaml.example`](esphome/secrets.yaml.example) to your ESPHome `secrets.yaml`. Generate the API key with `openssl rand -base64 32`.
3. Do the first flash over USB. If web.esphome.io says *"Improv not detected"*, download the factory `.bin` and flash it at address `0x0` with [esptool-js](https://espressif.github.io/esptool-js/).
4. After that, updates go over the air (OTA).
5. Home Assistant discovers the device; adopt it under **Settings → Devices & services → ESPHome**.

## Capturing codes from a remote

Open the device logs in ESPHome, point your remote at the receiver and press a button.
You will see lines like:

```
[remote.nec] Received NEC: address=0xE8A6, command=0xFE01, command_repeats=1
```

Add a template button with `remote_transmitter.transmit_nec` using that address and command
(see the existing buttons in the config). Other protocols (Samsung, Sony, RC5, raw …) are dumped too.

## Finding codes without a remote (scanner)

Many cheap LED gadgets use NEC with a common address. The config exposes these entities
(under *Configuration* on the device page):

- **Scan Address**: NEC address to try (0x00, 0x01, 0x02, 0x10, 0x80, or an extended one).
- **Scan Command**: the command byte to send / start from (0–255).
- **Scan Running**: steps through commands, one every 1.5 s.
- **Scan Send Current**: sends just the current command.

Watch the device and the log (tag `scan`). When it reacts, note the command and add a button for it.

## Included codes

| Device | Protocol | Address | On | Off |
|--------|----------|---------|----|-----|
| "Sirius" (captured from its remote) | NEC | `0xE8A6` | `0xFE01` | `0xFF00` |
| Deluxe Homeart LED tealights | NEC | `0xFF00` | `0xA15E` | `0xF30C` |

Deluxe Homeart codes are from
[stephanschuurman/com.stephanschuurman.candlelight](https://github.com/stephanschuurman/com.stephanschuurman.candlelight)
(`docs/ir-codes.md`), which also lists 2/4/6/8-hour timer codes.

## Home Assistant automation

[`homeassistant/automation-follow-media-player.yaml`](homeassistant/automation-follow-media-player.yaml)
turns both devices on when an Apple TV turns on, and off when it turns off. Paste it into a new
automation (**⋮ → Edit in YAML**) and change the entity ids to match yours.

## Regenerating the schematic

```bash
pip install schemdraw matplotlib reportlab pillow
cd docs
python3 scripts/schematic.py   # writes schematic.png
python3 scripts/make_pdf.py    # writes IR-blaster-diagram-da.pdf (needs DejaVu fonts)
```

## License

MIT, see [LICENSE](LICENSE).
