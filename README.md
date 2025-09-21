# Target Stock Email Alert (Hardened with SendGrid)

Checks Target stock for a specific item at a specific store and emails you if it's in stock.
- **Item (TCIN):** 52007667 (Good Culture 2% Milkfat Simply Cottage Cheese, 16 oz)
- **Store ID:** 3309 (Target West Lafayette — State Street)

This version uses **SendGrid** with an API key (send-only) for better credential hygiene.

---

## Step-by-step (Private or Public repo)

1. **Create a new GitHub repo** (recommend **private**).
2. Add these files:
   - `alert.py`
   - `requirements.txt`
   - `.github/workflows/stock-check.yml`
   - `.gitignore`
3. **Create a SendGrid account** (free tier is fine) → create an **API Key** with **Mail Send** permission.
4. **Add GitHub Secrets** (Repo → Settings → Secrets and variables → Actions):
   - `TCIN` = `52007667`
   - `STORE_ID` = `3309`
   - `TO_EMAIL` = destination email
   - `FROM_EMAIL` = sender email (verified in SendGrid, if needed)
   - `SENDGRID_API_KEY` = the key from step 3
   - *(Optional)* `TARGET_KEY` = override if Target rotates their public key
5. **Run once manually**: Actions → *Email stock alert (SendGrid)* → **Run workflow**.
6. **Schedule**: It checks every 30 minutes (cron in the workflow). Adjust to taste.

---

## Why this is more secure

- **No SMTP passwords** in GitHub; you use a **scoped API key** that you can revoke anytime.
- **Secrets stay in GitHub Secrets** (never in code or logs).
- **Workflow permissions** set to `contents: read` only.
- No `pull_request` trigger → secrets won't be exposed to untrusted forks.

---

## Local test (optional)

Create `.env` locally and export vars before running:

```
TCIN=52007667
STORE_ID=3309
TO_EMAIL=you@example.com
FROM_EMAIL=alerts@example.com
SENDGRID_API_KEY=SG.xxxxxx
TARGET_KEY=eb2551ad2a444b8a8a7f0cf70f994cb5
```

Then:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export $(cat .env | xargs)
python alert.py
```

You will get an email only when IN_STOCK; otherwise it prints "Not in stock (...)" to stdout.

---

## Notes

- **Rate limits / ToS**: Keep intervals reasonable (15–60 min). You're set to 30 min.
- If Target changes their public `key`, add a new `TARGET_KEY` in Secrets (no code change needed).
- Want SMS/Slack too? Add a second notifier step in `alert.py` that posts to Twilio/Slack using additional secrets.
