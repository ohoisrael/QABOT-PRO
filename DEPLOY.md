# Deploying QABot Pro to Render (Free Tier)

Total time: ~10 minutes from now to a live HTTPS URL.

---

## Prerequisites

- A GitHub account
- A Google AI Studio API key (the one you're already using locally)
- 10 minutes

---

## Step 1 — Push to GitHub (3 min)

### Create a new repo

1. Go to [github.com/new](https://github.com/new)
2. Name it `qabot-pro`
3. Make it **public** (required for Render's free tier)
4. Don't add README/gitignore/license — we already have them
5. Click **Create repository**

### Push your code

In your terminal, inside the `qabot-pro` folder:

```bash
git init
git add .
git commit -m "Initial commit — QABot Pro"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/qabot-pro.git
git push -u origin main
```

> ⚠️ **CRITICAL: Never commit your `.env` file.** The `.gitignore` already excludes it. Double-check by running `git status` before pushing — if you see `.env`, stop and run `git rm --cached .env`.

---

## Step 2 — Deploy on Render (5 min)

### Sign up

1. Go to [render.com](https://render.com)
2. Click **Get Started for Free**
3. Sign in with GitHub (easiest — auto-connects your repos)

### Create the web service

1. Click **New +** → **Web Service**
2. Connect your `qabot-pro` repo
3. Render will auto-detect the `render.yaml` file — just confirm the settings

If `render.yaml` isn't detected, fill in manually:

| Field | Value |
|---|---|
| **Name** | `qabot-pro` |
| **Region** | Pick closest to you |
| **Branch** | `main` |
| **Runtime** | `Python 3` |
| **Build Command** | `pip install -r requirements.txt` |
| **Start Command** | `uvicorn app.main:app --host 0.0.0.0 --port $PORT` |
| **Plan** | **Free** |

### Add your API key

Before clicking deploy, scroll to **Environment Variables** and add:

| Key | Value |
|---|---|
| `GOOGLE_API_KEY` | (paste your Gemini key) |

Then click **Create Web Service**.

---

## Step 3 — Wait for first deploy (2 min)

Render will:
1. Clone your repo
2. Install dependencies
3. Start the server
4. Run the health check at `/api/v1/health`

You'll see live logs. Once you see `Uvicorn running on http://0.0.0.0:10000`, you're live!

Your URL will be: **`https://qabot-pro.onrender.com`** (or similar)

---

## Step 4 — Test it

Visit your URL in a browser. The dashboard should load.

Try generating tests for `/posts` against `https://jsonplaceholder.typicode.com` — same as you did locally.

---

## ⚠️ Free Tier Limits (Important!)

### Render
- App sleeps after **15 minutes** of no traffic
- First request after sleep takes **~30 seconds** to wake up
- 750 free hours/month (more than enough)

### Gemini API
- Free tier: **10 requests/minute, 1500/day** for gemini-2.5-flash
- The rate limiter we added caps you at 5 generates/min per IP — keeps you safe

### What this means
- ✅ Fine for portfolio demos and showcasing to recruiters
- ✅ Fine for occasional testing by 1-5 people
- ❌ NOT for production traffic or hundreds of users

---

## Updating your app

Any `git push` to `main` automatically triggers a new deploy. That's it.

```bash
git add .
git commit -m "Improved test generator prompt"
git push
```

Render will redeploy in ~2 minutes.

---

## Troubleshooting

**Build fails with "ModuleNotFoundError"** → Check that `requirements.txt` is at the project root.

**Health check fails** → Check Render logs. Most likely the `GOOGLE_API_KEY` env var is missing or wrong.

**429 Rate limit errors** → That's the rate limiter working. Wait 60 seconds and retry. Adjust limits in `app/core/config.py` if needed.

**App is super slow on first request** → That's the free-tier cold start. Upgrade to paid ($7/mo) for always-on, or pre-warm by hitting `/api/v1/health` periodically.

---

## After deploy: update your Agentalent profile

1. Replace mockup portfolio images with **real screenshots from your live deployed app**
2. Add a link to the live demo URL in your bio or portfolio
3. Add a link to the GitHub repo

This dramatically improves your credibility — you'll be one of the few applicants with a verifiably working product.
