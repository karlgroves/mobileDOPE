#!/usr/bin/env python3
"""Run R. L. McCoy's McTraj, unmodified, for the loads in cases.json.

This script never computes a trajectory. It types the keyboard answers McTraj
asks for into PC-BASIC (a GW-BASIC emulator), reads the table McTraj prints,
and writes it to the benchmark fixture. See README.md for provenance.

Usage (from the repository root):

    PATH="/path/to/pcbasic-venv/bin:$PATH" python3 -I test-tools/mccoy/run_mctraj.py

The interpreter is found on PATH as `pcbasic`, not taken from an argument.

Writes __tests__/fixtures/mccoy/mctraj-reference.json.
"""

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
SOURCE = os.path.join(HERE, "source")
FIXTURE = os.path.join(REPO, "__tests__", "fixtures", "mccoy", "mctraj-reference.json")

# Byte-for-byte what https://jbmballistics.com/downloads/ served on 2026-12-16.
SOURCES = {
    "mctraj.txt": {
        "url": "https://jbmballistics.com/downloads/mctraj.txt",
        "sha256": "df38d6abf7d4d88da379a62932a85646d69eac25796984b76281a21808e8054c",
    },
    "mcg1.txt": {
        "url": "https://jbmballistics.com/downloads/mcg1.txt",
        "sha256": "0e40f44240abc62427065d5bf2db67fe4522a093e8a9a6c839f2acc930074635",
    },
    "mcg7.txt": {
        "url": "https://jbmballistics.com/downloads/mcg7.txt",
        "sha256": "7338f3bfa037b9c39c39894c269e1e7d46d81c27397caab43a9260ea3607fcd8",
    },
}
DOWNLOADED = "2026-12-16"

# McTraj's PRINT USING row: range, height, deflection, velocity, time, vx, vy, vz.
ROW = re.compile(r"^\s*(-?\d+)" + r"\s+(-?\d+\.\d+)" * 7 + r"\s*$")


def sha256(path):
    with open(path, "rb") as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def verify_sources():
    for name, meta in SOURCES.items():
        actual = sha256(os.path.join(SOURCE, name))
        if actual != meta["sha256"]:
            sys.exit(f"{name}: sha256 {actual} does not match the downloaded copy {meta['sha256']}")


def drag_rows(model, window):
    lo, hi = window
    rows = []
    with open(os.path.join(SOURCE, f"mc{model.lower()}.txt"), encoding="ascii") as handle:
        for line in handle:
            parts = line.split()
            if len(parts) != 2:
                continue
            mach, cd = parts
            if lo - 1e-9 <= float(mach) <= hi + 1e-9:
                rows.append((mach, cd))
    if len(rows) > 50:
        sys.exit(f"{model}: {len(rows)} rows do not fit McTraj's DIM M(50)")
    return rows


def keyboard(load, model, rows, cond, crosswind):
    """The answers to McTraj's INPUT prompts, in the order the program asks."""
    bc = load["ballisticCoefficientG1" if model == "G1" else "ballisticCoefficientG7"]
    lines = [model]  # 480 drag function name
    for i, (mach, cd) in enumerate(rows):  # 630 M, CD; last Mach negative
        lines.append(f"{'-' if i == len(rows) - 1 else ''}{mach},{cd}")
    lines += [
        "Y",  # 850 table correct
        "Y",  # 900 yards
        "I",  # 940 ICAO atmosphere
        load["id"],  # 1230 projectile identification
        str(load["muzzleVelocity"]),  # 1260
        str(bc),  # 1290
        str(cond["sightHeightInches"]),  # 1320
        "0",  # 1350 gun elevation (minutes): replaced by the match below
        "1",  # 1380 density ratio
        "59",  # 1410 temperature, degF
        str(cond["printIntervalYards"]),  # 1450
        str(cond["terminateRangeYards"]),  # 1480
        str(cond["rangeWindMph"]),  # 1580
        str(crosswind),  # 1610
        str(cond["zeroRangeYards"]),  # 1690 RMATCH
        str(cond["zeroHeightInches"]),  # 1720 HMATCH
        "N",  # 3450 no hard copy
        "N",  # 3910 no further case
    ]
    return lines


def run(pcbasic, double, lines):
    with tempfile.TemporaryDirectory() as tmp:
        cmd = [pcbasic, "-n", "-q", f"--double={'True' if double else 'False'}",
               f"--run={os.path.join(SOURCE, 'mctraj.txt')}"]
        proc = subprocess.run(cmd, input="\r\n".join(lines) + "\r\n", capture_output=True,
                              text=True, cwd=tmp, timeout=900)
    out = proc.stdout
    rows = [ROW.match(line) for line in out.splitlines()]
    rows = [m for m in rows if m]
    if proc.returncode != 0 or not rows or "error" in out.lower():
        sys.exit(f"McTraj did not complete (exit {proc.returncode}):\n{out[-3000:]}\n{proc.stderr}")
    elevation = re.search(r"\(MINUTES\)\s+RATIO\s+\S+\s+\S+\s+\S+\s+(-?[\d.]+)", out)
    return out, rows, float(elevation.group(1)) if elevation else None


