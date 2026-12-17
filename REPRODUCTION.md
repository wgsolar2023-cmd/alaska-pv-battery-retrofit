# Reproducing the result tables

Quick start: `bash code/fetch_inputs.sh`, then `python3 code/main.py`. The steps below describe what `main.py` runs.

1. `main.py` compiles `dispatch.c`, `dispatch_starts.c` and `dispatch_ops.c`.
2. `fetch_inputs.sh` puts the inputs in `code/data/`: `l3_pce.csv` (ACEP ak-energy-statistics, commit 4f2420b, read only, not redistributed), `public_monthly_generation.csv` (AEDG, CC BY 4.0) and the PVGIS 5.3 hourly files `pv_<Community>.csv` (ERA5, 1 kWp, south, 45 degrees, 14% losses).
3. The scripts share one Python session, in the order setup23, sens23, run_v24_cells, run_v32_cells, run_v34_cells, run_v35_cells.

Changes from the archived scripts: the working folder is set by `MODEL_HOME` (default: the current folder), and the snow case reads the air temperature from the PVGIS csv files instead of separate JSON files.

Sample: the 62 plants of communities.csv minus Akiachak, Saint Paul (wind / purchased power in PCE FY2026) and Newtok (two zero-generation months). Monthly shapes: fuel rows summed, divided by days per month (`shapes_fixed`). Seeds: load noise seed 0 (run_model.py); Monte Carlo seeds per plant are zlib.crc32(community name).

# v3.2 additions (2026-12-14)

`cc -O3 -shared -fPIC -o dispatch_starts.so dispatch_starts.c`, then, in the same session as above (after the first cells of `run_v24_cells.py` that define `C59`, `REG` and `S`), run `run_v32_cells.py`. It writes `pv_realisation.csv` (PV at 50%, 70%, 85% and 100% of modelled output), `failure_rate.csv` (one failure per 0.5, 1 and 2 operating years; seeds zlib.crc32 of community name plus the rate label) and `diesel_starts.csv` (plant starts, one-hour runs and unit-combination changes per year from `sim5`, whose fuel output is asserted equal to `sim4`). The 100% rows reproduce Table S1 exactly.

The archived tables are in `results/`. Columns and files that repeat values of the PCE reports (load, peak, fuel use, fuel price; `baseline_fuel`, `calibration`) are left out because that source has no redistribution licence; running the code writes them.

# v3.4 additions (2026-12-14)

`cc -O3 -shared -fPIC -o dispatch_ops.so dispatch_ops.c`, then run `run_v34_cells.py` in the same session as `run_v32_cells.py`. `sim6` adds a minimum diesel run time, a stored reserve (hours of load) required before the units stop, and, without storage, a spinning reserve as a fraction of PV output; with none of them set its fuel output is asserted equal to `sim4`. It writes `operating_constraints.csv`. `make_fig8.py` draws Fig. 8 from `failure_rate.csv`.

# v3.5 addition (2026-12-14)

`run_v35_cells.py` uses `sim7` (in `dispatch_ops.c`), which adds a limit on diesel starts per 24 h block: once the limit is reached, running units stay on until the block ends. It writes `start_limit.csv`. With no limit its fuel output is asserted equal to `sim4`.
