"""Replay a single forecast series. Demo uses only the bundled NOAA GFS wind sample."""

import argparse
import csv
import math
from datetime import datetime, timedelta, timezone
from pathlib import Path
from statistics import mean


def utc(stamp):
    if stamp.endswith("Z"):
        stamp = stamp[:-1] + "+00:00"
    value = datetime.fromisoformat(stamp)
    if value.tzinfo is None:
        raise ValueError("Include a UTC offset on every timestamp")
    return value.astimezone(timezone.utc)


def snapshot(rows, deadline, targets, *, delay_minutes=None, exact_run=None):
    """Return one run and its rows in target order. Inputs are ISO timestamp strings.

    Supply one site, model, member and variable set. By default each row needs
    available_at. A delay scenario replaces those times with run + delay.
    """
    cutoff = utc(deadline)
    required = [utc(t) for t in targets]
    target_set = set(required)
    if not required or len(target_set) != len(required):
        raise ValueError("Supply distinct target times")
    requested = utc(exact_run) if exact_run is not None else None
    if delay_minutes is not None and delay_minutes < 0:
        raise ValueError("Delay cannot be negative")

    eligible = {}
    for row in rows:
        run = utc(row["forecasted_at"])
        valid = utc(row["forecasted_time"])
        if run > cutoff or valid not in target_set or (requested is not None and run != requested):
            continue
        if valid < run:
            raise ValueError("Forecast target precedes initialization")
        if delay_minutes is None:
            if not row.get("available_at"):
                raise ValueError("Missing available_at. Supply delivery times or a delay scenario.")
            ready = utc(row["available_at"])
        else:
            ready = run + timedelta(minutes=delay_minutes)
        if ready < run:
            raise ValueError("Delivery precedes initialization")
        if ready > cutoff:
            continue
        series = eligible.setdefault(run, {})
        if valid in series:
            raise ValueError(f"Duplicate row for run {run} at {valid}")
        series[valid] = row

    if not eligible:
        raise ValueError("No matching run with data available by the deadline")
    run = max(eligible)
    missing = [t.isoformat() for t in required if t not in eligible[run]]
    if missing:
        raise ValueError(f"Incomplete run {run}. Missing or late targets: {', '.join(missing)}")
    selected = [eligible[run][t] for t in required]
    for key in ("lat", "lon", "model", "dataset", "member"):
        if len({row.get(key) for row in selected}) > 1:
            raise ValueError(f"Mixed {key} values in one forecast series")
    return run, selected


def speed(row):
    value = math.hypot(float(row["u10_ms"]), float(row["v10_ms"]))
    if not math.isfinite(value):
        raise ValueError("Invalid 10 m wind component")
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--delays", nargs=2, type=int, default=[90, 150], metavar=("A", "B"),
                        help="Two assumed delivery delays in minutes")
    args = parser.parse_args()
    sample = Path(__file__).resolve().parents[1] / "assets" / "montevideo-wind.csv"
    with sample.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    deadline = "2026-12-10T20:00:00Z"
    targets = [f"2026-12-11T{hour:02}:00:00Z" for hour in range(0, 24, 3)]
    print(f"GFS 10 m wind near Montevideo | decision {deadline}")
    forecasts = []
    for minutes in args.delays:
        try:
            run, selected = snapshot(rows, deadline, targets, delay_minutes=minutes)
        except ValueError as exc:
            parser.error(str(exc))
        print(f"Assumed {minutes} min delay -> {run:%Y-%m-%d %H:%M} UTC run")
        forecasts.append([speed(row) for row in selected])

    changes = []
    print("Target UTC            A m/s   B m/s   A-B m/s")
    for target, a, b in zip(targets, *forecasts):
        print(f"{target}  {a:5.2f}   {b:5.2f}   {a-b:+6.2f}")
        changes.append(abs(a - b))
    print(f"Mean absolute change {mean(changes):.2f} m/s across {len(changes)} targets")
    print(f"Largest absolute change {max(changes):.2f} m/s at {targets[changes.index(max(changes))]}")


if __name__ == "__main__":
    main()
