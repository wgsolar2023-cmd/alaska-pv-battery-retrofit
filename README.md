# PV-battery retrofits at 59 Alaskan diesel village plants: fuel saving

Hourly dispatch of diesel units, PV and battery storage at 59 isolated village plants over 19 weather years, with battery failures, unit sizes and operating limits.

阿拉斯加 59 个孤立柴油村级电站、19 个气象年的逐时调度模拟：光伏、储能与柴油机组，并考虑电池故障、机组大小和运行约束。

## Run

```sh
pip install numpy pandas scipy matplotlib
bash code/fetch_inputs.sh      # about 450 MB of public inputs
python3 code/main.py           # needs a C compiler; about 10 minutes
```

## Check

On 17 December 2026 all scripts were run with newly downloaded inputs. Fleet medians of fuel saving agree with the paper within 0.001 percentage points (8.29%, 19.87% and 28.62% for the three main options). Of the 59 plants, 55 agree within 0.001 points. Angoon, Goodnews Bay, Whale Pass and Central differ by 0.1 to 0.5 points from the tables in `results/`; loads and units are identical, so the difference comes from the PVGIS series. The new values for these plants equal those of the companion outage study.

## Contents

- `code/` C dispatch kernels, Python scripts, plant and unit lists
- `results/` result tables
- `REPRODUCTION.md` details

## Data

The Power Cost Equalization (PCE) monthly reports have no redistribution licence. They are downloaded by `fetch_inputs.sh`, and result columns that repeat them are left out. Weather: PVGIS-ERA5. Unit lists: Alaska Energy Data Gateway (CC BY 4.0) and EIA-860. Archive of the paper: https://doi.org/10.5281/zenodo.25193527

## Licence and AI use

Code: MIT (`LICENSE`). Third-party data keep their source terms. AI tools helped write this code; see `AI_ASSISTANCE.md`.

Author: Gang Wang (WG Solar Pte Ltd, Singapore), ORCID [0009-0005-6614-9558](https://orcid.org/0009-0005-6614-9558)
