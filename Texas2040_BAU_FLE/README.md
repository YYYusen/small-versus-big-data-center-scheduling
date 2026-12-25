# Texas 2040 | BAU and FLE
Open this extracted directory in VS Code. Run commands in the directory containing pair.py.
Use Python 3.13 (tested with 3.13.5 on Windows) in a fresh virtual environment.

## First step after cloning or downloading

    python restore.py

Run this once before solving or regenerating results. It joins the three split NPZ
archives locally and verifies SHA-256 checksums. Existing NPZ files are preserved.
Keep the part files together in this directory. No internet access is needed.

## Recreate the results and three-panel map without a solver

    python -m pip install -r requirements.txt
    python results.py
    python maps.py

The included solutions make both scripts usable offline once dependencies are installed.
The .log files initially contain only the planning objective lines used by results.py.

## Solve both LPs from the included hourly inputs

    python -m pip install -r solver.txt
    python pair.py
    python results.py
    python maps.py

Requires an active Gurobi license supporting large models. The size-limited license is insufficient.
Work in a copy if you want to preserve original outputs. Scripts overwrite results in place.
pair.py calls barrier.py for planning and validate.py for chronological dispatch.
FLEX is the internal name for FLE. No third scenario is solved.
Default planning uses the final common 33 days. Optional python pair.py --from-start
starts from 24 days and adds infeasible days. This can select a different sample
because the original sample was refined in a broader experiment.

## Expected results and checks

economics.csv reports annual generation plus annualized transmission additions.
BAU $8,898,160,875 vs FLE $8,428,086,647 (rounded independently), saving 5.2828%.
The planning objective uses day weights. Annual totals use all 8,760 hours
with siting and line upgrades fixed. Daily dispatch blocks are joined where
boundary ramps fail. validate.py checks nodal balance, ramps, bounds and flows.
siting.csv gives allocations at 123 buses. hourly.csv, days.csv and upgrades.csv
give dispatch costs, sampling weights and corridor investments.
*_bar.npz stores k (new IT MW), y (added line MW), days and weights.
*_year.npz includes hourly generation and signed flows.
Texas_BAU_FLE.png shows sample, BAU and FLE using mapbase.py and maps.py.
Map annotations and checks are specific to this experiment. Update them for different sites.

## Scope and inputs

The package starts at the frozen 2040 scenario inputs, without upstream data downloads.
inputs_1h.npz contains baseline demand, available output, PUE and IT_to_grid = 0.85 x PUE.
Both scenarios add 10,000 MW of IT capacity. BAU uses shares from seven sites
(1,728 MW estimated operating IT power, 75 MW screen, site_evidence.csv).
These are Epoch AI estimates with Power Map coordinates mapped to nearest synthetic buses,
not a complete inventory. FLE allows all buses without individual siting caps.
The two models share dispatch costs and annualized corridor expansion costs.
No facility construction, land, water, emissions price or storage costs are modeled.
See fleet.csv, corridors.csv, bus_inputs.csv and Texas.geojson for network and map data.
Historical availability profiles and scaled synthetic demand represent a scenario, not a forecast.
PUE uses Lei and Masanet (https://doi.org/10.1016/j.energy.2020.117556)
with modified 2019 ERA5-Land and ERA5 data via Open-Meteo (CC BY 4.0,
https://open-meteo.com/en/docs/historical-weather-api).
Future grid profiles: https://doi.org/10.6084/m9.figshare.22266991.v3
