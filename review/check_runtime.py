"""Recalculate the archived runtime table without native code or raw geometry."""
import csv
import math
from collections import defaultdict
from pathlib import Path
from statistics import median

RESULTS = Path(__file__).resolve().parents[1] / "ccd-ml" / "results"
EXPERIMENTS = {
    "early": "test-times.csv",
    "deep": "deep-test-times.csv",
    "strategy": "strategy-test-times.csv",
}
SCENES = {"golf-ball", "puffer-ball", "rod-twist"}
SUBSETS = {"full": 2048, "hard": 205}
FIXED = ("B0", "B3", "B5", "B6")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_csv(name):
    with (RESULTS / name).open(newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def recalculate(filename):
    rows = read_csv(filename)
    measurements = {}
    methods = set()
    for row in rows:
        scene, subset, method = row["scene"], row["subset"], row["method"]
        round_id = int(row["round"])
        key = scene, subset, method, round_id
        require(scene in SCENES and subset in SUBSETS, f"Unexpected panel: {key}")
        require(int(row["n"]) == SUBSETS[subset], f"Unexpected query count: {key}")
        require(round_id in range(8), f"Unexpected round: {key}")
        require(key not in measurements, f"Duplicate measurement: {key}")
        loops, ns = int(row["loops"]), int(row["ns"])
        require(loops > 0 and ns > 0, f"Invalid timing: {key}")
        measurements[key] = ns / loops / 1e6
        methods.add(method)

    expected = {
        (scene, subset, method, r)
        for scene in SCENES for subset in SUBSETS
        for method in methods for r in range(8)
    }
    require(measurements.keys() == expected, f"Incomplete timing panel: {filename}")
    require(set(FIXED) <= methods, f"Missing fixed comparator: {filename}")

    # Round zero is warm-up. Normalize loops before pooling scenes.
    result = {}
    for scene in ["pooled", *sorted(SCENES)]:
        members = sorted(SCENES) if scene == "pooled" else [scene]
        for subset in SUBSETS:
            times = {
                method: [
                    sum(measurements[s, subset, method, r] for s in members)
                    for r in range(1, 8)
                ]
                for method in sorted(methods)
            }
            best = min(FIXED, key=lambda method: median(times[method]))
            for method, values in times.items():
                def ratios(reference):
                    return [a / b for a, b in zip(values, times[reference])]

                paired = ratios("B6")
                result[scene, subset, method] = {
                    "ms": median(values),
                    "ratio_B6": median(paired),
                    "min_B6": min(paired),
                    "max_B6": max(paired),
                    "ratio_B0": median(ratios("B0")),
                    "best_fixed": best,
                    "ratio_best_fixed": median(ratios(best)),
                }
    return result, len(rows)


def main():
    saved = {}
    for row in read_csv("runtime-summary.csv"):
        key = row["experiment"], row["scene"], row["subset"], row["method"]
        require(key not in saved, f"Duplicate summary row: {key}")
        saved[key] = row

    count = raw_count = 0
    for experiment, filename in EXPERIMENTS.items():
        calculated, n = recalculate(filename)
        raw_count += n
        for panel, values in calculated.items():
            key = (experiment, *panel)
            require(key in saved, f"Missing summary row: {key}")
            row = saved.pop(key)
            for column, value in values.items():
                equal = (
                    row[column] == value if isinstance(value, str)
                    else math.isclose(float(row[column]), value, rel_tol=1e-10, abs_tol=1e-10)
                )
                require(equal, f"Mismatch: {key}, {column}: {row[column]} vs {value}")
            count += 1

    require(not saved, "Unexpected rows in the archived summary")
    print(f"Matched {count} runtime summary rows from {raw_count} saved timings.")
    print("Round 0 excluded; seven paired rounds per panel.")
    print("This checks the timing aggregation, not the original solver execution.")


if __name__ == "__main__":
    main()
