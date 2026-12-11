import os
import time
import xmlrpc.client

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


def main():
    env = load_env(ENV_PATH)
    db = env["ODOO_DB"]
    user = env["ODOO_ADMIN_EMAIL"]
    pwd = env.get("ODOO_API_KEY") or env["ODOO_ADMIN_PASSWORD"]
    common = xmlrpc.client.ServerProxy("http://localhost:8069/xmlrpc/2/common")
    uid = common.authenticate(db, user, pwd, {})
    models = xmlrpc.client.ServerProxy("http://localhost:8069/xmlrpc/2/object")

    def ex(m, fn, args, kw=None):
        return models.execute_kw(db, uid, pwd, m, fn, args, kw or {})

    lead_model_id = ex("ir.model", "search", [[("model", "=", "crm.lead")]])[0]
    stage_field_id = ex(
        "ir.model.fields",
        "search",
        [[("model_id", "=", lead_model_id), ("name", "=", "stage_id")]],
    )[0]
    wh_field_names = ["name", "partner_name", "contact_name", "expected_revenue", "email_from", "phone"]
    wh_field_ids = ex(
        "ir.model.fields",
        "search",
        [[("model_id", "=", lead_model_id), ("name", "in", wh_field_names)]],
    )

    rule_name = "[A7f] Cơ hội Chốt đơn (Won) -> Gửi Webhook sang n8n & Telegram"
    existing = ex("base.automation", "search", [[("name", "=", rule_name), ("active", "in", [True, False])]])
    if existing:
        ex("base.automation", "unlink", [existing])

    won_stage_id = ex("crm.stage", "search", [[("is_won", "=", True)]], {"limit": 1})[0]
    nego_stage_id = ex("crm.stage", "search", [[("is_won", "=", False)]], {"order": "sequence desc", "limit": 1})[0]

    action_id = ex(
        "ir.actions.server",
        "create",
        [
            {
                "name": "Gửi Webhook chốt đơn Won sang n8n (Telegram + Log Note)",
                "model_id": lead_model_id,
                "state": "webhook",
                "webhook_url": "http://th_n8n:5678/webhook/odoo-won-congrats",
                "webhook_field_ids": [(6, 0, wh_field_ids)],
            }
        ],
    )
    rule_id = ex(
        "base.automation",
        "create",
        [
            {
                "name": rule_name,
                "model_id": lead_model_id,
                "trigger": "on_stage_set",
                "trigger_field_ids": [(6, 0, [stage_field_id])],
                "filter_domain": f"[('stage_id', '=', {won_stage_id})]",
                "action_server_ids": [(6, 0, [action_id])],
                "active": True,
            }
        ],
    )
    print(f"[Setup A7f] Created Automation Rule id={rule_id} -> webhook http://th_n8n:5678/webhook/odoo-won-congrats")

    # E2E LIVE TEST: create temp opportunity -> set stage Won -> verify Chatter Log Note returned by n8n!
    lead_id = ex(
        "crm.lead",
        "create",
        [
            {
                "name": "[TEST-B54] Chốt đơn Combo Nhang Trầm & Chuỗi 108 Hạt - Hoàng Gia Bảo",
                "type": "opportunity",
                "partner_name": "Hoàng Gia Bảo",
                "contact_name": "Hoàng Gia Bảo",
                "email_from": "hoanggiabao.b54@thanhhang.example.com",
                "expected_revenue": 5650000.0,
                "stage_id": nego_stage_id,
                "user_id": uid,
            }
        ],
    )
    print(f"[Test B5.4] Created temp opp id={lead_id} in stage {nego_stage_id}; transitioning to Won stage {won_stage_id}...")
    try:
        ex("crm.lead", "write", [[lead_id], {"stage_id": won_stage_id}])
        found_note = None
        for attempt in range(10):
            time.sleep(1.5)
            msgs = ex(
                "mail.message",
                "search_read",
                [[("model", "=", "crm.lead"), ("res_id", "=", lead_id)]],
                {"fields": ["body", "message_type", "date"], "order": "id desc"},
            )
            for m in msgs:
                if "Đã gửi chúc mừng Telegram" in (m.get("body") or ""):
                    found_note = m["body"]
                    break
            if found_note:
                break
        assert found_note, f"Did not receive Chatter log note from n8n within 15s! Messages: {msgs}"
        print("[Test B5.4] E2E SUCCESS! Odoo Chatter received Log Note from n8n:")
        print("  ", found_note)
    finally:
        ex("crm.lead", "unlink", [[lead_id]])
        print(f"[Cleanup] Deleted temporary opp id={lead_id} to keep DB clean.")

    print("A7f + B5.4 E2E ODOO -> N8N -> TELEGRAM -> CHATTER: ALL PASSED 100%!")


if __name__ == "__main__":
    main()
