"""Portable ridge-regression model fitted to borrower reference scores."""
import json
import math
from pathlib import Path

MODEL = Path(__file__).resolve().parents[2] / "credit_model.json"
FEATURES = ("cash_flow_stability", "spending_discipline", "balance_survival", "savings_retention", "shock_absorption")


def load_model(path=MODEL):
    if not path.exists():
        return None
    model = json.loads(path.read_text(encoding="utf-8"))
    if (model.get("version") != 1 or model.get("features") != list(FEATURES)
            or len(model.get("weights", [])) != len(FEATURES)
            or not all(math.isfinite(v) for v in [model["intercept"], *model["weights"]])):
        raise ValueError("Invalid credit_model.json. Retrain the reference-score model.")
    return model


def predict(model, components):
    estimate = model["intercept"] + sum(
        weight * components[name]["score"] for name, weight in zip(FEATURES, model["weights"])
    )
    return round(min(900, max(300, estimate)))
