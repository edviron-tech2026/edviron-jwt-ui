# JWT Sign / Verify (Streamlit)

Simple UI: **secret + JSON** → sign (JWT), or **secret + JWT** → decode JSON.

## Run locally

```bash
cd jwt_streamlit_ui
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Open http://localhost:8501

---

## Deploy on Streamlit Community Cloud (recommended)

Free hosting at [share.streamlit.io](https://share.streamlit.io).

### Option A — Separate repo (cleanest)

Use a **dedicated GitHub repo** that contains only this folder’s files at the **repo root**:

```
your-jwt-ui-repo/
  app.py
  requirements.txt
  README.md
  .gitignore
  .streamlit/config.toml
```

Steps:

1. Create a new repo on GitHub (e.g. `edviron-jwt-ui`).
2. Copy only these files (not `.venv`):

   ```bash
   cd jwt_streamlit_ui
   # init new repo or copy files into a new folder, then:
   git init
   git add app.py requirements.txt README.md .gitignore .streamlit/
   git commit -m "JWT sign/verify Streamlit app"
   git remote add origin git@github.com:YOUR_ORG/edviron-jwt-ui.git
   git push -u origin main
   ```

3. Go to [share.streamlit.io](https://share.streamlit.io) → **Sign in with GitHub**.
4. **New app** → pick the repo → **Main file path**: `app.py` → **Deploy**.
5. Your app URL will look like: `https://edviron-jwt-ui.streamlit.app`

### Option B — Deploy from `edviron-payment-service` monorepo

If the app stays inside this Nest repo:

1. Push `jwt_streamlit_ui/` to GitHub on branch `main`.
2. On Streamlit Cloud → **New app** → select `edviron-payment-service`.
3. Set **Main file path** to: `jwt_streamlit_ui/app.py`
4. **Deploy**.

Streamlit will run `pip install -r requirements.txt` from the **repo root** by default. If `requirements.txt` is only inside `jwt_streamlit_ui/`, either:

- Add a root `requirements.txt` that points to the same deps, or
- Move/copy `jwt_streamlit_ui/requirements.txt` usage by adding at repo root:

  ```
  # requirements.txt at edviron-payment-service root (for Streamlit only)
  -r jwt_streamlit_ui/requirements.txt
  ```

  Or duplicate the two lines from `jwt_streamlit_ui/requirements.txt` at root when deploying from monorepo.

### After deploy

- **Secrets**: This app does not need Streamlit secrets; users paste their own JWT secret in the UI.
- **Do not** commit real `pg_key` / API secrets into the repo.
- Redeploy: push to `main` → Streamlit rebuilds automatically.

### Optional: password-protect the public app

In Streamlit Cloud → app **Settings** → enable authentication (team/workspace features) or add a simple password check in `app.py` if you need internal-only access.

---

## Files Streamlit Cloud needs

| File | Purpose |
|------|---------|
| `app.py` | Entry point |
| `requirements.txt` | `streamlit`, `PyJWT` |
| `.streamlit/config.toml` | Optional app config |

No `packages.txt` or `Dockerfile` required for this app.
