# 🌿 Stillwater: Data Reliability Monitor

Upload a CSV and find out whether you can trust it. Built with Python, Streamlit and pandas.

## Features
- Health score out of 100 with a target you choose, and a trend over runs
- Checks for missing values, duplicates, wrong types, ranges, allowed categories and outliers
- Schema drift, row count changes and data freshness
- Editable rules, issue acknowledgement and CSV issue reports
- History backup and restore

## Project structure
| File | Purpose |
|---|---|
| `.streamlit/config.toml` | Pastel theme and upload limit |
| `app.py` | User interface |
| `core.py` | Quality checks |
| `requirements.txt` | Dependencies |
| `.gitignore` | Files kept out of Git |

## Run in VS Code
Needs Python 3.10 or newer. Open this folder, then in the terminal:

```bash
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

The app opens at http://localhost:8501. Click **Try sample data** for a demo.

## Push to GitHub
Create an empty repository on github.com, then:

```bash
git init
git add .
git commit -m "Add Stillwater data monitor"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPO.git
git push -u origin main
```

## Deploy
1. Sign in at https://share.streamlit.io with GitHub.
2. Create an app, pick your repository, branch `main` and file `app.py`.
3. Click **Deploy**.

GitHub Pages cannot run this version because it needs Python.

## Good to know
- History lives in the browser session and is lost on refresh. Use **Backup and restore** to keep it.
- There are no logins, database connections or scheduled alerts yet.
- Don't upload sensitive data to a public deployment.
