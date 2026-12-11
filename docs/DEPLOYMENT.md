# Deploying the app for free

```text
Browser ──► Frontend (React build)  on Vercel  (free Hobby plan)
              │  HTTPS calls to /health and /predict
              ▼
            Backend (FastAPI + models) on Render (free web service)
```

Both platforms deploy straight from the GitHub repository and redeploy on every push to `main`.

**Know the free-plan limits before sharing the link**

- Render's free API **sleeps after 15 minutes with no visitors** and takes about a minute to
  wake. The frontend handles this: the header shows "Waking up server…", and it retries for up
  to 90 seconds. The page also starts waking the server as soon as it opens, while the user is
  still filling in the form.
- Before a demo or viva, open the site 2 minutes early so the server is already awake.
- Vercel's Hobby plan is for personal, non-commercial use. A university project is fine.

---

## Step 0: Put the repository on GitHub

```bash
cd student-burnout-analysis
git init
git add .
git commit -m "Reorganised project structure and deployment setup"
git branch -M main
git remote add origin https://github.com/<your-account>/student-burnout-analysis.git
git push -u origin main
```

Add the other five members as collaborators (GitHub → Settings → Collaborators).

## Step 1: Deploy the API on Render

1. Sign up at <https://render.com> with your GitHub account.
2. **New → Blueprint** and pick the `student-burnout-analysis` repository. Render reads
   [`render.yaml`](../render.yaml) and creates one free web service called
   `student-burnout-api`.
3. When it asks for `ALLOWED_ORIGINS`, leave it empty for now. You'll fill it in Step 3.
4. Wait for the first deploy to finish (about 3–5 minutes). Then open
   `https://<service-name>.onrender.com/health`. You should see `"status": "ready"`.
   Copy this base address, without `/health`.

`render.yaml` already sets:

| Setting | Value | Why |
|---|---|---|
| Root directory | `app/backend` | only the API is deployed here |
| Start command | `uvicorn server:app --host 0.0.0.0 --port $PORT` | Render chooses the port |
| `PYTHON_VERSION` | `3.13.5` | the models were tested on Python 3.13; new Render services otherwise use 3.14 |
| Health check | `/health` | Render waits for this before switching traffic to a new deploy |
| `RATE_LIMIT_PER_MINUTE` | `30` | each visitor can make 30 predictions a minute |

## Step 2: Deploy the frontend on Vercel

1. Sign up at <https://vercel.com> with your GitHub account.
2. **Add New → Project**, then import `student-burnout-analysis`.
3. Set **Root Directory** to `app/frontend`. Vercel detects Vite; [`vercel.json`](../app/frontend/vercel.json)
   pins the build settings.
4. Under **Environment Variables** add:

   | Name | Value |
   |---|---|
   | `VITE_API_BASE_URL` | the Render address from Step 1, e.g. `https://student-burnout-api.onrender.com` |

5. **Deploy**. You'll get an address like `https://student-burnout-analysis.vercel.app`.

`VITE_…` variables are built into the page at build time. If you change it later, redeploy the
frontend (Deployments → ⋯ → Redeploy).

## Step 3: Let the frontend call the API (CORS)

Browsers block a page from calling an API on another domain unless the API allows it.

1. Render → `student-burnout-api` → **Environment**.
2. Set `ALLOWED_ORIGINS` to your Vercel address, without a trailing slash. Keep localhost if
   you still develop locally:

   ```text
   https://student-burnout-analysis.vercel.app,http://localhost:5173
   ```

3. Save. Render redeploys automatically.
4. Optional, so Vercel preview deployments (one per branch or pull request) also work: set
   `ALLOWED_ORIGIN_REGEX` to `https://student-burnout-analysis-.*\.vercel\.app`. Adjust the
   prefix to your project name.

## Step 4: Check it like a real user

- Open the Vercel link on a phone using mobile data, not campus Wi-Fi.
- The first visit after a quiet spell should show "Waking up server…" and then "Backend connected".
- Submit the form and confirm a result appears.
- If the page says the server is not responding, open the Render **Logs** tab.
  - A CORS mistake shows in the browser console as `blocked by CORS policy`. Check Step 3.

## Updating the live app

Push to `main`. Render redeploys the API and Vercel redeploys the frontend on their own. To
swap the deployed models, replace the files in `app/backend/models/` and update the paths and
model names in `server.py` and `test_server.py`.

## Running the tests before pushing

```bash
cd app/backend
pip install -r requirements-dev.txt
python -m unittest -v test_server.py
```

The tests cover predictions, input validation, CORS (allowed and blocked origins) and the
rate limit.
