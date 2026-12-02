"""Shared CSV ingestion and borrower-level scoring for Flowfin."""
from pathlib import Path

import numpy as np
import pandas as pd

from src.features.formula_scorer import FormulaScorer
from src.model.score import load_model, predict

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT / "data/raw/transactions.csv"
BANDS = ("Poor", "Fair", "Good", "Excellent")


def read_batch(files):
    frames = []
    anonymous = set()
    explicit = set()
    for name, stream in files:
        try:
            df = pd.read_csv(stream, dtype=str, keep_default_na=False, encoding="utf-8-sig")
            df.columns = df.columns.str.strip().str.lower()
            if not df.columns.is_unique:
                raise ValueError("Duplicate column names")
            required = {"amount", "balance", "type"}
            if missing := required.difference(df.columns):
                raise ValueError("Missing columns: " + ", ".join(sorted(missing)))
            if df.empty:
                raise ValueError("No transactions")
            df["type"] = df["type"].str.strip().str.lower()
            invalid = ~df["type"].isin(["credit", "debit"])
            for col in ["amount", "balance"]:
                df[col] = pd.to_numeric(df[col], errors="coerce").astype(float)
                invalid |= ~np.isfinite(df[col]) | (df[col].abs() > 1e15)
            if "user_id" not in df:
                borrower = Path(name).stem
                if borrower in anonymous:
                    raise ValueError("Repeated filename without user_id")
                anonymous.add(borrower)
                df["user_id"] = borrower
            else:
                df["user_id"] = df["user_id"].str.strip()
                explicit.update(df["user_id"].unique())
            invalid |= df["user_id"].eq("")
            if invalid.any():
                raise ValueError(f"Invalid type, amount, balance or user_id at data row {np.flatnonzero(invalid)[0]+1}")
            df["amount"] = df["amount"].abs()
            frames.append(df[[c for c in ("user_id","type","amount","balance","category","txn_id") if c in df]])
        except (ValueError, UnicodeError, pd.errors.ParserError) as exc:
            raise ValueError(f"{name}: {exc}") from exc
    if not frames:
        raise ValueError("Select at least one CSV")
    data = pd.concat(frames, ignore_index=True)
    if anonymous & explicit:
        raise ValueError("Filename overlaps a borrower ID. Supply explicit user_id values.")
    if "txn_id" in data:
        data["txn_id"] = data["txn_id"].fillna("").str.strip()
        known = data["txn_id"].ne("")
        if data.loc[known].duplicated(["user_id","txn_id"]).any():
            raise ValueError("Duplicate transaction ID for the same borrower across imported rows")
    # Statement order is authoritative, including across sequential file parts.
    data["txn_id"] = np.arange(len(data))
    return data


def assess(data, model=None):
    scorer = FormulaScorer()
    rows = []
    for borrower, group in data.groupby("user_id", sort=False):
        result = scorer.score(group)
        if model is not None:
            result["credit_score"] = predict(model, result["components"])
        score = result["credit_score"]
        band = BANDS[int(score >= 550) + int(score >= 650) + int(score >= 750)]
        rows.append(dict(user_id=borrower, transactions=len(group), risk_level=band, **result))
    return rows


def scoring_mode(model):
    return "Reference-score regression" if model else "Transaction scorecard"
