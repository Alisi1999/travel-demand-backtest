"""Empirical 80% forecast intervals from errors observable at each origin."""
import csv
from collections import defaultdict
from pathlib import Path
import numpy as np


def summarize(rows, minimum_history=12):
    groups = defaultdict(list)
    for row in rows:
        groups[(row["model"], int(row["horizon_months"]))].append(row)
    for (model, horizon), observations in sorted(groups.items()):
        errors = []
        covered, widths = [], []
        for row in sorted(observations, key=lambda item: item["last_observed"]):
            observed = [error for target, error in errors if target <= row["last_observed"]]
            error = float(row["actual_thousands"]) - float(row["forecast_thousands"])
            if len(observed) >= minimum_history:
                lower, upper = np.quantile(observed, [.1, .9])
                covered.append(lower <= error <= upper)
                widths.append(upper - lower)
            errors.append((row["target"], error))
        yield [model, horizon, len(errors), round(np.mean([e for _, e in errors]), 3),
               len(covered), round(np.mean(covered), 4), round(np.mean(widths), 3)]


if __name__ == "__main__":
    import sys
    writer = csv.writer(sys.stdout)
    writer.writerow(["model", "horizon_months", "origins", "mean_actual_minus_forecast_thousands",
                     "interval_origins", "coverage", "mean_width_thousands"])
    with Path(__file__).with_name("backtest.csv").open() as handle:
        writer.writerows(summarize(csv.DictReader(handle)))
