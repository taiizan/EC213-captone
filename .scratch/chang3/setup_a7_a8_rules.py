#!/usr/bin/env python3
"""
Chặng 3 — Bước 2 (Idempotent): Tạo 5 Automation Rules nghiệp vụ trên crm.lead (A7a-d)
và 2 Rule On webhook riêng biệt cho WordPress Form & WooCommerce (A7e, A8a-b).
- Đọc thông tin kết nối từ .env (không in bí mật).
- Lưu URL webhook nội bộ ra `.scratch/chang3/webhook_urls.json` (gitignored).
"""
import json
import os
import xmlrpc.client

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


def main():
    env = load_env(os.path.join(ROOT, ".env"))
    url = env.get("ODOO_LOCAL_URL") or "http://localhost:8069"
    db = env["ODOO_DB"]
    user = env["ODOO_ADMIN_EMAIL"]
    key = env.get("ODOO_API_KEY") or env["ODOO_ADMIN_PASSWORD"]

    uid = xmlrpc.client.ServerProxy(f"{url}/xmlrpc/2/common").authenticate(db, user, key, {})
    assert uid
    obj = xmlrpc.client.ServerProxy(f"{url}/xmlrpc/2/object", allow_none=True)
    call = lambda m, fn, *a, **kw: obj.execute_kw(db, uid, key, m, fn, list(a), kw)

    # Tra cứu model_id và field_id cần thiết
    m_lead = call("ir.model", "search", [("model", "=", "crm.lead")], limit=1)[0]
    m_so = call("ir.model", "search", [("model", "=", "sale.order")], limit=1)[0]

    def field_id(model, fname):
        return call("ir.model.fields", "search", [("model", "=", model), ("name", "=", fname)], limit=1)[0]

    f_priority = field_id("crm.lead", "priority")
    f_tag_ids = field_id("crm.lead", "tag_ids")
    f_deadline = field_id("crm.lead", "date_deadline")

    # Selection value IDs cho priority ('1', '3')
    sel_vals = call("ir.model.fields.selection", "search_read", [("field_id", "=", f_priority)], fields=["id", "value"])
    sel_map = {s["value"]: s["id"] for s in sel_vals}

    # Activity type IDs
    act_call = call("mail.activity.type", "search", [("name", "ilike", "Call")], limit=1)[0]
    act_todo = call("mail.activity.type", "search", [("name", "ilike", "To-Do")], limit=1)[0]

    # 1. Tag 'Cơ hội nguội' cho R5
    cold_tag = call("crm.tag", "search", [("name", "=", "Cơ hội nguội")], limit=1)
    cold_tag_id = cold_tag[0] if cold_tag else call("crm.tag", "create", {"name": "Cơ hội nguội", "color": 4})

    # 2. Mail Template cảm ơn chốt đơn cho R4
    tpl_name = "[TH] Cảm ơn khách hàng chốt đơn trầm hương"
    tpl_ids = call("mail.template", "search", [("name", "=", tpl_name)], limit=1)
    tpl_vals = {
        "name": tpl_name,
        "model_id": m_lead,
        "subject": "Trầm Hương Thanh Hằng – Cảm ơn Quý khách đã tin chọn sản phẩm trầm hương",
        "email_from": "{{ object.company_id.email or user.email_formatted }}",
        "partner_to": "{{ object.partner_id.id or '' }}",
        "body_html": (
            "<p>Kính gửi Quý khách <strong><t t-out=\"object.partner_id.name or object.contact_name or ''\"/></strong>,</p>"
            "<p>Cơ sở <strong>Trầm Hương Thanh Hằng (64 Cộng Hòa, Tân Bình)</strong> trân trọng cảm ơn Quý khách đã chốt đơn hàng "
            "<strong><t t-out=\"object.name\"/></strong>.</p>"
            "<p>Đơn hàng đang được kiểm tra, đóng gói cẩn thận và giao COD / xác nhận thanh toán theo đúng yêu cầu.</p>"
        ),
    }
    if tpl_ids:
        tpl_id = tpl_ids[0]
        call("mail.template", "write", [tpl_id], tpl_vals)
    else:
        tpl_id = call("mail.template", "create", tpl_vals)

    def upsert_rule(name, rule_vals, actions_spec):
        """Tạo hoặc cập nhật 1 Automation Rule kèm danh sách server action sạch."""
        ex = call("base.automation", "search", [("name", "=", name), ("active", "in", [True, False])], limit=1)
        if ex:
            rid = ex[0]
            old_acts = call("base.automation", "read", [rid], fields=["action_server_ids"])[0]["action_server_ids"]
            call("base.automation", "write", [rid], {**rule_vals, "active": True, "action_server_ids": [(5, 0, 0)]})
            if old_acts:
                call("ir.actions.server", "unlink", old_acts)
        else:
            rid = call("base.automation", "create", {**rule_vals, "name": name, "active": True})

        act_ids = []
        for a_spec in actions_spec:
            aid = call("ir.actions.server", "create", {
                **a_spec,
                "model_id": rule_vals["model_id"],
                "base_automation_id": rid,
            })
            act_ids.append(aid)
        call("base.automation", "write", [rid], {"action_server_ids": [(6, 0, act_ids)]})
        return rid

    # =========================================================================
    # 5 AUTOMATION RULES NGHIỆP VỤ TRÊN crm.lead (A7a-d, 0 Execute Code)
    # =========================================================================

    # [R1] On create + 2 actions (Create Activity + Update Record priority=1 sao)
    upsert_rule(
        "[R1] Lead mới có nguồn -> Giao việc gọi 24h & Ưu tiên 1 sao",
        {
            "model_id": m_lead,
            "trigger": "on_create",
            "filter_domain": "[('type', '=', 'lead'), ('source_id', '!=', False)]",
        },
        [
            {
                "name": "Tạo việc gọi tư vấn lead mới trong 24h",
                "state": "next_activity",
                "activity_type_id": act_call,
                "activity_summary": "Gọi tư vấn lead mới trong 24h",
                "activity_date_deadline_range": 1,
                "activity_date_deadline_range_type": "days",
                "activity_user_type": "specific",
                "activity_user_id": uid,
            },
            {
                "name": "Đặt mức ưu tiên 1 sao cho Lead mới có nguồn",
                "state": "object_write",
                "update_path": "priority",
                "update_field_id": f_priority,
                "evaluation_type": "value",
                "selection_value": sel_map["1"],
                "value": "1",
            },
        ],
    )

    # [R2] Stage is set to (Đã gửi báo giá, id=3) -> Create Activity follow-up sau 3 ngày
    upsert_rule(
        "[R2] Chuyển sang Đã gửi báo giá -> Nhắc follow-up sau 3 ngày",
        {
            "model_id": m_lead,
            "trigger": "on_stage_set",
            "trg_field_ref": 3,
            "filter_domain": "[('type', '=', 'opportunity'), ('stage_id', '=', 3)]",
        },
        [
            {
                "name": "Nhắc gọi xác nhận báo giá sau 3 ngày",
                "state": "next_activity",
                "activity_type_id": act_call,
                "activity_summary": "Gọi nhắc khách phản hồi báo giá trầm hương",
                "activity_date_deadline_range": 3,
                "activity_date_deadline_range_type": "days",
                "activity_user_type": "specific",
                "activity_user_id": uid,
            },
        ],
    )

    # [R3] On save (on_create_or_write) -> Cơ hội >= 10tr -> Ưu tiên 3 sao + Add Followers
    upsert_rule(
        "[R3] Cơ hội giá trị cao (>= 10 triệu) -> Ưu tiên 3 sao & Thêm Nhóm trưởng theo dõi",
        {
            "model_id": m_lead,
            "trigger": "on_create_or_write",
            "filter_domain": "[('type', '=', 'opportunity'), ('expected_revenue', '>=', 10000000), ('priority', '!=', '3')]",
        },
        [
            {
                "name": "Nâng mức ưu tiên lên 3 sao (Very High)",
                "state": "object_write",
                "update_path": "priority",
                "update_field_id": f_priority,
                "evaluation_type": "value",
                "selection_value": sel_map["3"],
                "value": "3",
            },
            {
                "name": "Thêm Nhóm trưởng La Vi Nhân Tài theo dõi cơ hội VIP",
                "state": "followers",
                "partner_ids": [(6, 0, [3])],
            },
        ],
    )

    # [R4] Stage is set to (Chốt đơn, id=4) -> Send Message (Chatter comment)
    upsert_rule(
        "[R4] Cơ hội Chốt đơn (Won) -> Gửi thông báo cảm ơn trên Chatter",
        {
            "model_id": m_lead,
            "trigger": "on_stage_set",
            "trg_field_ref": 4,
            "filter_domain": "[('type', '=', 'opportunity'), ('stage_id', '=', 4)]",
        },
        [
            {
                "name": "Ghi nhận lời cảm ơn chốt đơn lên Chatter cơ hội",
                "state": "mail_post",
                "mail_post_method": "comment",
                "mail_post_autofollow": False,
                "template_id": tpl_id,
            },
        ],
    )

    # [R5] Based on date field (date_deadline + 1 ngày) -> Gắn tag 'Cơ hội nguội' + Create Activity To-Do
    upsert_rule(
        "[R5] Cơ hội quá hạn dự kiến chốt 1 ngày -> Gắn tag Nguội & Nhắc xử lý",
        {
            "model_id": m_lead,
            "trigger": "on_time",
            "trg_date_id": f_deadline,
            "trg_date_range": 1,
            "trg_date_range_type": "day",
            "filter_domain": "[('type', '=', 'opportunity'), ('probability', '<', 100), ('active', '=', True)]",
        },
        [
            {
                "name": "Gắn tag Cơ hội nguội",
                "state": "object_write",
                "update_path": "tag_ids",
                "update_field_id": f_tag_ids,
                "update_m2m_operation": "add",
                "evaluation_type": "value",
                "resource_ref": f"crm.tag,{cold_tag_id}",
            },
            {
                "name": "Tạo việc To-Do rà soát cơ hội quá hạn",
                "state": "next_activity",
                "activity_type_id": act_todo,
                "activity_summary": "Rà soát cơ hội quá hạn dự kiến chốt",
                "activity_date_deadline_range": 1,
                "activity_date_deadline_range_type": "days",
                "activity_user_type": "specific",
                "activity_user_id": uid,
            },
        ],
    )

    # =========================================================================
    # 2 RULE ON WEBHOOK TÁCH RIÊNG CHO WORDPRESS FORM & WOOCOMMERCE (A7e, A8a-b)
    # =========================================================================
    # Lưu trữ rule cũ [A4.8] nếu còn để không bị lẫn
    old_r1 = call("base.automation", "search", [("name", "=", "[A4.8] Webhook Đơn hàng WooCommerce (Order created)"), ("active", "=", True)])
    if old_r1:
        call("base.automation", "write", old_r1, {"active": False})

    wp_rid = upsert_rule(
        "[A8.1] Webhook Form Liên Hệ WordPress -> Tạo Lead",
        {
            "model_id": m_lead,
            "trigger": "on_webhook",
            "log_webhook_calls": True,
            "record_getter": "model.search([], limit=1)",
        },
        [
            {
                "name": "Xử lý Webhook Form WordPress tạo crm.lead",
                "state": "code",
                "code": "model.sudo()._th_handle_wp_form_webhook()",
            },
        ],
    )

    woo_rid = upsert_rule(
        "[A8.2] Webhook Đơn Hàng WooCommerce -> Tạo Đơn Bán sale.order",
        {
            "model_id": m_so,
            "trigger": "on_webhook",
            "log_webhook_calls": True,
            "record_getter": "model.search([], limit=1)",
        },
        [
            {
                "name": "Xử lý Webhook WooCommerce tạo sale.order (WC-*)",
                "state": "code",
                "code": "model.sudo()._th_handle_woo_order_webhook()",
            },
        ],
    )

    wh_info = call("base.automation", "read", [wp_rid, woo_rid], fields=["id", "name", "webhook_uuid", "url", "log_webhook_calls"])
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, "webhook_urls.json"), "w", encoding="utf-8") as f:
        json.dump(wh_info, f, ensure_ascii=False, indent=2)

    # =========================================================================
    # KIỂM CHỨNG ĐỦ CHỈ SỐ A7a-e
    # =========================================================================
    biz_rules = call("base.automation", "search_read",
                     [("model_id", "=", m_lead), ("active", "=", True),
                      ("trigger", "!=", "on_webhook"), ("name", "like", "[R")],
                     fields=["id", "name", "trigger", "filter_domain", "action_server_ids"])
    all_actions = []
    has_multi = False
    for r in biz_rules:
        assert r["filter_domain"], f"Rule thiếu domain: {r['name']}"
        acts = call("ir.actions.server", "read", r["action_server_ids"], fields=["state"])
        states = [a["state"] for a in acts]
        assert "code" not in states, f"Rule nghiệp vụ A7a-d không được dùng Execute Code: {r['name']}"
        if len(acts) >= 2:
            has_multi = True
        all_actions.extend(states)

    triggers = {r["trigger"] for r in biz_rules}
    action_types = set(all_actions)
    wh_cnt = call("base.automation", "search_count", [("trigger", "=", "on_webhook"), ("active", "=", True)])

    print("\n=== KIỂM KÊ A7a–e ===")
    print(f"Business rules (crm.lead, active, 0 code, 100% domain): {len(biz_rules)} (>=5)")
    print(f"Distinct triggers ({len(triggers)} >= 4): {sorted(triggers)}")
    print(f"Distinct actions ({len(action_types)} >= 4): {sorted(action_types)} | Multi-action rule: {has_multi}")
    print(f"Active On webhook rules: {wh_cnt} (>=2)")
    for w in wh_info:
        print(f"  -> {w['name']} | log_webhook_calls={w['log_webhook_calls']} | uuid={w['webhook_uuid']}")

    assert len(biz_rules) >= 5
    assert len(triggers) >= 4 and "on_time" in triggers and "on_stage_set" in triggers
    assert len(action_types) >= 4 and has_multi
    assert wh_cnt >= 2
    print("STEP 2 ASSERTIONS: ALL PASSED!")


if __name__ == "__main__":
    main()
