"""Train with python -m src.model.train transactions.csv labels.csv"""
import argparse
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.model_selection import train_test_split

from src.model.score import FEATURES, MODEL
from src.portfolio import assess, read_batch


def train(transactions, labels, output=MODEL):
    with transactions.open("rb") as stream:
        rows = assess(read_batch([(transactions.name, stream)]))
    features = pd.DataFrame([{name: r["components"][name]["score"] for name in FEATURES}
                             for r in rows], index=[r["user_id"] for r in rows])
    target = pd.read_csv(labels, dtype={"user_id": str}, keep_default_na=False).set_index("user_id")
    target.index = target.index.str.strip()
    scores = pd.to_numeric(target["credit_score"], errors="raise")
    if (not scores.index.is_unique or not scores.between(300, 900).all()
            or set(scores.index) != set(features.index)):
        raise ValueError("Supply exactly one 300-900 reference score for every borrower.")
    if len(scores) < 20 or scores.nunique() < 2:
        raise ValueError("Training requires at least 20 borrowers and varied reference scores.")
    x_train, x_test, y_train, y_test = train_test_split(
        features, scores.loc[features.index], test_size=0.25, random_state=42)
    reg = Ridge().fit(x_train, y_train)
    mae = np.abs(np.clip(reg.predict(x_test), 300, 900) - y_test).mean()
    baseline = np.abs(y_train.median() - y_test).mean()
    print(f"Held-out borrowers: {len(y_test)} | MAE: {mae:.2f} points | Median baseline: {baseline:.2f}")
    reg.fit(features, scores.loc[features.index])
    payload = dict(version=1, features=FEATURES, weights=reg.coef_.tolist(),
                   intercept=reg.intercept_, holdout_mae=mae, holdout_borrowers=len(y_test))
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=output.parent, delete=False) as tmp:
        json.dump(payload, tmp, allow_nan=False)
    os.replace(tmp.name, output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("transactions", type=Path)
    parser.add_argument("labels", type=Path)
    args = parser.parse_args()
    train(args.transactions, args.labels)
