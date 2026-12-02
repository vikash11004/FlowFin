# Flowfin

Flowfin scores each borrower in a transaction portfolio on a 300–900 scale. The dashboard opens with the bundled sample and runs independently of the API.

## Run locally

From the repository root, using Python 3.11 or 3.12 on Windows:

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\quickstart.ps1
```

On macOS or Linux, install the requirements in an activated virtual environment and run `python quickstart.py`. Open the local URL printed by Streamlit.

## Import a portfolio

Open **Import transaction files**, download the template or select multiple UTF-8 CSVs, then choose **Import and score**. Include `type` (credit or debit), `amount` and the post-transaction `balance`. Use a consistent currency per borrower. The transaction type determines direction, so signed amounts are accepted. Negative balances are valid.

Use `user_id` to group rows across files. A file without that column represents one borrower named after the file. Optional `category` informs spending discipline. Optional `txn_id` detects overlapping transactions for a borrower. Put rows in oldest-first order and select file parts in chronological order. Without transaction IDs overlapping rows cannot be detected. A rejected batch leaves the current portfolio available. Imports run in memory and last for the browser session.

Use the overview to search or export borrower scores. Borrower detail shows component explanations, balances and statement rows.

## Scoring and model training

The default scorecard weights cash-flow stability (30%), spending discipline (25%), balance survival (25%), savings retention (10%) and shock absorption (10%). The bundled data contains transactions without independent reference scores or repayment outcomes. The scorecard is an experimental estimate. Its predictive accuracy for lending decisions has not been established.

For supervised learning, supply a transaction file and a second CSV with exactly one `user_id,credit_score` row per borrower. Scores must be on the 300–900 scale. Use reference scores from an independent source and transaction histories available as of the label date. From the project root:

```powershell
.\.venv\Scripts\python -m src.model.train transactions.csv labels.csv
```

Training uses five borrower-level scorecard inputs, requires at least 20 borrowers with varying labels, and prints held-out mean absolute error alongside a median baseline. It then fits ridge regression on all labeled borrowers and writes `credit_model.json` atomically. New imports automatically use this artifact. The model estimates the supplied reference score. It does not estimate default probability. Review holdout error and validation on later borrowers before relying on a trained model.

## HTTP API

Run `python -m uvicorn src.api.app:app` in the environment. Interactive docs are at `http://127.0.0.1:8000/docs`.

- `POST /batch` takes repeated multipart `files` fields and returns one score per borrower.
- `POST /full-pipeline` takes one multipart `file`. Single-borrower responses also expose the score at the top level.
- `POST /upload` returns a batch ID and a cookie. Use either with `POST /credit-score` to retrieve that batch. A single API process retains its latest 32 results until eviction or restart. Use the stateless batch endpoint for multi-worker deployments.
- `GET /health` identifies the scoring method.

Run `python -m unittest test_portfolio` for the import, scoring and supervised-model regression checks.
