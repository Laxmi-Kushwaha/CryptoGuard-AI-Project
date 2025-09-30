from pydantic import BaseModel
from typing import Optional

class Transaction(BaseModel):
    transaction_id: str
    user_id: str
    timestamp: Optional[str]
    crypto_type: str
    amount_usd: float
    sender_wallet: str
    receiver_wallet: str
    transaction_type: str
    location_ip: str

class ScoreResponse(BaseModel):
    transaction_id: str
    anomaly_score: float
    flagged: bool
    reasons: str