def parse(rows):
    table = []
    for m in rows:
        rng, height, defl, vel, tof, vx, vy, vz = m.groups()
        table.append({
            "rangeYards": int(rng), "heightInches": float(height),
            "deflectionInches": float(defl), "velocityFps": float(vel),
            "timeSeconds": float(tof), "vxFps": float(vx), "vyFps": float(vy), "vzFps": float(vz),
        })
    return table


def check_window(table, window):
    # McTraj's ICAO sea-level speed of sound at 59 degF (VV1 * SQR(T + 459.67)).
    sound = 49.0223 * (59 + 459.67) ** 0.5
    machs = [row["velocityFps"] / sound for row in table]
    if min(machs) < window[0] or max(machs) > window[1]:
        sys.exit(f"Mach {min(machs):.3f}-{max(machs):.3f} leaves the drag window {window}")


def main():
    argparse.ArgumentParser(description=__doc__).parse_args()
    pcbasic = shutil.which("pcbasic")
    if not pcbasic:
        sys.exit("pcbasic is not on PATH; see test-tools/mccoy/README.md")
    verify_sources()
    with open(os.path.join(HERE, "cases.json"), encoding="utf-8") as handle:
        cases = json.load(handle)
    cond = cases["conditions"]
    window = cases["dragTableMachWindow"]
    version = subprocess.run([pcbasic, "--version"], capture_output=True, text=True).stdout.split("\n")[0].strip()

    runs = []
    max_double_delta = 0.0
    for load in cases["loads"]:
        for model in ("G1", "G7"):
            rows = drag_rows(model, window)
            for crosswind in (0, cond["crosswindMph"]):
                lines = keyboard(load, model, rows, cond, crosswind)
                _, raw, elevation = run(pcbasic, False, lines)
                table = parse(raw)
                check_window(table, window)
                # The same run with GW-BASIC's /d switch, to show the result
                # does not hang on single-precision SQR/EXP/SIN/COS.
                _, raw_d, _ = run(pcbasic, True, lines)
                for a, b in zip(table, parse(raw_d)):
                    for key in ("heightInches", "deflectionInches", "velocityFps", "timeSeconds"):
                        max_double_delta = max(max_double_delta, abs(a[key] - b[key]))
                runs.append({
                    "loadId": load["id"], "dragModel": model, "crosswindMph": crosswind,
                    "ballisticCoefficient": load["ballisticCoefficientG1" if model == "G1" else "ballisticCoefficientG7"],
                    "muzzleVelocityFps": load["muzzleVelocity"],
                    "gunElevationMinutes": elevation,
                    "keyboardInput": lines,
                    "table": table,
                })
                print(f"{load['id']} {model} wind {crosswind}: {len(table)} rows", file=sys.stderr)

    fixture = {
        "program": {
            "name": "MCTRAJ.BAS",
            "version": "MAR. 1987 [TANDY 1000 HX, 07/90, REV. 02/93] (line 10 of the source)",
            "author": "Robert L. McCoy, US Army Ballistic Research Laboratory",
            "method": "Point-mass trajectory, Heun predictor-corrector, 1 yard steps (DINT = 1)",
            "computes": "height relative to line of sight, deflection, velocity, time of flight; NOT spin drift and NOT Coriolis",
        },
        "sources": {name: dict(meta, downloaded=DOWNLOADED) for name, meta in SOURCES.items()},
        "downloadsPage": "https://jbmballistics.com/downloads.html",
        "interpreter": {
            "name": version,
            "flags": "-n -q --double=False (GW-BASIC default precision for transcendental functions)",
            "maxDeltaWithDoubleSwitch": round(max_double_delta, 6),
        },
        "generated": date.today().isoformat(),
        "generator": "test-tools/mccoy/run_mctraj.py",
        "outputResolution": "McTraj prints height and deflection to 0.1 in, velocity to 0.1 ft/s, time to 0.001 s",
        "cases": cases,
        "runs": runs,
    }
    os.makedirs(os.path.dirname(FIXTURE), exist_ok=True)
    with open(FIXTURE, "w", encoding="utf-8") as handle:
        json.dump(fixture, handle, indent=2)
        handle.write("\n")
    print(f"wrote {FIXTURE}; max delta with /d: {max_double_delta}", file=sys.stderr)


if __name__ == "__main__":
    main()
