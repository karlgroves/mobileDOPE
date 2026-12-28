# McCoy BRL reference runs

This folder produces the reference numbers for
`__tests__/integration/mccoyBenchmark.test.ts` (#217). The numbers come from
Robert L. McCoy's trajectory program McTraj. McCoy wrote it at the US Army
Ballistic Research Laboratory (BRL). The program runs unmodified. Nothing here
computes a trajectory.

## Provenance

| File                | What it is                                                  | Source                                           | SHA-256                                                            |
| ------------------- | ----------------------------------------------------------- | ------------------------------------------------ | ------------------------------------------------------------------ |
| `source/mctraj.txt` | MCTRAJ.BAS, "MAR. 1987. [TANDY 1000 HX, 07/90, REV. 02/93]" | <https://jbmballistics.com/downloads/mctraj.txt> | `df38d6abf7d4d88da379a62932a85646d69eac25796984b76281a21808e8054c` |
| `source/mcg1.txt`   | BRL G1 drag function, Cd against Mach                       | <https://jbmballistics.com/downloads/mcg1.txt>   | `0e40f44240abc62427065d5bf2db67fe4522a093e8a9a6c839f2acc930074635` |
| `source/mcg7.txt`   | BRL G7 drag function, Cd against Mach                       | <https://jbmballistics.com/downloads/mcg7.txt>   | `7338f3bfa037b9c39c39894c269e1e7d46d81c27397caab43a9260ea3607fcd8` |

- The files were downloaded on 2026-12-16 from JBM Ballistics' downloads page,
  <https://jbmballistics.com/downloads.html>. The server gave
  `Last-Modified: Mon, 23 Nov 2026 23:18:14 GMT` for all three files.
- The page says McCoy gave JBM the BASIC programs and that JBM changed them
  "only as necessary to fix bugs". The page also says the files are "free for
  public use".
- The files are stored byte for byte. `mctraj.txt` keeps its CRLF line ends.
  `source/.gitattributes` stops git from converting them.
- `run_mctraj.py` checks each SHA-256 before it runs.

## What McTraj computes, and what it does not

McTraj is a point-mass program. It integrates over distance in 1 yd steps with
a Heun predictor-corrector. For each print range it gives:

- height relative to the line of sight
- deflection
- velocity
- time of flight

It does **not** compute spin drift or Coriolis deflection. The other programs
on the downloads page do not compute them either:

- McGyro gives a gyroscopic stability factor only. It needs the bullet's
  dimensions (nose length, ogive ratio, boattail, meplat), which the factory
  product pages do not publish.
- McDrag and IntLift estimate drag and lift coefficients. They give no
  trajectory.

So the benchmark has no McCoy reference for spin drift or Coriolis. It marks
those rows `it.todo` and does not invent a number.

## How the runs were made

- The interpreter is PC-BASIC 2.0.8, a GW-BASIC emulator. Install it with
  `pip install pcbasic==2.0.8`.
- The runner uses GW-BASIC's default precision: `--double=False`, which means
  single-precision `SQR`, `EXP`, `SIN` and `COS`. It also re-runs every case
  with `--double=True` (GW-BASIC's `/d` switch). No value the benchmark compares
  (height, deflection, velocity, time) changed, and the fixture records this as
  `maxDeltaWithDoubleSwitch: 0`. Other printed values can differ in the last
  digit: the runner does not compare them.
- `run_mctraj.py` types McTraj's prompts from `cases.json`. It reads the table
  McTraj prints and writes `__tests__/fixtures/mccoy/mctraj-reference.json`.
  The fixture keeps the exact keyboard input of every run.
- McTraj declares its drag table as `DIM M(50)`. The 79-row G1 table and the
  84-row G7 table do not fit. The runner feeds the rows from Mach 0.75 to 2.70
  without changing them: 46 rows of G1 and 47 rows of G7. The runner fails if
  a run leaves that window. Inside the window, linear interpolation over the
  same rows gives the same Cd as the full table.
- GW-BASIC reads a typed value such as `.646` as single precision, so McTraj
  stores the BC as `.6460000276565552`. This is real GW-BASIC behaviour and it
  stays. The relative effect is 4e-8.

## Regenerate

```sh
python3 -m venv "$TMPDIR/pcbasic" && "$TMPDIR/pcbasic/bin/pip" install pcbasic==2.0.8
PATH="$TMPDIR/pcbasic/bin:$PATH" python3 -I test-tools/mccoy/run_mctraj.py
npx prettier --write __tests__/fixtures/mccoy/mctraj-reference.json
```

The 32 runs take about four minutes. Do not edit the fixture by hand. To
change a load or a condition, edit `cases.json` and regenerate.
