# Request Workflow Examples

These examples show the kinds of tasks the GribStream MCP server is designed to help AI tools complete.

The MCP server should discover exact selectors and validate request bodies before running live queries or returning final `curl` commands.

The three JSON files below are complete arguments for `gribstream_validate_request`. Validation checks selectors and request shape without using forecast credits. For live data, send the `dataset` and `request` fields to the matching OAuth query tool. Leave the top-level `endpoint` field out of that call.

## Historical temperature cutoff

> For Houston on April 4, 2026, build a request for temperatures from noon UTC until midnight. Exclude runs initialized after 00 UTC on April 4. Explain what I can infer about forecast availability.

Validate [the GFS request](requests/as_of_backtest.json). Compare `forecasted_at` with `asOf`, and `forecasted_time` with the requested valid-time interval. If the decision happened at 00 UTC, the 00 UTC run might still have been processing. For a replay, use measured arrival times or state a publication-lag assumption.

## One ensemble run

> Compare 2 m temperature for members 0, 1, 2 and 3 of the April 4, 2026 00 UTC GEFS run at New York City. Show the spread by valid time through lead hour 24.

In [the GEFS request](requests/ensemble_members.json), both bounds select 00 UTC. Keep members explicit. Group by valid time, report how many members are present, and compute the maximum minus minimum only for a complete group. The result describes just those four members.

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
