import pandas as pd
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
DATA_DIR = BASE / "data" / "sample"

_profiles_df = None
_threat_df = None

def load_profiles():
    global _profiles_df
    if _profiles_df is None:
        p = DATA_DIR / "transactions_train.csv"
        if p.exists():
            df = pd.read_csv(p)
            from scorer.profiles import build_profiles
            _profiles_df = build_profiles(df)
        else:
            _profiles_df = pd.DataFrame()
    return _profiles_df

def load_threats():
    global _threat_df
    if _threat_df is None:
        p = DATA_DIR / "threat_intel.csv"
        if p.exists():
            _threat_df = pd.read_csv(p)
        else:
            _threat_df = pd.DataFrame()
    return _threat_df
