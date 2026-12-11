#!/usr/bin/env python3
"""
Chặng 3 — Bước 3:
1. Kiểm thử ĐỦ 2 NHÁNH (Thỏa điều kiện & Không thỏa điều kiện) cho cả 5 Automation Rules [R1]..[R5] (B9.2).
   Sau khi ghi nhận kết quả vào `.scratch/chang3/b9_test_results.json`, dọn sạch bản ghi `[TEST-B9]`.
2. Kiểm thử E2E cả 2 Rule On webhook:
   - [A8.1] Form WordPress -> tạo crm.lead (Source = 'Website WordPress', có Sales Team)
   - [A8.2] Đơn hàng WooCommerce -> tạo sale.order (client_order_ref = 'WC-9001', >= 2 dòng SKU, 0 trùng email A8c)
   - Cập nhật delivery_url của WooCommerce Webhook bên trong WordPress (`th_wp_app`) trỏ tới [A8.2].
"""
import json
import os
import subprocess
import urllib.request
import xmlrpc.client
from collections import Counter
from datetime import datetime, timedelta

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


def post_json(url, payload):
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.status, resp.read().decode("utf-8", errors="replace")


def main():
    env = load_env(os.path.join(ROOT, ".env"))
    url = env.get("ODOO_LOCAL_URL") or "http://localhost:8069"
    pub_url = (env.get("ODOO_URL") or "https://odoo.tramhuongthanhhang.me").rstrip("/")
    db = env["ODOO_DB"]
    user = env["ODOO_ADMIN_EMAIL"]
    key = env.get("ODOO_API_KEY") or env["ODOO_ADMIN_PASSWORD"]

    uid = xmlrpc.client.ServerProxy(f"{url}/xmlrpc/2/common").authenticate(db, user, key, {})
    assert uid
    obj = xmlrpc.client.ServerProxy(f"{url}/xmlrpc/2/object", allow_none=True)
    call = lambda m, fn, *a, **kw: obj.execute_kw(db, uid, key, m, fn, list(a), kw)

    b9_results = []
    cleanup_lead_ids = []

    try:
        # ---------------------------------------------------------------------
        # [R1] On create: type='lead' & source_id != False -> Activity Call + priority='1'
        # ---------------------------------------------------------------------
        src_fb = call("utm.source", "search", [("name", "=", "Facebook")], limit=1)[0]
        r1_match_id = call("crm.lead", "create", {
            "name": "[TEST-B9] R1 Thỏa điều kiện (Lead có Source)",
            "type": "lead", "source_id": src_fb,
        })
        cleanup_lead_ids.append(r1_match_id)
        r1_m = call("crm.lead", "read", [r1_match_id], fields=["priority", "activity_ids"])[0]
        r1_m_acts = call("mail.activity", "read", r1_m["activity_ids"], fields=["summary"]) if r1_m["activity_ids"] else []
        assert r1_m["priority"] == "1" and any("24h" in a["summary"] for a in r1_m_acts), f"R1 match failed: {r1_m}, {r1_m_acts}"

        r1_nomatch_id = call("crm.lead", "create", {
            "name": "[TEST-B9] R1 Không thỏa (Lead không có Source)",
            "type": "lead", "source_id": False,
        })
        cleanup_lead_ids.append(r1_nomatch_id)
        r1_nm = call("crm.lead", "read", [r1_nomatch_id], fields=["priority", "activity_ids"])[0]
        assert r1_nm["priority"] == "0" and len(r1_nm["activity_ids"]) == 0, f"R1 non-match failed: {r1_nm}"
        b9_results.append({"rule": "[R1]", "match": "PASS (priority=1, Call 24h created)", "non_match": "PASS (priority=0, 0 activity)"})
        print("[R1] Match & Non-Match: PASS")

        # ---------------------------------------------------------------------
        # [R2] On stage_set (id=3 'Đã gửi báo giá') -> Activity Call follow-up 3 ngày
        # ---------------------------------------------------------------------
        r2_match_id = call("crm.lead", "create", {
            "name": "[TEST-B9] R2 Thỏa điều kiện (Chuyển Đã gửi báo giá)",
            "type": "opportunity", "stage_id": 1, "expected_revenue": 2000000,
        })
        cleanup_lead_ids.append(r2_match_id)
        call("crm.lead", "write", [r2_match_id], {"stage_id": 3})
        r2_m = call("crm.lead", "read", [r2_match_id], fields=["activity_ids"])[0]
        r2_m_acts = call("mail.activity", "read", r2_m["activity_ids"], fields=["summary"]) if r2_m["activity_ids"] else []
        assert any("báo giá" in a["summary"].lower() for a in r2_m_acts), f"R2 match failed: {r2_m_acts}"

        r2_nomatch_id = call("crm.lead", "create", {
            "name": "[TEST-B9] R2 Không thỏa (Chuyển Đang tư vấn id=2)",
            "type": "opportunity", "stage_id": 1, "expected_revenue": 2000000,
        })
        cleanup_lead_ids.append(r2_nomatch_id)
        call("crm.lead", "write", [r2_nomatch_id], {"stage_id": 2})
        r2_nm = call("crm.lead", "read", [r2_nomatch_id], fields=["activity_ids"])[0]
        assert len(r2_nm["activity_ids"]) == 0, f"R2 non-match failed: {r2_nm}"
        b9_results.append({"rule": "[R2]", "match": "PASS (Call 3d created)", "non_match": "PASS (0 activity)"})
        print("[R2] Match & Non-Match: PASS")

        # ---------------------------------------------------------------------
        # [R3] On save (expected_revenue >= 10tr) -> priority='3' + Add Follower #3
        # ---------------------------------------------------------------------
        r3_match_id = call("crm.lead", "create", {
            "name": "[TEST-B9] R3 Thỏa điều kiện (>= 10 triệu)",
            "type": "opportunity", "stage_id": 2, "expected_revenue": 15000000, "priority": "0",
        })
        cleanup_lead_ids.append(r3_match_id)
        r3_m = call("crm.lead", "read", [r3_match_id], fields=["priority", "message_partner_ids"])[0]
        assert r3_m["priority"] == "3" and 3 in r3_m["message_partner_ids"], f"R3 match failed: {r3_m}"

        r3_nomatch_id = call("crm.lead", "create", {
            "name": "[TEST-B9] R3 Không thỏa (< 10 triệu)",
            "type": "opportunity", "stage_id": 2, "expected_revenue": 5000000, "priority": "0",
        })
        cleanup_lead_ids.append(r3_nomatch_id)
        r3_nm = call("crm.lead", "read", [r3_nomatch_id], fields=["priority"])[0]
        assert r3_nm["priority"] == "0", f"R3 non-match failed: {r3_nm}"
        b9_results.append({"rule": "[R3]", "match": "PASS (priority=3, follower #3 added)", "non_match": "PASS (priority=0)"})
        print("[R3] Match & Non-Match: PASS")

        # ---------------------------------------------------------------------
        # [R4] On stage_set (id=4 'Chốt đơn') -> Send Message on Chatter
        # ---------------------------------------------------------------------
        r4_match_id = call("crm.lead", "create", {
            "name": "[TEST-B9] R4 Thỏa điều kiện (Chuyển Chốt đơn)",
            "type": "opportunity", "stage_id": 3, "partner_id": 7, "expected_revenue": 3000000,
        })
        cleanup_lead_ids.append(r4_match_id)
        call("crm.lead", "write", [r4_match_id], {"stage_id": 4})
        r4_msgs = call("mail.message", "search_read",
                       [("model", "=", "crm.lead"), ("res_id", "=", r4_match_id), ("message_type", "in", ["comment", "auto_comment"])],
                       fields=["body", "subject"])
        assert any("cảm ơn" in (m["body"] or "").lower() for m in r4_msgs), f"R4 match failed: {r4_msgs}"

        r4_nomatch_id = call("crm.lead", "create", {
            "name": "[TEST-B9] R4 Không thỏa (Chuyển Thương lượng id=5)",
            "type": "opportunity", "stage_id": 3, "partner_id": 7, "expected_revenue": 3000000,
        })
        cleanup_lead_ids.append(r4_nomatch_id)
        call("crm.lead", "write", [r4_nomatch_id], {"stage_id": 5})
        r4_nm_msgs = call("mail.message", "search_read",
                          [("model", "=", "crm.lead"), ("res_id", "=", r4_nomatch_id), ("message_type", "in", ["comment", "auto_comment"])],
                          fields=["body"])
        assert not any("cảm ơn" in (m["body"] or "").lower() for m in r4_nm_msgs), f"R4 non-match failed: {r4_nm_msgs}"
        b9_results.append({"rule": "[R4]", "match": "PASS (Thank-you message posted)", "non_match": "PASS (0 thank-you message)"})
        print("[R4] Match & Non-Match: PASS")

        # ---------------------------------------------------------------------
        # [R5] Based on date field (date_deadline + 1 ngày) -> Tag 'Cơ hội nguội' + To-Do
        # ---------------------------------------------------------------------
        two_days_ago = (datetime.utcnow() - timedelta(days=2)).strftime("%Y-%m-%d")
        r5_match_id = call("crm.lead", "create", {
            "name": "[TEST-B9] R5 Thỏa điều kiện (Quá hạn date_deadline)",
            "type": "opportunity", "stage_id": 2, "expected_revenue": 2500000, "date_deadline": two_days_ago,
        })
        cleanup_lead_ids.append(r5_match_id)
        r5_nomatch_id = call("crm.lead", "create", {
            "name": "[TEST-B9] R5 Không thỏa (Còn hạn 2027-03-01)",
            "type": "opportunity", "stage_id": 2, "expected_revenue": 2500000, "date_deadline": "2027-03-01",
        })
        cleanup_lead_ids.append(r5_nomatch_id)

        # Đặt last_run của [R5] lùi về 5 ngày trước để bản ghi test quá hạn lọt vào cửa sổ [last_run, now]
        five_days_ago = (datetime.utcnow() - timedelta(days=5)).strftime("%Y-%m-%d %H:%M:%S")
        r5_ids = call("base.automation", "search", [("name", "like", "[R5]")])
        if r5_ids:
            call("base.automation", "write", r5_ids, {"last_run": five_days_ago})

        # Kích hoạt trực tiếp cron của base.automation (ir.cron _check)
        cron_ids = call("ir.cron", "search", [("model_id.model", "=", "base.automation")], limit=1)
        if cron_ids:
            call("ir.cron", "method_direct_trigger", cron_ids)
        else:
            call("base.automation", "_check")

        cold_tag_id = call("crm.tag", "search", [("name", "=", "Cơ hội nguội")], limit=1)[0]
        r5_m = call("crm.lead", "read", [r5_match_id], fields=["tag_ids", "activity_ids"])[0]
        r5_nm = call("crm.lead", "read", [r5_nomatch_id], fields=["tag_ids", "activity_ids"])[0]
        assert cold_tag_id in r5_m["tag_ids"] and len(r5_m["activity_ids"]) >= 1, f"R5 match failed: {r5_m}"
        assert cold_tag_id not in r5_nm["tag_ids"] and len(r5_nm["activity_ids"]) == 0, f"R5 non-match failed: {r5_nm}"
        b9_results.append({"rule": "[R5]", "match": "PASS (Tag 'Cơ hội nguội' + To-Do created)", "non_match": "PASS (no cold tag, 0 activity)"})
        print("[R5] Match & Non-Match: PASS")

    finally:
        if cleanup_lead_ids:
            # Xóa sạch activity & bản ghi [TEST-B9] tạm để Pipeline A9 sạch 100%
            acts = call("mail.activity", "search", [("res_model", "=", "crm.lead"), ("res_id", "in", cleanup_lead_ids)])
            if acts:
                call("mail.activity", "unlink", acts)
            call("crm.lead", "unlink", cleanup_lead_ids)
            print(f"Cleaned up {len(cleanup_lead_ids)} temporary [TEST-B9] records")

    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, "b9_test_results.json"), "w", encoding="utf-8") as f:
        json.dump(b9_results, f, ensure_ascii=False, indent=2)

    # =========================================================================
    # 2. KIỂM THỬ E2E 2 RULE ON WEBHOOK [A8.1] WP FORM & [A8.2] WOOCOMMERCE
    # =========================================================================
    with open(os.path.join(OUT_DIR, "webhook_urls.json"), encoding="utf-8") as f:
        wh_list = json.load(f)
    wp_uuid = next(w["webhook_uuid"] for w in wh_list if "[A8.1]" in w["name"])
    woo_uuid = next(w["webhook_uuid"] for w in wh_list if "[A8.2]" in w["name"])

    # 2a. Gửi Webhook [A8.1] Form WordPress -> Lead (Source = Website WordPress)
    wp_hook_url = f"{pub_url}/web/hook/{wp_uuid}"
    st1, body1 = post_json(wp_hook_url, {
        "name": "Nguyễn Văn Minh (Website WP)",
        "email": "minh.wp@thanhhang.example.com",
        "phone": "0909888771",
        "product_group": "Nhang trầm",
        "description": "Cần tư vấn hộp nhang trầm sạch không tăm làm quà biếu Tết.",
    })
    print(f"[A8.1] WP Form webhook HTTP {st1}: {body1[:120]}")
    assert st1 == 200
    wp_lead = call("crm.lead", "search_read",
                   [("email_from", "=", "minh.wp@thanhhang.example.com")],
                   fields=["id", "name", "source_id", "team_id", "phone", "description"],
                   order="id desc", limit=1)
    assert wp_lead and wp_lead[0]["source_id"] and wp_lead[0]["source_id"][1] == "Website WordPress", f"WP Lead mismatch: {wp_lead}"
    assert wp_lead[0]["team_id"], "WP Lead missing team_id"
    print("  -> Verified WP Lead:", wp_lead[0]["name"], "| Source:", wp_lead[0]["source_id"][1], "| Team:", wp_lead[0]["team_id"][1])

    # 2b. Gửi Webhook [A8.2] Đơn hàng WooCommerce -> sale.order (WC-9001, >= 2 dòng SKU, cùng email để test A8c dedupe!)
    woo_hook_url = f"{pub_url}/web/hook/{woo_uuid}"
    st2, body2 = post_json(woo_hook_url, {
        "id": 9001,
        "number": "9001",
        "payment_method_title": "Chuyển khoản ngân hàng (VietQR – MB Bank)",
        "billing": {
            "first_name": "Nguyễn Văn",
            "last_name": "Minh",
            "email": "minh.wp@thanhhang.example.com",
            "phone": "0909888771",
            "address_1": "120 Lê Văn Sỹ, Quận 3",
            "city": "TP. Hồ Chí Minh",
        },
        "line_items": [
            {"sku": "SP-CH-004", "name": "Chuỗi trầm mẫu 108 hạt 6 mm", "quantity": 1, "price": 1150000},
            {"sku": "SP-NT-001", "name": "Nhang cây trầm 100 g", "quantity": 2, "price": 120000},
        ],
    })
    print(f"[A8.2] WooCommerce webhook HTTP {st2}: {body2[:120]}")
    assert st2 == 200
    wc_order = call("sale.order", "search_read",
                    [("client_order_ref", "=", "WC-9001")],
                    fields=["id", "name", "client_order_ref", "partner_id", "amount_total", "order_line"],
                    limit=1)
    assert wc_order and len(wc_order[0]["order_line"]) == 2, f"WC order mismatch: {wc_order}"
    print(f"  -> Verified Woo sale.order: {wc_order[0]['name']} | ref={wc_order[0]['client_order_ref']} | lines={len(wc_order[0]['order_line'])} | total={wc_order[0]['amount_total']}")

    # 2c. Cập nhật delivery_url trong WooCommerce container (`th_wp_app`) trỏ tới [A8.2] qua HTTPS Cloudflare
    php_update_wh = f"""<?php
require '/var/www/html/wp-load.php';
global $wpdb;
$target = '{pub_url}/web/hook/{woo_uuid}';
$updated = $wpdb->query($wpdb->prepare("UPDATE {{$wpdb->prefix}}wc_webhooks SET delivery_url = %s, status = 'active'", $target));
echo "WC_WEBHOOKS_UPDATED=" . intval($updated) . "\\n";
"""
    subprocess.run(["docker", "exec", "-i", "th_wp_app", "php"], input=php_update_wh, text=True, check=True)

    # 2d. Kiểm tra A8c: 0 email trùng trên toàn res.partner
    emails = [p["email"].strip().lower() for p in call("res.partner", "search_read", [("active", "=", True), ("email", "!=", False)], fields=["email"])]
    dups = {e: c for e, c in Counter(emails).items() if c > 1}
    assert len(dups) == 0, f"A8c failed, duplicate emails: {dups}"
    print(f"[A8c] Verified 0 duplicate emails across {len(emails)} partners!")
    print("STEP 3 ASSERTIONS: ALL PASSED!")


if __name__ == "__main__":
    main()
