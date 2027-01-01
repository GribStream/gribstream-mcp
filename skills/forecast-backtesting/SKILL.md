---
name: forecast-backtesting
description: Replay archived weather forecasts at a decision deadline, compare model runs for the same valid hour, or check a weather backtest for look-ahead bias. Use with local forecast rows or GribStream MCP for exact runs and historical cutoffs. Skip routine current weather and financial forecasting.
license: MIT
---

# Backtest a weather forecast

Start with the user's data and decision rule. For a worked example without an account, run `python3 scripts/replay.py` relative to this skill directory. It uses only Python's standard library and the bundled [NOAA GFS wind sample](assets/montevideo-wind.csv). No network or MCP connection is needed.

## Reconstruct the decision

1. Fix the location, model, variables, units, members, decision deadline and expected target timestamps before selecting rows. Use explicit time zones. For a local calendar day, convert each midnight to UTC separately to account for daylight saving.
2. Keep **initialization** (`forecasted_at`), **target** (`forecasted_time`) and **availability** distinct. Lead time is target minus initialization. A forecast issued before the deadline may still have arrived too late.
3. Prefer the time each required input actually reached the decision system. Use the last arrival across required inputs. Without logs, state the assumed delay and test sensitivity when useful. A run qualifies under a fixed delay if `initialization + delay <= deadline`. Preserve any stricter user cutoff.
4. For a single-run decision, choose the latest eligible initialization and check every target against it. Report missing cycles, late inputs, duplicates and gaps. Never fill a gap from another run silently. If fallback is part of the user's policy, identify the older run and why it was used. For an exact cycle, report absence if unavailable.
5. Compare revisions at identical target times, sites, fields and members. Keep both timestamps in storage keys. To score accuracy, pair with independent observations at matching units, sites and intervals, report coverage and score only matched pairs. Without observations, describe changes or sensitivity.

## Replay a delivery delay offline

A desk near Montevideo freezes inputs at 20 UTC on December 10, 2026 for eight three-hourly targets on December 11. The 18 UTC GFS run makes the deadline with a 90-minute delay and misses it with 150 minutes. Compute 10 m speed as `hypot(u10_ms, v10_ms)` before rounding. The mean absolute change is 0.47 m/s. The [source data](https://gribstream.com/ai/montevideo-wind.csv) cover 35° S, 56.25° W. Try `python3 scripts/replay.py --delays 120 121` to test the boundary.

For another series, reuse `snapshot` in [replay.py](scripts/replay.py). Pass rows for **one** location, model, member and variable set. Supply ISO timestamps with offsets for the deadline and explicit targets. Each row needs `forecasted_at`, `forecasted_time` and a user-supplied `available_at` from delivery logs. Passing `delay_minutes` instead models a scenario and overrides logged arrivals. Set `exact_run` to require a particular initialization. The helper returns the selected UTC run and rows in target order. Check the expected cycle list against the supplied runs first. The helper cannot detect a completely absent cycle or verify the units of input fields.

## Build a GribStream request when needed

Use the existing connection or [setup instructions](https://gribstream.com/ai). Consult the [query guide](https://gribstream.com/skills/gribstream-query.md) for selector and output details. Both JSON files below are complete arguments for the public `gribstream_validate_request` tool. If MCP is unavailable, give the proposed payload and identify what remains unverified.

- **Exact initialization or revisions** — Use `runs`. Its `timesList` selects run times. Alternatively both `forecastedFrom` and `forecastedUntil` are inclusive. [Denver example](assets/denver-run.json) selects December 20, 2022 at 18 UTC and lead 30h for December 22 at 00 UTC. To include the next run in one call, add `2022-12-21T00:00:00Z` to `request.timesList`, remove both lead bounds and set `request.validTime.timesList` to `["2022-12-22T00:00:00Z"]`. Use `request.leadTimes` only for specified offsets. Check both returned timestamps. [DuckDB example](https://github.com/GribStream/python-client/blob/main/examples/gfs_revisions.py) preserves all twelve revisions and finds two freezing crossings.
- **Latest eligible forecast per target** — Use `timeseries`. Here `timesList` selects valid times. A range includes `fromTime` and excludes `untilTime`. [Houston example](assets/houston-day.json) requests April 4, 2026 UTC through the next midnight. Expect 24 distinct hourly targets including 23 UTC. `asOf` caps initialization at April 3 at 18 UTC. Earlier cycles may supply individual hours. Check `forecasted_at` per row. This cutoff alone cannot prove delivery.
- **Validate first** — Resolve dataset-specific selectors with `gribstream_get_parameter` or `gribstream_resolve_shared_parameter`, then validate the adapted request. Validation checks shape and selectors. It does not establish archive coverage or retrieve values. For planning or validation tasks, stop here.
- **Retrieve only when requested** — The OAuth tools `gribstream_query_runs` and `gribstream_query_timeseries` consume credits. Send only `dataset` and `request` to the matching tool. Keep the query bounded to the requested scope. Use OAuth for the connection. Never request raw tokens in chat or publish signed result URLs.

Report the selected run(s), deadline and availability evidence or assumptions, expected and matched targets, exclusions and result with units. Label any sample values separately from retrieved data.
