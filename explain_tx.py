
import sys, pandas as pd
from scorer.profiles import build_profiles

if len(sys.argv) < 2:
    print("Usage: python tools_explain_tx.py <transaction_id>")
    sys.exit(1)

tx_id = sys.argv[1]
train = pd.read_csv("data/sample/transactions_train.csv")
new = pd.read_csv("data/sample/transactions_new.csv")
threat = pd.read_csv("data/sample/threat_intel.csv")
profiles = build_profiles(train)

row = new.loc[new["transaction_id"] == tx_id]
if row.empty:
    print(f"Transaction {tx_id} not found in data/sample/transactions_new.csv")
    sys.exit(1)

r = row.iloc[0].to_dict()
u = r["user_id"]

p = profiles.loc[profiles["user_id"] == u]
if p.empty:
    print(f"No profile for user {u}. Score would be 0.85 (reason: new user).")
    sys.exit(0)

p = p.iloc[0]
contrib = {}
score = 0.0

# Amount z-score
mean, std, amt = float(p["amt_mean"]), float(p["amt_std"] or 0.0), float(r["amount_usd"])
if std > 1e-6:
    z = abs((amt - mean) / std)
    if z >= 2.5:
        contrib["amount_z"] = 0.45
        score += 0.45
        print(f"[amount_z] z={z:.2f} >= 2.5 → +0.45 (mean={mean:.2f}, std={std:.2f}, amt={amt})")
    else:
        print(f"[amount_z] z={z:.2f} < 2.5 → +0.00")
else:
    lo, hi = max(1.0, p["amt_min"]*0.5), p["amt_max"]*1.5
    if not (lo <= amt <= hi):
        contrib["amount_range"] = 0.35
        score += 0.35
        print(f"[amount_range] amt={amt} outside [{lo:.2f},{hi:.2f}] → +0.35")
    else:
        print(f"[amount_range] amt={amt} within [{lo:.2f},{hi:.2f}] → +0.00")

# New wallet
if r["receiver_wallet"] not in set(p["known_receiver_wallets"]):
    contrib["new_wallet"] = 0.25
    score += 0.25
    print(f"[new_wallet] {r['receiver_wallet']} unseen → +0.25")
else:
    print(f"[new_wallet] known → +0.00")

# New crypto
if r["crypto_type"] not in set(p["known_crypto_types"]):
    contrib["new_crypto"] = 0.15
    score += 0.15
    print(f"[new_crypto] {r['crypto_type']} unseen → +0.15")
else:
    print(f"[new_crypto] known → +0.00")

# New IP
if r["location_ip"] not in set(p["known_ips"]):
    contrib["new_ip"] = 0.25
    score += 0.25
    print(f"[new_ip] {r['location_ip']} unseen → +0.25")
else:
    print(f"[new_ip] known → +0.00")

# Threat intel
sev_map = {"low":0.1, "medium":0.2, "high":0.35, "critical":0.5}
ti = threat[(threat["indicator"]=="wallet") & (threat["value"]==r["receiver_wallet"])]
if not ti.empty:
    sev = ti.iloc[0]["severity"]
    bump = sev_map.get(str(sev).lower(), 0.3)
    contrib["threat"] = bump
    score += bump
    print(f"[threat] wallet match ({sev}) → +{bump:.2f}")
else:
    print(f"[threat] no match → +0.00")

score = min(1.0, score)
print("—"*60)
print(f"Transaction: {tx_id}  User: {u}")
print(f"Contributions: {contrib}")
print(f"FINAL anomaly_score: {score:.3f}   FLAGGED: {score >= 0.5}")
