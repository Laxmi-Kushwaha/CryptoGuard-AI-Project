from typing import Tuple, List
import pandas as pd

SEVERITY_MAP = {"low": 0.1, "medium": 0.2, "high": 0.35, "critical": 0.5}

def score_transaction(tx: dict, profiles_df: pd.DataFrame, threat_df: pd.DataFrame, z_thresh: float = 2.5) -> Tuple[float, List[str]]:
    u = tx.get("user_id")
    prof = profiles_df[profiles_df["user_id"] == u]
    reasons = []
    score = 0.0

    if prof.empty:
        reasons.append("No historical profile for user")
        return 0.85, reasons

    p = prof.iloc[0]
    mean = float(p["amt_mean"])
    std = float(p["amt_std"]) if p["amt_std"] is not None else 0.0
    amt = float(tx.get("amount_usd", 0.0))

    if std > 1e-6:
        z = abs((amt - mean) / std)
        if z >= z_thresh:
            score += 0.45
            reasons.append(f"Amount z-score {z:.2f} >= {z_thresh} (amt={amt}, mean={mean:.2f}, std={std:.2f})")
    else:
        if (amt > p["amt_max"] * 1.5) or (amt < max(1, p["amt_min"] * 0.5)):
            score += 0.35
            reasons.append(f"Amount outside historical min/max (amt={amt}, min={p['amt_min']}, max={p['amt_max']})")

    if tx.get("receiver_wallet") not in set(p["known_receiver_wallets"]):
        score += 0.25
        reasons.append(f"New receiver wallet: {tx.get('receiver_wallet')}")

    if tx.get("crypto_type") not in set(p["known_crypto_types"]):
        score += 0.15
        reasons.append(f"New crypto type for user: {tx.get('crypto_type')}")

    if tx.get("location_ip") not in set(p["known_ips"]):
        score += 0.25
        reasons.append(f"New IP for user: {tx.get('location_ip')}")

    if not threat_df.empty and tx.get("receiver_wallet") in set(threat_df.loc[threat_df["indicator"]=="wallet", "value"]):
        sev = threat_df.loc[(threat_df["indicator"]=="wallet") & (threat_df["value"]==tx.get("receiver_wallet")), "severity"].iloc[0]
        score += SEVERITY_MAP.get(sev, 0.3)
        reasons.append(f"Threat intel match: {tx.get('receiver_wallet')} (severity={sev})")

    score = min(1.0, score)
    return round(score, 3), reasons

def score_batch(df: pd.DataFrame, profiles_df: pd.DataFrame, threat_df: pd.DataFrame, flag_threshold: float = 0.5) -> pd.DataFrame:
    rows = []
    for _, r in df.iterrows():
        tx = r.to_dict()
        score, reasons = score_transaction(tx, profiles_df, threat_df)
        rows.append({**tx, "anomaly_score": score, "flagged": score >= flag_threshold, "reasons": "; ".join(reasons) if reasons else "—"})
    out = pd.DataFrame(rows)
    return out.sort_values(["flagged","anomaly_score"], ascending=[False, False])
