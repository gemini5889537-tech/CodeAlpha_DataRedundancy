# CodeAlpha_DataRedundancy
**Live demo**
https://codealpha-dataredundancy-rbch.onrender.com
Cloud app that classifies new data and adds only unique, verified records.

## How it works
1. Input is cleaned (spaces, letter case, +91 prefix) and validated.
2. Same email or phone: **redundant**, rejected.
3. Similar name (85% or more): **possible duplicate**, the user checks it. If it is a different person (false positive), it can be added.
4. Otherwise: **unique**, saved. The database also has UNIQUE constraints.

## Run locally
    pip install -r requirements.txt
    python app.py
Open http://127.0.0.1:5000

## Deploy
1. Create a free PostgreSQL database on Neon and copy the connection string.
2. Push this folder to GitHub.
3. On Render: New > Web Service > select the repo.
   - Build command: `pip install -r requirements.txt`
   - Start command: `gunicorn app:app`
   - Environment variable: `DATABASE_URL` = your connection string

## Note
Demo project with no login. Use made-up data only.
