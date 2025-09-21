import os, requests
from email.utils import formatdate

# --- Config from environment ---
TCIN = os.environ["TCIN"]              # e.g. "52007667"
STORE_ID = os.environ["STORE_ID"]      # e.g. "3309"
TO_EMAIL = os.environ["TO_EMAIL"]      # destination inbox
FROM_EMAIL = os.environ.get("FROM_EMAIL", "alerts@example.com")  # shown sender
SENDGRID_API_KEY = os.environ["SENDGRID_API_KEY"]

# Public key used by Target's site (can rotate occasionally)
KEY = os.environ.get("TARGET_KEY", "eb2551ad2a444b8a8a7f0cf70f994cb5")

def check_in_stock():
    url = "https://redsky.target.com/redsky_aggregations/v1/web/pdp_client_v1"
    params = {
        "tcin": TCIN,
        "store_id": STORE_ID,
        "pricing_store_id": STORE_ID,
        "has_store_id": "true",
        "key": KEY
    }
    r = requests.get(url, params=params, timeout=15)
    r.raise_for_status()
    data = r.json()

    fulfill = (data.get("data", {})
                  .get("product", {})
                  .get("fulfillment", {}))
    store_opts = fulfill.get("store_options") or []
    if not store_opts:
        return False, "No store options returned"

    store = store_opts[0]
    status = store.get("availability_status") or store.get("in_stock")
    return (status == "IN_STOCK"), f"status={status}"

def send_email_sendgrid(subject, body):
    # Minimal SendGrid API call without extra dependency
    import json, requests
    url = "https://api.sendgrid.com/v3/mail/send"
    headers = {
        "Authorization": f"Bearer {SENDGRID_API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "personalizations": [{
            "to": [{"email": TO_EMAIL}]
        }],
        "from": {"email": FROM_EMAIL, "name": "Target Stock Alert"},
        "subject": subject,
        "content": [{
            "type": "text/plain",
            "value": body
        }]
    }
    r = requests.post(url, headers=headers, json=payload, timeout=15)
    # 202 = accepted
    if r.status_code != 202:
        raise SystemExit(f"SendGrid error: {r.status_code} {r.text[:200]}")

if __name__ == "__main__":
    in_stock, detail = check_in_stock()
    if in_stock:
        send_email_sendgrid(
            "Target alert: Cottage cheese is IN STOCK 🎉",
            f"TCIN {TCIN} is IN STOCK at store {STORE_ID}.

Detail: {detail}"
        )
    else:
        print(f"Not in stock ({detail})")
