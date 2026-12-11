import json
import os
import time
import urllib.request

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ENV_PATH = os.path.join(ROOT, ".env")


def load_env(path):
    d = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            s = line.strip()
            if not s or s.startswith("#") or "=" not in s:
                continue
            k, v = s.split("=", 1)
            d[k.strip()] = v.strip().strip('"').strip("'")
    return d


def rpc(url, db, key, m, fn, args, kw=None):
    payload = {
        "jsonrpc": "2.0",
        "method": "call",
        "id": 1,
        "params": {"service": "object", "method": "execute_kw", "args": [db, 2, key, m, fn, args, kw or {}]},
    }
    req = urllib.request.Request(
        url.rstrip("/") + "/jsonrpc",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"},
        method="POST",
    )
    res = json.loads(urllib.request.urlopen(req, timeout=30).read().decode("utf-8"))
    if "error" in res:
        raise RuntimeError(res["error"])
    return res.get("result")


def main():
    env = load_env(ENV_PATH)
    url = env.get("ODOO_PUBLIC_URL") or "https://odoo.tramhuongthanhhang.me"
    db = env["ODOO_DB"]
    key = env["ODOO_API_KEY"]

    rpc(url, db, key, "crm.lead", "write", [[36], {"stage_id": 5}])
    time.sleep(1.5)
    rpc(url, db, key, "crm.lead", "action_set_won", [[36]])
    print("Triggered action_set_won on lead 36, waiting 8s for n8n...")
    time.sleep(8)
    msgs = rpc(
        url,
        db,
        key,
        "mail.message",
        "search_read",
        [[("model", "=", "crm.lead"), ("res_id", "=", 36), ("body", "ilike", "Đã gửi chúc mừng Telegram")]],
        {"fields": ["id", "date", "body", "author_id"], "order": "id desc", "limit": 3},
    )
    print("FOUND_TG_MSGS:", len(msgs))
    for m in msgs:
        print(m["id"], m["date"], m["body"])
    assert len(msgs) >= 1, "No Telegram log note persisted on lead 36!"


if __name__ == "__main__":
    main()
