from fastapi import FastAPI, HTTPException
from typing import List
import pandas as pd
from api.deps import load_profiles, load_threats
from api.models import Transaction, ScoreResponse
from scorer.scoring import score_batch

app = FastAPI(title="CryptoGuard POC API")

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/score", response_model=List[ScoreResponse])
def score_transactions(txs: List[Transaction]):
    profiles = load_profiles()
    threats = load_threats()
    try:
        df = pd.DataFrame([t.dict() for t in txs])
        out = score_batch(df, profiles, threats)
        resp = []
        for _, r in out.iterrows():
            resp.append(ScoreResponse(
                transaction_id=r["transaction_id"],
                anomaly_score=float(r["anomaly_score"]),
                flagged=bool(r["flagged"]),
                reasons=str(r["reasons"])
            ))
        return resp
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
