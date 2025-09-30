# CryptoGuard AI — Rich POC

This is a runnable POC with:
- FastAPI service (scoring endpoint)
- Streamlit dashboard (investigator UI)
- Synthetic data generator
- Unit tests
- Docker and local run options

See README_CryptoGuard_POC.md (provided separately) for a layman-friendly step-by-step guide.


cryptoguard_project/
├─ api/                     # FastAPI web service
│  ├─ main.py               # API endpoints (/health, /score)
│  ├─ deps.py               # Lazy-load profiles & threat intel from CSVs
│  └─ models.py             # Pydantic request/response models
├─ scorer/                  # “Brain” of the POC
│  ├─ profiles.py           # Build per-user baselines from historical CSV
│  └─ scoring.py            # Score a transaction or a batch + reasons
├─ dashboard/
│  └─ app.py                # Streamlit UI for demo/investigation
├─ data/
│  ├─ sample/               # CSVs used by the API and dashboard
│  │  ├─ transactions_train.csv
│  │  ├─ transactions_new.csv
│  │  └─ threat_intel.csv
│  └─ generate_data.py      # (optional) script to regenerate synthetic CSVs
├─ tests/
│  ├─ test_scoring.py       # Unit test for scorer
│  └─ test_api.py           # Unit test for API /health
├─ requirements.txt         # Known-good pins (Python 3.11)
├─ requirements-py313.txt   # Modern pins (Python 3.13)
├─ Dockerfile               # Container build (optional)
├─ docker-compose.yml       # One-command run of API + dashboard (optional)
├─ run_local_api.sh/.bat    # Convenience launchers (optional)
└─ run_local_dashboard.sh/.bat
