import pandas as pd

def build_profiles(df: pd.DataFrame) -> pd.DataFrame:
    grp = df.groupby("user_id")
    stats = grp["amount_usd"].agg(["count", "mean", "std", "min", "max"]).reset_index()
    stats = stats.rename(columns={
        "count": "tx_count",
        "mean": "amt_mean",
        "std": "amt_std",
        "min": "amt_min",
        "max": "amt_max",
    })
    known_wallets = grp["receiver_wallet"].agg(lambda s: list(sorted(set(s)))).reset_index().rename(columns={"receiver_wallet":"known_receiver_wallets"})
    known_cryptos = grp["crypto_type"].agg(lambda s: list(sorted(set(s)))).reset_index().rename(columns={"crypto_type":"known_crypto_types"})
    known_ips = grp["location_ip"].agg(lambda s: list(sorted(set(s)))).reset_index().rename(columns={"location_ip":"known_ips"})
    prof = stats.merge(known_wallets, on="user_id").merge(known_cryptos, on="user_id").merge(known_ips, on="user_id")
    prof["amt_std"] = prof["amt_std"].fillna(0.0)
    return prof
