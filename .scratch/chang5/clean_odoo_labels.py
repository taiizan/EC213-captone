# -*- coding: utf-8 -*-
"""Gỡ bỏ các mã tiền tố ngoặc vuông rườm rà ([B4.x], [R1]..[R5], [A7f], [A8.x], [B2-Txx], [WP-Form]) trên Odoo crm_thanhhang."""

import os
import xmlrpc.client

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ENV_PATH = os.path.join(ROOT, ".env")


def load_env(path):
    d = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            s = line.strip()
            if s and not s.startswith("#") and "=" in s:
                k, v = s.split("=", 1)
                d[k.strip()] = v.strip().strip('"').strip("'")
    return d


def main():
    env = load_env(ENV_PATH)
    url = (env.get("ODOO_LOCAL_URL") or "http://localhost:8069").rstrip("/")
    db = env["ODOO_DB"]
    user = env["ODOO_ADMIN_EMAIL"]
    key = env.get("ODOO_API_KEY") or env["ODOO_ADMIN_PASSWORD"]

    common = xmlrpc.client.ServerProxy(f"{url}/xmlrpc/2/common")
    uid = common.authenticate(db, user, key, {})
    assert uid, "Failed to authenticate with local Odoo"
    models = xmlrpc.client.ServerProxy(f"{url}/xmlrpc/2/object")

    def ex(model, method, args, kw=None):
        return models.execute_kw(db, uid, key, model, method, args, kw or {})

    # 1. Clean 6 Shared Favorites (ir.filters)
    filter_map = {
        "[B4.1]": "Pipeline CRM theo Đội Kinh Doanh",
        "[B4.2]": "Cơ hội và Doanh thu kỳ vọng theo Tháng",
        "[B4.3]": "Bảng chéo Pipeline theo Đội Kinh Doanh và Tháng",
        "[B4.4]": "Doanh thu bán hàng theo Nhân viên tư vấn",
        "[B4.5]": "Xu hướng Doanh số theo Tháng",
        "[B4.6]": "Tỷ trọng Doanh số theo Nhóm sản phẩm",
    }
    filters = ex("ir.filters", "search_read", [[("name", "like", "[B4.")]], {"fields": ["id", "name"]})
    for flt in filters:
        for prefix, clean_name in filter_map.items():
            if flt["name"].startswith(prefix):
                ex("ir.filters", "write", [[flt["id"]], {"name": clean_name}])
                print(f"[FILTER] id={flt['id']}: {flt['name']} -> {clean_name}")
                break

    # 2. Clean Automation Rules (base.automation) preserving trigger, domain, actions
    rule_map = {
        "[R1]": "Lead mới có nguồn - Giao việc gọi 24h và ưu tiên 1 sao",
        "[R2]": "Chuyển sang Đã gửi báo giá - Nhắc theo dõi sau 3 ngày",
        "[R3]": "Cơ hội từ 10 triệu - Ưu tiên 3 sao và thêm Nhóm trưởng",
        "[R4]": "Cơ hội Chốt đơn - Gửi lời cảm ơn trên Chatter",
        "[R5]": "Cơ hội quá hạn dự kiến chốt 1 ngày - Gắn tag Nguội và nhắc xử lý",
        "[A7f]": "Cơ hội Chốt đơn - Gửi thông báo sang n8n và Telegram",
        "[A8.1]": "Webhook nhận biểu mẫu liên hệ từ Website WordPress",
        "[A8.2]": "Webhook đồng bộ đơn hàng từ WooCommerce",
    }
    rules = ex("base.automation", "search_read", [[]], {"fields": ["id", "name", "active"]})
    for rl in rules:
        for prefix, clean_name in rule_map.items():
            if rl["name"].startswith(prefix):
                for ctx_lang in ({"lang": "en_US"}, {"lang": "vi_VN"}):
                    ex("base.automation", "write", [[rl["id"]], {"name": clean_name}], {"context": ctx_lang})
                print(f"[RULE] id={rl['id']} (active={rl['active']}): {rl['name']} -> {clean_name}")
                break

    # 3. Clean B2 & B6 sample records (strictly keeping sources, teams, partner links intact)
    lead_updates = {
        108: "Yêu cầu tư vấn quà trầm doanh nghiệp - Hệ thống Spa Thiền Việt",
        109: "Hỏi mua sáp thơm tổng hợp ngoài danh mục trầm tự nhiên",
        104: "Tư vấn vòng trầm 108 hạt - Nguyễn Văn Minh",
    }
    for lid, clean_name in lead_updates.items():
        found = ex("crm.lead", "search_read", [[("id", "=", lid), ("active", "in", [True, False])]], {"fields": ["id", "name"]})
        if found:
            ex("crm.lead", "write", [[lid], {"name": clean_name}])
            print(f"[LEAD] id={lid}: {found[0]['name']} -> {clean_name}")

    # Clean project.task id=1
    tasks = ex("project.task", "search_read", [[("id", "=", 1)]], {"fields": ["id", "name"]})
    if tasks:
        clean_task = "Bàn giao 20 lư điện và gửi hướng dẫn bảo quản trầm - Hệ thống Spa Thiền Việt"
        for ctx_lang in ({"lang": "en_US"}, {"lang": "vi_VN"}):
            ex("project.task", "write", [[1], {"name": clean_task}], {"context": ctx_lang})
        print(f"[TASK] id=1: {tasks[0]['name']} -> {clean_task}")

    # Clean mail.activity id=69 if present
    acts = ex("mail.activity", "search_read", [[("id", "=", 69)]], {"fields": ["id", "summary"]})
    if acts:
        clean_act = "Gọi hỏi thăm và nhắc tái mua trầm nụ cho Hệ thống Spa Thiền Việt"
        ex("mail.activity", "write", [[69], {"summary": clean_act}])
        print(f"[ACTIVITY] id=69: {acts[0]['summary']} -> {clean_act}")

    # 4. Also clean any leftover 'Lead tạo từ Postman' duplicate if >1, keeping id=105 clean
    postman_leads = ex("crm.lead", "search_read", [[("name", "=", "Lead tạo từ Postman"), ("active", "in", [True, False])]], {"fields": ["id", "name"], "order": "id asc"})
    print("[POSTMAN_LEADS]", postman_leads)

    print("[PASS] Cleaned cluttered bracket codes on Odoo crm_thanhhang")


if __name__ == "__main__":
    main()
