# Arts by Core9 Instagram AI backend

Phase 1: FastAPI foundation with a health check. No credentials are needed yet.

## Run on your computer (Windows PowerShell, Python 3.11 or newer)

```powershell
py -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt
.venv\Scripts\python -m pytest
.venv\Scripts\python -m uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/health. It should show `{"status":"ok"}`.

## Push to GitHub

Create an empty private repository named `artsbycore9-instagram-ai-backend`
(no README), then run these inside this folder:

```powershell
git init
git add .
git commit -m "Phase 1: FastAPI foundation"
git branch -M main
git remote add origin https://github.com/awais4212/artsbycore9-instagram-ai-backend.git
git push -u origin main
```

## Deploy on Render (free plan)

1. Sign in at https://render.com with GitHub.
2. Choose New, then Blueprint, and select this repository. Render reads `render.yaml`.
3. Confirm the plan shows **Free**, then apply.
4. Open `https://<your-service-address>/health`.

## Free plan limits

- The service sleeps after 15 idle minutes and takes about a minute to wake.
- Local files are lost on restart.
- Do not rely on it for customer replies until it has been tested.
