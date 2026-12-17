# Know when to stop

**Selective imaging for carbide measurements in scanning electron microscopy**

[Microscopy Hackathon 3 · Challenge 3.19](https://github.com/KalininGroup/2026_ML_for_Microscopy/blob/main/3.%20Active%20Experiment/3.19_Know%20when%20to%20stop/3.19_README.md) · Urban Mandal and Klemen Rajer

A quick backscattered-electron (BSE) scan gives two estimates of the area covered by eutectic carbide in high-chromium cast iron. DINOv3 measures pixel scores and DINOv2 estimates patch occupancy. The controller can reprocess the same pixels, report an estimate, request **one** additional view or withhold the result for review.

On the **12 registered centres**, all 12 reports were within 5 percentage points (pp) of the annotations. Mean absolute error was **1.463 pp**. Two short secondary-electron (SE) checks brought the total acquisition cost to **5.4 dwell units**. Moving the crop exposed failures that the centre results hide.

[Run the notebook](replay.ipynb) · [Decision rule](sem319/policy.py) · [Method and outputs](docs/method.md) · [Rebuild from pixels](docs/rebuild.md) · [Sources](docs/sources.md)

## Reproduce Figure 2 on identical scans

From the repository root, run `python3 -m sem319.figure2` with Python 3.13. This offline check needs no third-party packages. It rebuilds the Otsu gate’s purchases from saved risks, pairs the readings and writes `figure2.svg`, `figure2_pairs.csv` and `figure2_summary.csv` in a fresh run directory.

On the starter’s **96 short and 48 long BSE scans**, mean absolute error fell from **13.196 to 2.669 pp** at 518.4 dwell units for each method. This includes 24 provisional estimates. The adaptive controller chooses its own scans in Table 2 and achieves 2.541 pp at 160.2 units.

[View Figure 2](docs/figure2.svg) · [Check a pair or rerun the starter from pixels](docs/figure2.md) · [Pairing code](sem319/figure2.py)

## Reproduce the results

For the full replay, use Python 3.13. The repository includes the numerical model outputs and compressed binary evaluation layers for all 588 positions. Run the commands below from the root of this checkout or unpacked archive. After installing NumPy and SciPy, the replay runs offline on CPU without a model download, GPU or access token.

```sh
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m sem319 --full --verify
```

On Windows use `py -3.13 -m venv .venv` and activate with `.venv\Scripts\Activate.ps1` in PowerShell.

A successful full run prints **Verified 2,088 decisions and 396 paired outlines.** It checks the combined method, both individual models and three additional comparisons against the [archived decisions](reference/decisions.csv). It recalculates 26 matched-cost schedules, fits the uncertainty model on donor measurements and rebuilds Figure 2 from the recomputed controller readings and the archived starter observations. Any mismatch fails the check. Each run creates a new folder under `runs/`.

| Goal | Command |
|---|---|
| Run only the combined controller at the 12 centres | `python -m sem319` |
| Verify the 72 centre decisions across six methods | `python -m sem319 --verify` |
| Compare the three controllers with no follow-up budget | `python -m sem319 --full --compare --budget 0.5` |
| Save the orders before opening any test annotations | `python -m sem319 --predictions-only` |
| Run the tests | `python -m unittest -v` |

For the guided walkthrough, install `python -m pip install -r requirements-notebook.txt` and run `python -m jupyterlab replay.ipynb`. For a fresh fit from raw HCCI images and the two frozen checkpoints, follow the [pixel rebuild guide](docs/rebuild.md). The same controller reads either set of model outputs.

## What changes when the crop moves?

The combined controller uses a per-position cap of 10.5 dwell units. Correct and wrong count issued reports. Held estimates contribute to all-position MAE. Issued MAE excludes them.

| Positions | Correct | Wrong | Held | All MAE (pp) | Issued MAE (pp) | Total dwell |
|---|---:|---:|---:|---:|---:|---:|
| 12 centres | 12 | 0 | 0 | 1.463 | 1.463 | 5.4 |
| 384 development crops | 274 | 17 | 93 | 2.310 | 1.968 | 563.6 |
| First 96 shifts | 70 | 3 | 23 | 2.459 | 2.018 | 140.7 |
| Second 96 shifts | 64 | 4 | 28 | 2.541 | 2.081 | 160.2 |

The centre comparison illustrates the trade-off. DINOv3 alone achieved 1.721 pp at 24.8 dwell units. DINOv2 alone achieved 1.669 pp at 5.4 units. The combined method used 28 encoder passes, twice as many as either model alone. A quick-only alternative that averaged the estimates on the SE branch did better at the centres (1.313 pp at 4.8 units). On the second shift check it issued two fewer correct reports with the same four misses.

![Cost, error and coverage of five acquisition rules on 32 overlapping positions per specimen](docs/comparison.svg)

At the same cost on the second shift check, uniform allocation averaged 2.667 pp. Six of 24 fixed priorities beat the controller. The best achieved 2.380 pp in hindsight. Nominal 90% intervals covered 82 of 96 annotations, and five fields failed the alignment screen.

**Scope.** The 588 positions overlap on 12 fields from only three specimens, one per treatment. Each fold holds one specimen out of classifier fitting. All three specimens were familiar during development. These results measure sensitivity to crop position and do not establish accuracy on new specimens. Dwell is a cost proxy based on exposure and pixel count. It excludes training, computation and instrument overhead.

## Inspect a decision

Open `trace.csv` in the output directory and find `scan=636`, `panel=centre`. Reprocessing moved DINOv3 from 33.27% to 62.96%. SE confirmed the revised DINOv2 value of 62.43%. Compare this with the 62.05% annotation in `outcomes.csv`.

For a failure, look up `scan=708`, `panel=shift2`, `window=2`. The controller stopped at 40.89% against 49.42% annotated. The separate forced-long comparison returned 50.07%. Both the exposure and readout changed.

| File | What to look for |
|---|---|
| `trace.csv`, `controls.csv` | Ordered observations, charges, decisions, diagnostics and mask hashes |
| `outcomes.csv`, `metrics.csv` | Per-position errors, coverage, wrong-report rates, overlap and totals by specimen |
| `locked.json`, `masks.npz` | Integrity record and packed outlines produced before scoring |
| `verified.json`, `schedules.csv`, `intervals.csv` | Verification summary, matched-cost comparisons and interval coverage in a full verified run |

The [method guide](docs/method.md) maps each step to its source file. HCCI v1 by Bachmann, Stiefel, Müller and Mücklich is available on [Zenodo](https://doi.org/10.5281/zenodo.21931379) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See [sources and credits](docs/sources.md) for transformations, model revisions, third-party notices and prior work.
