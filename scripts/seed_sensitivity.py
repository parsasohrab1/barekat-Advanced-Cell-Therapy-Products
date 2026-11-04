"""Seed-sensitivity check for the TRL-5 model criteria.

The committed validation uses one fixed seed per cohort. This script repeats the model
validation with N fresh seeds (development cohort and both independent cohorts) and reports
how often each pre-specified criterion (M1-M6) passes. Synthetic data only.

Usage: python scripts/seed_sensitivity.py --reps 30 --out docs/validation/seed_sensitivity.json
"""

from __future__ import annotations

import argparse
import json
import tempfile

import joblib
import numpy as np

from barekat_cell_therapy.data.synthetic import generate_cell_therapy_data
from barekat_cell_therapy.ml.trainer import train_response_model
from barekat_cell_therapy.validation.criteria import MODEL_CRITERIA
from barekat_cell_therapy.validation.model_validation import COHORTS, DEV, _metrics

VALUE = {
    "M1": lambda m: m["auc"],
    "M2": lambda m: m["auc_over_oracle"],
    "M3": lambda m: m["ece"],
    "M4": lambda m: m["brier_minus_baseline"],
    "M5": lambda m: m["balanced_accuracy"],
    "M6": lambda m: m["worst_subgroup_auc"],
}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=30)
    ap.add_argument("--out", default="docs/validation/seed_sensitivity.json")
    a = ap.parse_args()
    vals = {c: {m.id: [] for m in MODEL_CRITERIA} for c in COHORTS}
    for r in range(a.reps):
        off = 1000 * (r + 1)
        with tempfile.TemporaryDirectory() as d:
            dev = generate_cell_therapy_data(DEV["n_patients"], seed=DEV["seed"] + off)
            train_response_model(dev, output_dir=d)
            model = joblib.load(f"{d}/response_predictor_v1.pkl")["model"]
            for name, kw in COHORTS.items():
                kw = dict(kw, seed=kw["seed"] + off)
                m = _metrics(model, generate_cell_therapy_data(**kw))
                for c in MODEL_CRITERIA:
                    vals[name][c.id].append(VALUE[c.id](m))
    out = {"reps": a.reps, "cohorts": {}}
    for name, per in vals.items():
        out["cohorts"][name] = {}
        for c in MODEL_CRITERIA:
            v = np.array(per[c.id])
            ok = [c.check(x) for x in v]
            out["cohorts"][name][c.id] = {
                "threshold": f"{c.op} {c.threshold}",
                "mean": round(float(v.mean()), 4),
                "min": round(float(v.min()), 4),
                "max": round(float(v.max()), 4),
                "pass_rate": round(sum(ok) / len(ok), 3),
            }
    out["all_model_criteria_pass_rate"] = round(
        float(np.mean([all(MODEL_CRITERIA[j].check(vals[n][MODEL_CRITERIA[j].id][i])
                           for n in COHORTS for j in range(len(MODEL_CRITERIA)))
                       for i in range(a.reps)])), 3)
    with open(a.out, "w") as fh:
        json.dump(out, fh, indent=2)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
