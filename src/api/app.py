"""Flowfin API. Run with python -m uvicorn src.api.app:app."""
from collections import OrderedDict
from pathlib import Path
import secrets
import sys
from threading import Lock

from fastapi import Cookie, FastAPI, File, HTTPException, Response, UploadFile

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.portfolio import assess, load_model, read_batch, scoring_mode

app = FastAPI(title="Flowfin Credit Scoring", version="2.0")
recent = OrderedDict()
lock = Lock()


def report(files):
    try:
        data = read_batch([(f.filename or "statement.csv", f.file) for f in files])
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    model = load_model()
    return dict(method=scoring_mode(model), transactions=len(data), borrowers=assess(data, model))


def score_response(result):
    if len(result["borrowers"]) == 1:
        row = result["borrowers"][0]
        return dict(**result, **{k:v for k,v in row.items() if k != "transactions"},
                    explanation=" ".join(c["explanation"] for c in row["components"].values()))
    return result


@app.get("/")
@app.get("/health")
def health():
    model = load_model()
    return dict(status="healthy", model_loaded=model is not None, method=scoring_mode(model))


@app.post("/batch")
def batch(files: list[UploadFile] = File(...)):
    return report(files)


@app.post("/full-pipeline")
def pipeline(file: UploadFile = File(...)):
    return score_response(report([file]))


@app.post("/upload")
def upload(response: Response, file: UploadFile = File(...)):
    result = report([file])
    token = secrets.token_urlsafe(32)
    with lock:
        recent[token] = result
        if len(recent) > 32:
            recent.popitem(last=False)
    response.set_cookie("batch_id", token, httponly=True, samesite="strict")
    return dict(status="success", batch_id=token, transactions=result["transactions"])


@app.post("/credit-score")
def credit_score(batch_id: str | None = None, cookie: str | None = Cookie(None, alias="batch_id")):
    with lock:
        result = recent.get(batch_id or cookie)
    if result is None:
        raise HTTPException(404, "Upload the statement first or supply a current batch_id.")
    return score_response(result)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
