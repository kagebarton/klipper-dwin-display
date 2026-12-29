#!/usr/bin/env python3
"""Start each engine's klippy with the screen module, against the firmware
built for it (file output: no printer), with a probe and without one.

    python3 tests/boot/boot.py klipper|kalico

Needs tests/fetch_engines.sh, firmware/build.sh <engine>, and a Python with the
engine's scripts/klippy-requirements.txt.
"""
import argparse
import pathlib
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent


def config(engine: str, probe: bool, work: pathlib.Path) -> str:
    parts = ["common.cfg"] + (["probe.cfg", engine + "-probe.cfg"] if probe else ["no-probe.cfg"])
    text = "".join((HERE / part).read_text() for part in parts)
    return text.replace("{work}", str(work))


def boot(engine: str, probe: bool) -> bool:
    with tempfile.TemporaryDirectory() as temp:
        work = pathlib.Path(temp)
        shutil.copytree(ROOT / ".engines" / engine / "klippy", work / "klippy")
        extras = work / "klippy" / ("plugins" if engine == "kalico" else "extras")
        shutil.copytree(ROOT / "dwin_display", extras / "dwin_display")
        shutil.copy(HERE / "dwin_check.py", extras)
        (work / "printer.cfg").write_text(config(engine, probe, work))
        (work / "empty.gcode").write_text("")
        entry = ["-m", "klippy"] if engine == "kalico" else ["klippy/klippy.py"]
        result = subprocess.run(
            [sys.executable, *entry, "printer.cfg", "-i", "empty.gcode", "-o", "output",
             "-d", str(ROOT / "firmware" / "output" / engine / "klipper.dict"),
             "-l", "klippy.log"],
            cwd=work, timeout=120)
        # Missing if klippy did not get as far as logging: it said why itself.
        log = (work / "klippy.log").read_text() if (work / "klippy.log").exists() else ""
    ok = result.returncode == 0 and "dwin_check: ok" in log
    print("%s, %s: %s" % (engine, "probe" if probe else "no probe", "ok" if ok else "FAILED"))
    print("".join(
        line + "\n" for line in log.splitlines()
        if line.startswith("dwin_") or not ok))
    return ok


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("engine", choices=("klipper", "kalico"))
    engine = parser.parse_args().engine
    sys.exit(0 if all([boot(engine, True), boot(engine, False)]) else 1)
