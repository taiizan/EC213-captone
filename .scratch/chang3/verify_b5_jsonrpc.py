#!/usr/bin/env python3
"""
Chặng 3 — Bước 4: Kiểm chứng trực tiếp 4 request JSON-RPC chuẩn B5.3 qua POST /jsonrpc.
- Đọc URL/DB/API_KEY từ .env (KHÔNG lưu API key vào file kết quả).
- Thực thi tuần tự: search_read Won -> create 'Lead tạo từ Postman' -> write đổi Expected Revenue -> request cố ý lỗi.
- Dọn bản ghi test 'Lead tạo từ Postman' sau khi verify (khi quay video B11 có thể chạy lại từ Postman).
"""
import json
import os
import urllib.request

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT_DIR = os.path.join(ROOT, ".scratch", "chang3")


def load_env(path):
    env = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def jsonrpc_call(endpoint, service, method, args):
    payload = {
        "jsonrpc": "2.0",
        "method": "call",
        "id": 1,
        "params": {"service": service, "method": method, "args": args},
    }
    req = urllib.request.Request(
        endpoint,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main():
    env = load_env(os.path.join(ROOT, ".env"))
    base = (env.get("ODOO_URL") or "https://odoo.tramhuongthanhhang.me").rstrip("/")
    endpoint = f"{base}/jsonrpc"
    db = env["ODOO_DB"]
    user = env["ODOO_ADMIN_EMAIL"]
    key = env.get("ODOO_API_KEY") or env["ODOO_ADMIN_PASSWORD"]

    auth_res = jsonrpc_call(endpoint, "common", "authenticate", [db, user, key, {}])
    uid = auth_res.get("result")
    assert uid, f"JSON-RPC authenticate failed: {auth_res}"

    results = {}

    # 1. search_read các cơ hội Won
    r1 = jsonrpc_call(endpoint, "object", "execute_kw", [
        db, uid, key, "crm.lead", "search_read",
        [[["probability", "=", 100]]],
        {"fields": ["name", "partner_id", "expected_revenue", "user_id"], "limit": 5},
    ])
    assert "result" in r1 and len(r1["result"]) >= 1, f"Req 1 failed: {r1}"
    results["1_search_read_won"] = r1["result"]
    print(f"[B5.3 - 1/4] search_read Won: OK ({len(r1['result'])} records returned)")

    # 2. create 'Lead tạo từ Postman'
    r2 = jsonrpc_call(endpoint, "object", "execute_kw", [
        db, uid, key, "crm.lead", "create",
        [{"name": "Lead tạo từ Postman", "contact_name": "Khách test Postman",
          "email_from": "postman.test@thanhhang.example.com", "expected_revenue": 1500000}],
    ])
    created_id = r2.get("result")
    assert isinstance(created_id, int) and created_id > 0, f"Req 2 failed: {r2}"
    results["2_create_lead_id"] = created_id
    print(f"[B5.3 - 2/4] create 'Lead tạo từ Postman': OK (id={created_id})")

    try:
        # 3. write đổi Expected Revenue
        r3 = jsonrpc_call(endpoint, "object", "execute_kw", [
            db, uid, key, "crm.lead", "write",
            [[created_id], {"expected_revenue": 4500000}],
        ])
        assert r3.get("result") is True, f"Req 3 failed: {r3}"
        check_rev = jsonrpc_call(endpoint, "object", "execute_kw", [
            db, uid, key, "crm.lead", "read", [[created_id]], {"fields": ["name", "expected_revenue"]},
        ])
        results["3_write_verified"] = check_rev["result"]
        assert check_rev["result"][0]["expected_revenue"] == 4500000.0
        print(f"[B5.3 - 3/4] write Expected Revenue -> 4.500.000: OK")

        # 4. Request cố ý lỗi (sai tên field)
        r4 = jsonrpc_call(endpoint, "object", "execute_kw", [
            db, uid, key, "crm.lead", "search_read",
            [[]], {"fields": ["name", "non_existent_field_xyz"], "limit": 1},
        ])
        assert "error" in r4, f"Expected error in Req 4, got: {r4}"
        err_msg = r4["error"].get("data", {}).get("message") or r4["error"].get("message")
        results["4_intentional_error"] = {"code": r4["error"].get("code"), "message": err_msg}
        print(f"[B5.3 - 4/4] Intentional error captured: OK -> {err_msg}")
    finally:
        # Dọn bản ghi test tạm để Pipeline A9 sạch 100%
        jsonrpc_call(endpoint, "object", "execute_kw", [db, uid, key, "crm.lead", "unlink", [[created_id]]])
        print(f"Cleaned up temporary 'Lead tạo từ Postman' (id={created_id})")

    with open(os.path.join(OUT_DIR, "b5_jsonrpc_results.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print("STEP 4 JSON-RPC ASSERTIONS: ALL PASSED!")


if __name__ == "__main__":
    main()
