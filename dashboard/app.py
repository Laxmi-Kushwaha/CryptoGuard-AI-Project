import streamlit as st
import pandas as pd
import requests

st.set_page_config(page_title="CryptoGuard AI POC", layout="wide")
st.title("CryptoGuard AI - Investigation Dashboard (POC)")

API_BASE = st.sidebar.text_input("API Base URL", value="http://localhost:8000")

st.sidebar.header("Actions")
if st.sidebar.button("Load local sample CSVs"):
    try:
        st.session_state["train"] = pd.read_csv("data/sample/transactions_train.csv")
        st.session_state["new"] = pd.read_csv("data/sample/transactions_new.csv")
        st.session_state["threat"] = pd.read_csv("data/sample/threat_intel.csv")
        st.success("Loaded sample CSVs.")
    except Exception as e:
        st.error(f"Failed to load CSVs: {e}")

if st.sidebar.button("Score sample new transactions via API"):
    if "new" not in st.session_state:
        st.sidebar.error("Load sample CSVs first")
    else:
        try:
            txs = st.session_state["new"].head(30).to_dict(orient="records")
            resp = requests.post(API_BASE + "/score", json=txs, timeout=30)
            resp.raise_for_status()
            st.session_state["results"] = pd.DataFrame(resp.json())
        except Exception as e:
            st.sidebar.error(f"API error: {e}")

if "results" in st.session_state:
    st.subheader("Scored Results")
    df = st.session_state["results"].sort_values(["flagged","anomaly_score"], ascending=[False, False])
    st.dataframe(df, use_container_width=True)
    st.download_button("Download scored CSV", df.to_csv(index=False), file_name="scored.csv")

if "train" in st.session_state:
    st.subheader("Train sample preview")
    st.dataframe(st.session_state["train"].head(50), use_container_width=True)
