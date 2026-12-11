#!/usr/bin/env python3
"""
Chặng 2 — Bước 2 (Idempotent): Tạo & lưu 6 báo cáo Favorite Shared (A5 & B4) trên `crm_thanhhang`.
- 3 Favorite trên CRM -> Reporting -> Pipeline (`crm.lead`, action `crm.crm_opportunity_report_action`)
- 3 Favorite trên Sales -> Reporting -> Sales (`sale.report`, action `sale.action_order_report_all`)
- Đủ các chiều: Sales Team, Tháng, Nhân viên bán hàng và >= 1 Pivot 2 chiều.
"""
import json
import os
import xmlrpc.client

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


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

    crm_act = call("ir.model.data", "search_read",
                   [("module", "=", "crm"), ("name", "=", "crm_opportunity_report_action")],
                   fields=["res_id"], limit=1)[0]["res_id"]
    sale_act = call("ir.model.data", "search_read",
                    [("module", "=", "sale"), ("name", "=", "action_order_report_all")],
                    fields=["res_id"], limit=1)[0]["res_id"]

    favorites = [
        # 3 CRM Reporting Favorites (crm.lead)
        {
            "name": "[B4.1] Pipeline CRM theo Đội Kinh Doanh",
            "model_id": "crm.lead",
            "action_id": crm_act,
            "domain": "[('type', '=', 'opportunity')]",
            "context": json.dumps({
                "group_by": ["team_id"],
                "graph_mode": "bar",
                "graph_measure": "expected_revenue",
                "graph_groupbys": ["team_id"],
            }, ensure_ascii=False),
            "sort": "[]",
        },
        {
            "name": "[B4.2] Cơ hội & Doanh thu kỳ vọng theo Tháng",
            "model_id": "crm.lead",
            "action_id": crm_act,
            "domain": "[('type', '=', 'opportunity')]",
            "context": json.dumps({
                "group_by": ["date_deadline:month"],
                "graph_mode": "line",
                "graph_measure": "expected_revenue",
                "graph_groupbys": ["date_deadline:month"],
            }, ensure_ascii=False),
            "sort": "[]",
        },
        {
            "name": "[B4.3] Bảng chéo Pipeline Đội KD × Tháng (Pivot 2 chiều)",
            "model_id": "crm.lead",
            "action_id": crm_act,
            "domain": "[('type', '=', 'opportunity')]",
            "context": json.dumps({
                "pivot_measures": ["expected_revenue", "__count"],
                "pivot_row_groupby": ["team_id"],
                "pivot_column_groupby": ["date_deadline:month"],
            }, ensure_ascii=False),
            "sort": "[]",
        },
        # 3 Sales Reporting Favorites (sale.report)
        {
            "name": "[B4.4] Doanh thu bán hàng theo Nhân viên tư vấn",
            "model_id": "sale.report",
            "action_id": sale_act,
            "domain": "[('state', 'in', ['sale', 'done'])]",
            "context": json.dumps({
                "group_by": ["user_id"],
                "graph_mode": "bar",
                "graph_measure": "price_subtotal",
                "graph_groupbys": ["user_id"],
            }, ensure_ascii=False),
            "sort": "[]",
        },
        {
            "name": "[B4.5] Xu hướng Doanh số theo Tháng",
            "model_id": "sale.report",
            "action_id": sale_act,
            "domain": "[('state', 'in', ['sale', 'done'])]",
            "context": json.dumps({
                "group_by": ["date:month"],
                "graph_mode": "line",
                "graph_measure": "price_subtotal",
                "graph_groupbys": ["date:month"],
            }, ensure_ascii=False),
            "sort": "[]",
        },
        {
            "name": "[B4.6] Tỷ trọng Doanh số theo Nhóm sản phẩm & Đội KD (Pivot 2 chiều)",
            "model_id": "sale.report",
            "action_id": sale_act,
            "domain": "[('state', 'in', ['sale', 'done'])]",
            "context": json.dumps({
                "pivot_measures": ["price_subtotal", "__count"],
                "pivot_row_groupby": ["categ_id"],
                "pivot_column_groupby": ["team_id"],
            }, ensure_ascii=False),
            "sort": "[]",
        },
    ]

    for fav in favorites:
        vals = {**fav, "user_id": False, "active": True, "is_default": False}
        ex = call("ir.filters", "search", [("name", "=", fav["name"]), ("user_id", "=", False)], limit=1)
        if ex:
            call("ir.filters", "write", ex, vals)
            print("Updated Shared Favorite:", fav["name"])
        else:
            call("ir.filters", "create", vals)
            print("Created Shared Favorite:", fav["name"])

    saved = call("ir.filters", "search_read",
                 [("user_id", "=", False), ("name", "like", "[B4.")],
                 fields=["id", "name", "model_id", "action_id"])
    crm_cnt = sum(1 for f in saved if f["model_id"] == "crm.lead")
    sale_cnt = sum(1 for f in saved if f["model_id"] == "sale.report")
    print(f"\nVerified A5 Shared Favorites: total={len(saved)} (crm.lead={crm_cnt}, sale.report={sale_cnt})")
    assert len(saved) == 6 and crm_cnt == 3 and sale_cnt == 3
    print("STEP 2 ASSERTIONS: ALL PASSED!")


if __name__ == "__main__":
    main()
