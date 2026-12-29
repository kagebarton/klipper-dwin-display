# klipper-dwin-display

A menu and status screen for the DWIN display that Ender-3 V2 class printers
such as the Voxelab Aquila come with, on Klipper or Kalico. The screen runs
through the printer's own board: the display stays plugged in where it is, with
no extra wiring to the host.

![Main page](tests/dwin_screens/main.png) ![Printing](tests/dwin_screens/print.png) ![Quick menu](tests/dwin_screens/quick.png)

It has two halves: a small addition to the MCU firmware that passes bytes between
the host and the display, and a Klipper module, `dwin_display`, that draws the
pages and handles the knob. The display also needs the card files in `DWIN_SET/`.

## What is tested and what is not

| | |
|---|---|
| Voxelab Aquila with Kalico, hosted by the [KlipPocket](https://github.com/kagebarton/KlipPocket) Android app | Used on the printer (December 2026) |
| Stock Klipper | CI only: the firmware compiles and Klipper starts with the module. **It has never run on a printer.** |
| A printer without a probe | CI and unit tests only, never on a printer |
| A Raspberry Pi or other host | Never run on a printer |
| Boards other than the Aquila's | No firmware profile, not tried |

The printer run predates this repo, so the changes made for Klipper, for
printers without a probe and for hosts other than the app have not been on a
printer either.

The engine versions CI uses are in [engines.env](engines.env). The firmware
patches are made for those; another version may need them adjusted.

## Install

The module needs Python 3.7 or later in the environment Klipper runs in. Check
with (the path is where Klipper's install scripts put it):

```sh
~/klippy-env/bin/python --version
```

Klipper v0.14.0's `install-debian.sh` and `install-octopi.sh` make a Python 2
environment, which cannot load it.

On the machine that runs Klipper:

```sh
cd ~
git clone https://github.com/kagebarton/klipper-dwin-display.git
klipper-dwin-display/install.sh              # or: install.sh /path/to/kalico
```

### Firmware

You need the tools Klipper's own firmware build uses (`arm-none-eabi-gcc` with
newlib, `make`, `python3`).

```sh
klipper-dwin-display/firmware/build.sh klipper ~/klipper     # or: kalico ~/klipper
```

Your checkout is copied, not changed. The image lands in
`firmware/output/<engine>/klipper.bin`, built from
`firmware/configs/voxelab-aquila-gd32f103-dwin.config`: a Voxelab Aquila (board
FFP0173, GD32F103, 28 KiB bootloader, USB serial on USART1 at 250000 baud, SWD
disabled). **Check that this is your board before flashing.** Copy the file to
an SD card under a name it has not had before (the bootloader skips a name it
has already flashed), put the card in the printer and power on.

### The display card

Use a card of 8 GB or less, formatted FAT32 with 4096-byte clusters, holding the
`DWIN_SET` folder and nothing else. With the printer off, open the display's back
cover and insert the card in the display's own slot. Power on, wait for the
screen to turn from blue to orange, power off, take the card out.

### printer.cfg

```ini
[dwin_display]
encoder_pins: ^PB12, ^PB15
click_pin: ^!PB14
beeper_pin: PB13

[virtual_sdcard]
path: ~/printer_data/gcodes

[display_status]

[pause_resume]
```

These are the Aquila's knob and beeper pins. Without the knob pins the screen
only shows status. The module also expects `[extruder]`, `[heater_bed]` and
`[fan]`.

Options of `[dwin_display]`, with their defaults:

| Option | Default | |
|---|---|---|
| `encoder_steps_per_detent` | 4 | 2 or 4 |
| `mcu` | `mcu` | the MCU the display is on |
| `baud` | 115200 | the display's |
| `tramming_tolerance` | 0.05 | mm; a screw this close to the first needs no turn |
| `screen_timeout` | 10 | minutes until the screen goes dark, 0 never |
| `brightness` | 127 | 1 to 250 |
| `sound` | True | |
| `reverse_encoder` | False | |

The last four can be changed on the screen. The changes survive a restart only
with `[save_variables]`.

### What adds menu items

| Section | Adds |
|---|---|
| a probe and `[screws_tilt_adjust]` with four screws (front left first, then counterclockwise seen from above) | Bed Tramming |
| a probe, `[bed_mesh]` and `[gcode_macro G29]` that runs `BED_MESH_CALIBRATE` | Auto Bed Mesh |
| `[gcode_macro MPC_TUNE_HOTEND]` that runs `MPC_CALIBRATE` (Kalico) | MPC Autotune |
| `[save_variables]` | saved screen settings |

Without a probe, "Z off" shows the babystep alone. On stock Klipper, saving a
mesh restarts Klipper, as `SAVE_CONFIG` always does there, so the screen asks
"Save and restart?" with Cancel selected.

## Development

```sh
tests/fetch_engines.sh                       # both engines into .engines/
pip install -r tests/requirements.txt
python3 -m unittest discover -s tests
python3 virtual-screen/serve.py              # the screen in a browser
```

[CI](.github/workflows/ci.yml) also builds both firmwares and starts each
engine's klippy with the module against them (`tests/boot/`).

This repo is where the screen is developed; KlipPocket carries a copy of it. The
plans the code comments cite are in KlipPocket's archive tags:
[dwin-ui-plan.md](https://github.com/kagebarton/KlipPocket/blob/archive/feat/dwin-control/docs/dev/dwin-ui-plan.md),
[dwin-redesign-plan.md](https://github.com/kagebarton/KlipPocket/blob/archive/feat/dwin-redesign/docs/dev/dwin-redesign-plan.md).

## Credits and licence

The code is under the GPL version 3 ([LICENSE](LICENSE)). The menus and their
behaviour follow Marlin's ProUI.

**The GPL does not cover these parts of the card files** in `DWIN_SET/`:

- the Voxelab logo and the Chinese text buttons, from Voxelab's Red display pack;
- the display's original font, for every character outside 32 to 126;
- characters 32 to 126, drawn from DejaVu Sans Mono, which has its own
  [licence](https://dejavu-fonts.github.io/License.html).

The icons keep the numbers and sizes of Marlin's, restyled.
