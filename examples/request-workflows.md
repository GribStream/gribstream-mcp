# Request Workflow Examples

Start with the CSV links to check the arithmetic offline. If your assistant cannot open links, download the CSV and attach it to your prompt. For a different site or run, ask it to discover the exact selectors and validate the new request first.

The five linked JSON files are complete arguments for `gribstream_validate_request`. Validation checks selectors and request shape without using forecast credits. For live data, send the `dataset` and `request` fields to the matching OAuth query tool. Leave the top-level `endpoint` field out of that call.

## Day-ahead wind backtest

> Use the Montevideo CSV only. At 20 UTC on December 10, 2026 I must choose one GFS run for December 11. Compare delivery delays of 90 and 150 minutes. Pick the latest eligible run for each, then calculate the mean absolute change in 10 m wind speed from U and V over eight three-hourly targets starting at 00 UTC. Report the largest change and when it occurs.

Use the [public wind forecasts](https://gribstream.com/ai/montevideo-wind.csv). For each scenario keep runs where `forecasted_at + delay ≤ deadline`. Choose the latest of those runs, then require exactly one row at each target from 00 through 21 UTC. Compute speed from the components before rounding.

The 18 UTC run qualifies at 90 minutes. At 150 minutes the cutoff moves to 17:30 UTC, leaving the 12 UTC run. Across the eight matched targets, the mean absolute change is **0.47 m/s**. The largest is **0.81 m/s** at 18 UTC on December 11. The two delays are assumptions. Only delivery logs could establish which files were available, and only observations could tell us which forecast was closer.

To request the full sample, adapt [the wind revision request](requests/wind_revisions.json) by increasing `maxLeadTime` to `45h`. The earliest initialization needs a 45-hour lead to reach the final target. Keep just the eight target times for each run. [Reproduce the calculation in Python](https://github.com/GribStream/python-client/blob/e0a3732b8b5e259ff929a511a154d43692a730ae/examples/decision_replay.py).

## Solar generation in Denver

> Validate a GFS runs request for 39.75° N, 105° W, initialized June 21, 2026 at 12 UTC, leads 1 through 12. Stop before querying. Using the attached radiation CSV, estimate AC energy for a horizontal 6 kW DC array with performance ratio 0.80 and a 4 kW inverter. Which hours clip? Show how you treat the second and seventh hours.

Use the [solar request](requests/solar_power.json) and the [NOAA forecast sample](https://github.com/GribStream/python-client/blob/e0a3732b8b5e259ff929a511a154d43692a730ae/examples/denver-solar.csv). Check for twelve consecutive leads from one initialization before calculating. In this GFS product `DSWRF` is an average over a growing window within a six-hour block.

1. At +2, subtract the first hour from the first two hours combined. That gives `2 × 209.42 − 113.78 = 305.06 Wh/m²`. At +7 the block resets, so use **985.92 Wh/m²** directly.
2. Verify the twelve hourly amounts sum to `6 × (567.888 + 436.64) = 6027.168 Wh/m²`. A missing predecessor inside a block leaves the hourly amount unknown.
3. For each one-hour interval, estimate AC kWh with `min(4, 6 × 0.80 × Wh/m² / 1000)`. Leads **+5, +6 and +7** hit the limit. Total estimated generation is **27.59 kWh**. Applying the limit after summing the day would miss these peaks.

[Inspect the radiation selector](https://gribstream.com/request-builder?dataset=gfs&variable=DSWRF&level=surface&info=) or [explore the solar dashboard](https://gribstream.com/demo/fejsolarkwh01/solar-panel-generation-forecast), which also adjusts for panel orientation and temperature.

## North Sea wind power

> Validate a GFS request for the two wind components at 100 m at 59° N, 0° E, June 21, 2026 at 12 UTC, leads 1 through 12. Use the attached CSV for calculations. How much does averaging speed before converting to power change the result? Use zero MW below 3 m/s or at and above 25 m/s, 3 MW from 12 up to 25 m/s, and 3 × (v³ − 3³) / (12³ − 3³) MW in between cut-in and rated speed. Do not run an authenticated query.

Pair the [wind power request](requests/wind_power.json) with the [NOAA wind sample](https://github.com/GribStream/python-client/blob/e0a3732b8b5e259ff929a511a154d43692a730ae/examples/north-sea-wind.csv). For each row compute `v = hypot(u100_ms, v100_ms)`. Use this hypothetical curve, with speed in m/s and output in MW.

```text
v < 3 or v >= 25     0
3 <= v < 12          3 × (v³ − 3³) / (12³ − 3³)
12 <= v < 25         3
```

The first pair gives **7.97 m/s** and **0.845 MW**. Keep full precision for the comparison. Averaging the twelve power samples gives **0.291 MW**. Converting the average speed of 5.50 m/s gives **0.246 MW**, roughly 15% lower. The cubic part of the curve gives faster winds more weight. These estimates omit wakes, downtime and turbine-specific controls.

[Inspect the first wind component](https://gribstream.com/request-builder?dataset=gfs&variable=UGRD&level=100+m+above+ground&info=) and add `VGRD` at the same height. See the [North Sea wind map](https://gribstream.com/demo/north-sea-wind) or [run both energy calculations in Python](https://github.com/GribStream/python-client/blob/e0a3732b8b5e259ff929a511a154d43692a730ae/examples/energy.py).

## Historical temperature cutoff

> For Houston on April 4, 2026, build a request for temperatures from noon UTC until midnight. Exclude runs initialized after 00 UTC on April 4. Explain what I can infer about forecast availability.

Validate [the GFS request](requests/as_of_backtest.json) and [inspect the temperature selector](https://gribstream.com/request-builder?dataset=gfs&variable=TMP&level=2+m+above+ground&info=). Compare `forecasted_at` with `asOf`, and `forecasted_time` with the requested valid-time interval. If the decision happened at 00 UTC, the 00 UTC run might still have been processing. For a replay, use measured arrival times or state a publication-lag assumption.

## One ensemble run

> Compare 2 m temperature for members 0, 1, 2 and 3 of the April 4, 2026 00 UTC GEFS run at New York City. Show the spread by valid time through lead hour 24.

In [the GEFS request](requests/ensemble_members.json), both bounds select 00 UTC. Keep members explicit. Group by valid time, report how many members are present, and compute the maximum minus minimum only for a complete group. The result describes just those four members. [Inspect the GEFS field](https://gribstream.com/request-builder?dataset=gefsatmos&variable=TMP&level=2+m+above+ground&info=) or [explore ensemble forecasts](https://gribstream.com/demo/ensemble-forecast).

## Wind revisions near Montevideo

> How did the GFS wind forecast near Montevideo for December 11, 2026 at 00 UTC change across the previous day's four runs?

Start with the [public CSV](https://gribstream.com/ai/montevideo-wind.csv) to reproduce the [chart](https://gribstream.com/ai#revisions) without a query. To use the archive, validate [the four-run request](requests/wind_revisions.json). The four `timesList` entries select initialization times. Retain only the target valid hour, then compute `sqrt(u10_ms² + v10_ms²)` and sort by initialization.

| December 10 run (UTC) | Lead | 10 m speed |
| --- | ---: | ---: |
| 00 | 24 h | 6.78 m/s |
| 06 | 18 h | 7.88 m/s |
| 12 | 12 h | 8.47 m/s |
| 18 | 6 h | 8.91 m/s |

The forecast increased by 2.13 m/s. An observation would be needed to tell whether the forecasts improved. See also the [Python examples](https://github.com/GribStream/python-client/tree/main/examples).

## GFS 2m Temperature Timeseries

User request:

```text
Build a GribStream request for GFS 2m temperature in Houston for a single valid time.
```

Expected MCP workflow:

1. Use `gribstream_get_dataset` for `gfs`.
2. Use `gribstream_get_parameter` for `TMP`.
3. Confirm selector level `2 m above ground`.
4. Use `gribstream_build_timeseries_request`.
5. Use `gribstream_query_timeseries` to run the authenticated query, or return runnable `curl` with a `GRIBSTREAM_API_TOKEN` placeholder.
6. If saving the result, use `structuredContent.suggested_filename` instead of a generic filename.

Representative request body:

```json
{
  "timesList": ["2026-05-04T12:00:00Z"],
  "coordinates": [
    {
      "lat": 29.7604,
      "lon": -95.3698,
      "name": "Houston"
    }
  ],
  "variables": [
    {
      "name": "TMP",
      "level": "2 m above ground",
      "info": "",
      "alias": "temp_k"
    }
  ]
}
```

## ECMWF IFS 10m Wind Speed Expression

User request:

```text
Build an IFS wind-speed request from 10m U and V wind components for Montevideo.
```

Expected MCP workflow:

1. Use `gribstream_get_dataset` for `ifsoper`.
2. Use `gribstream_get_parameter` for `10u` and `10v`.
3. Use aliases such as `u10` and `v10`.
4. Use `gribstream_get_expression_reference`.
5. Build expression `func.Hypot(u10, v10)`.
6. Validate before running the authenticated query or returning final `curl`.

Representative expression fragment:

```json
{
  "variables": [
    {"name": "10u", "level": "sfc", "alias": "u10", "hidden": true},
    {"name": "10v", "level": "sfc", "alias": "v10", "hidden": true}
  ],
  "expressions": [
    {"expression": "func.Hypot(u10, v10)", "alias": "wind_speed_ms"}
  ]
}
```

## Compare Forecast Runs

User request:

```text
Compare how GFS forecasts changed across recent runs for one valid time.
```

Expected MCP workflow:

1. Use `/runs`, not `/timeseries`.
2. Treat `timesList`, `forecastedFrom`, and `forecastedUntil` as UTC model run times.
3. Use `gribstream_build_runs_request`.
4. Explain that `/runs` is for model-run history and forecast aging workflows.
5. When comparing saved outputs, keep each MCP result in a separate file using `structuredContent.suggested_filename`.
6. Sort rows by `forecasted_at` and `forecasted_time` before comparing or plotting.

## Dense Grid Visualization

User request:

```text
Using GribStream, plot the latest available ICON-D2 2 metre temperature forecast over Germany at 0.025 degree resolution as a beautiful PNG.
```

Expected MCP workflow:

1. Discover the `icond2` dataset and resolve the exact 2 metre temperature selector, including its `info` value.
2. Use one `request.grid` at the requested resolution rather than expanding or spatially tiling it in advance.
3. Use `delivery=url` for the dense result.
4. Prefer Parquet only when a compatible reader is already available; otherwise use URL-delivered CSV.
5. Download the exact signed resource link once without an API token and process the saved file locally.
6. Do not use `resources/read`, repeat the data query merely to materialize the file, install a Parquet dependency, or write a parser for one result.
7. Sort rows before plotting. Split by time first, variables second, and space last only after an actual API or artifact-size error.

## Choose a Dataset

User request:

```text
What GribStream dataset should I use for short-range US precipitation forecasts?
```

Expected MCP workflow:

1. Use `gribstream_list_datasets` with relevant filters or tags.
2. Compare GFS, HRRR, NBM, and any regional datasets that fit the domain.
3. Consider region, forecast horizon, cadence, archive coverage, and parameter availability.
4. Recommend a dataset and build a small validated request if the user wants one.
