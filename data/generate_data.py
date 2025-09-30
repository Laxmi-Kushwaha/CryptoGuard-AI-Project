cd "/c/CryptoGuard AI Project"
mkdir -p data
cat > data/generate_data.py << 'PY'
import pandas as pd
import uuid, random
from datetime import datetime, timedelta
from pathlib import Path

users = ["U101","U102","U103"]
cryptos = ["BTC","ETH","SOL"]
known_exchanges = ["EX_A","EX_B","EX_C"]
known_merchants = ["M_A","M_B","M_C"]
user_amount_profiles = {"U101":{"mu":1200,"sigma":350},"U102":{"mu":2600,"sigma":400},"U103":{"mu":300,"sigma":120}}

def wallet(prefix): return f"{prefix}_{uuid.uuid4().hex[:8]}"

def gen_train(n_days=14):
    rows=[]; start=datetime.now()-timedelta(days=n_days)
    for d in range(n_days):
        day=start+timedelta(days=d)
        for u in users:
            self_w1=f"{u}_W1"; self_w2=f"{u}_W2"
            known={self_w1,self_w2,random.choice(known_exchanges),random.choice(known_merchants)}
            for _ in range(random.randint(3,7)):
                ts=day+timedelta(minutes=random.randint(0,60*24))
                amt=max(10, random.gauss(user_amount_profiles[u]["mu"], user_amount_profiles[u]["sigma"]))
                rows.append({"transaction_id":f"T_{uuid.uuid4().hex[:10]}","user_id":u,"timestamp":ts.strftime("%Y-%m-%d %H:%M:%S)","crypto_type":random.choice(cryptos if u!='U103' else ['SOL','ETH']),"amount_usd":round(float(amt),2),"sender_wallet":self_w1,"receiver_wallet":random.choice(list(known)),"transaction_type":"send","location_ip":f"10.0.{users.index(u)}.{random.choice([5,6])}"})
    return pd.DataFrame(rows)

def gen_new(n=60):
    rows=[]; start=datetime.now()
    for _ in range(n):
        u=random.choice(users)
        ts=start+timedelta(minutes=random.randint(0,60*24))
        r=random.random()
        if r<0.15: amt=user_amount_profiles[u]["mu"]*random.uniform(4.0,10.0)
        elif r<0.25: amt=max(1,user_amount_profiles[u]["mu"]*random.uniform(0.01,0.2))
        else: amt=max(10, random.gauss(user_amount_profiles[u]["mu"], user_amount_profiles[u]["sigma"]))
        recv = wallet("NEW") if random.random()<0.2 else random.choice([f"{u}_W2", random.choice(known_exchanges), random.choice(known_merchants)])
        ct = random.choice(cryptos) if random.random()<0.85 else "XMR"
        ip = f"203.0.113.{random.randint(1,254)}" if random.random()<0.2 else f"10.0.{users.index(u)}.{random.choice([5,6])}"
        rows.append({"transaction_id":f"N_{uuid.uuid4().hex[:10]}","user_id":u,"timestamp":ts.strftime("%Y-%m-%d %H:%M:%S)","crypto_type":ct,"amount_usd":round(float(amt),2),"sender_wallet":f"{u}_W1","receiver_wallet":recv,"transaction_type":"send","location_ip":ip})
    # inject some bad wallets up top
    for i,w in enumerate(["MIXER_X","SCAM_X","RANSOM_ADDR_1"]):
        if i<len(rows): rows[i]["receiver_wallet"]=w
    return pd.DataFrame(rows)

if __name__=="__main__":
    out=Path("data/sample"); out.mkdir(parents=True, exist_ok=True)
    gen_train(14).to_csv(out/"transactions_train.csv", index=False)
    gen_new(60).to_csv(out/"transactions_new.csv", index=False)
    pd.DataFrame([
        {"indicator":"wallet","value":"MIXER_X","severity":"high","reason":"Known mixing service"},
        {"indicator":"wallet","value":"SCAM_X","severity":"critical","reason":"Fraud ring hub"},
        {"indicator":"wallet","value":"RANSOM_ADDR_1","severity":"critical","reason":"Ransomware"},
    ]).to_csv(out/"threat_intel.csv", index=False)
    print("Sample data saved to data/sample/")
PY

# run it
python "data/generate_data.py"
