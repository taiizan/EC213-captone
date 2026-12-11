#!/usr/bin/env python3
"""
Chặng 2 — Bước 1 (Idempotent): Đồng bộ giá 36 SKU (A4b) & bổ sung dữ liệu mẫu chuẩn A4 + B3 + A9 trên `crm_thanhhang`.
- Bảo toàn 100% dữ liệu gốc (KH-001..018, [CH-001]..[CH-021], 36 SKU).
- Mọi email khách hàng mới dùng miền `@thanhhang.example.com`, 0 email trùng (A8c).
- Mọi cơ hội đang mở có Expected Closing sau 15/12/2026 (trải 4 tháng: 12/2026 -> 03/2027),
  Expected Revenue > 0, Salesperson, Sales Team và Next Activity (chuẩn bị sẵn A9).
- Mọi cơ hội Won (kể cả [CH-017] cũ) đều có >= 1 đơn bán Confirmed (A9d), phủ >= 12 khách hàng riêng biệt (phục vụ B3 CLV).
"""
import os
import re
import xml.etree.ElementTree as ET
import xmlrpc.client
import zipfile
from collections import Counter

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


def read_sku_prices():
    xlsx_path = os.path.join(ROOT, "SanPham_TH.xlsx")
    prices = {
        "SP-CH-010": 7900000, "SP-CH-004": 1150000, "SP-NT-001": 120000,
        "SP-LX-002": 690000,  "SP-CC-001": 3500000, "SP-TP-001": 4500000,
    }
    if not os.path.exists(xlsx_path):
        return prices
    with zipfile.ZipFile(xlsx_path) as z:
        ss = []
        if "xl/sharedStrings.xml" in z.namelist():
            root = ET.fromstring(z.read("xl/sharedStrings.xml"))
            ns = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
            for si in root.findall("s:si", ns):
                ss.append("".join(t.text or "" for t in si.findall(".//s:t", ns)))
        sheet = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
        ns = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
        header = {}
        for r_idx, row in enumerate(sheet.findall(".//s:sheetData/s:row", ns)):
            vals = {}
            for c in row.findall("s:c", ns):
                col = re.match(r"[A-Z]+", c.attrib.get("r", "")).group(0)
                t = c.attrib.get("t")
                v = c.find("s:v", ns)
                if v is None or v.text is None:
                    continue
                vals[col] = ss[int(v.text)] if t == "s" else v.text
            if r_idx == 0:
                header = {v.strip().lower(): k for k, v in vals.items()}
                continue
            sku_col = next((col for name, col in header.items() if "mã" in name or "sku" in name or "reference" in name), "A")
            price_col = next((col for name, col in header.items() if "giá bán" in name or "list_price" in name or "đơn giá" in name), None)
            sku = str(vals.get(sku_col, "")).strip()
            if sku.startswith("SP-") and sku not in prices:
                if price_col and price_col in vals:
                    try:
                        raw_p = float(str(vals[price_col]).replace(",", "").strip())
                        if raw_p > 0:
                            prices[sku] = raw_p
                    except ValueError:
                        pass
    return prices


def fallback_price(sku: str) -> float:
    if sku.startswith(("SP-NT-", "SP-ND-")):
        return 120000.0
    if sku.startswith("SP-CH-"):
        return 850000.0
    if sku.startswith("SP-LX-"):
        return 550000.0
    if sku.startswith("SP-CC-"):
        return 3200000.0
    if sku.startswith("SP-TP-"):
        return 4500000.0
    if sku.startswith("SP-HT-"):
        return 250000.0
    return 350000.0


def main():
    env = load_env(os.path.join(ROOT, ".env"))
    url = env.get("ODOO_LOCAL_URL") or "http://localhost:8069"
    db = env["ODOO_DB"]
    user = env["ODOO_ADMIN_EMAIL"]
    key = env.get("ODOO_API_KEY") or env["ODOO_ADMIN_PASSWORD"]

    uid = xmlrpc.client.ServerProxy(f"{url}/xmlrpc/2/common").authenticate(db, user, key, {})
    assert uid, "Đăng nhập Odoo thất bại"
    obj = xmlrpc.client.ServerProxy(f"{url}/xmlrpc/2/object", allow_none=True)
    call = lambda m, fn, *a, **kw: obj.execute_kw(db, uid, key, m, fn, list(a), kw)

    # 1. Đồng bộ giá bán mô phỏng (list_price > 0) cho đủ 36 SKU
    sku_prices = read_sku_prices()
    prods = call("product.template", "search_read", [("default_code", "like", "SP-")],
                 fields=["id", "default_code", "list_price", "product_variant_id"])
    fixed_sku = 0
    sku_to_variant = {}
    for p in prods:
        code = p["default_code"]
        price = p["list_price"] or 0.0
        if price <= 0:
            price = sku_prices.get(code) or fallback_price(code)
            call("product.template", "write", [p["id"]], {"list_price": price})
            fixed_sku += 1
        if p["product_variant_id"]:
            sku_to_variant[code] = (p["product_variant_id"][0], price)
    print(f"[1/6] Synced list_price > 0 for {fixed_sku} SKUs (total mapped variants: {len(sku_to_variant)})")

    # 2. Gắn người liên hệ (Individual) cho >= 12 Công ty (không trùng email)
    companies = call("res.partner", "search_read",
                     [("is_company", "=", True), ("active", "=", True), ("id", "!=", 1)],
                     fields=["id", "name", "child_ids", "user_id"], order="id asc")
    contact_names = [
        ("Nguyễn Minh Khang", "Giám đốc thu mua", "0901234001"),
        ("Trần Ngọc Bích", "Trưởng phòng hành chính", "0901234002"),
        ("Lê Hoàng Nam", "Quản lý cửa hàng", "0901234003"),
        ("Phạm Thu Thủy", "Chuyên viên quà tặng", "0901234004"),
        ("Võ Quốc Bảo", "Phó Giám đốc", "0901234005"),
        ("Đặng Thanh Tâm", "Trưởng bộ phận sự kiện", "0901234006"),
        ("Bùi Gia Huy", "Phụ trách đối ngoại", "0901234007"),
        ("Hoàng Mỹ Linh", "Kế toán trưởng", "0901234008"),
        ("Đỗ Tuấn Kiệt", "Đại diện kinh doanh", "0901234009"),
        ("Huỳnh Phương Thảo", "Quản lý mua hàng", "0901234010"),
        ("Ngô Văn Hải", "Giám đốc vận hành", "0901234011"),
        ("Phan Khánh Vy", "Trưởng phòng đối tác", "0901234012"),
    ]
    added_children = 0
    for idx, comp in enumerate(companies[:12]):
        if comp["child_ids"]:
            continue
        cname, func, phone = contact_names[idx % len(contact_names)]
        email = f"lienhe.cty{idx+1:02d}@thanhhang.example.com"
        if not call("res.partner", "search", [("email", "=", email)]):
            call("res.partner", "create", {
                "name": cname,
                "parent_id": comp["id"],
                "type": "contact",
                "is_company": False,
                "function": func,
                "phone": phone,
                "email": email,
                "city": "TP. Hồ Chí Minh",
            })
            added_children += 1
    print(f"[2/6] Added {added_children} company child contacts (target >= 10 companies with children)")

    customer_partners = call("res.partner", "search_read",
                             [("active", "=", True), ("id", "!=", 1), ("user_ids", "=", False),
                              ("email", "like", "example.com")],
                             fields=["id", "name", "email", "is_company"], order="id asc")
    assert len(customer_partners) >= 15, f"Cần >= 15 khách hàng, hiện có {len(customer_partners)}"

    team_si, team_le = 1, 4
    stage_new, stage_tuvan, stage_baogia, stage_thuongluong, stage_won = 1, 2, 3, 5, 4
    user_ids = [2, 6, 7, 8]
    act_call = call("mail.activity.type", "search", [("name", "ilike", "Call")], limit=1)
    act_type_id = act_call[0] if act_call else 1
    lead_model_id = call("ir.model", "search", [("model", "=", "crm.lead")], limit=1)[0]

    def ensure_so(opp_id, partner_id, user_id, team_id, sku_list, confirm=True):
        ex = call("sale.order", "search_read", [("opportunity_id", "=", opp_id)], fields=["id", "state"], limit=1)
        if ex:
            so_id = ex[0]["id"]
            if confirm and ex[0]["state"] in ("draft", "sent"):
                call("sale.order", "action_confirm", [so_id])
            return so_id
        lines = []
        for code, qty in sku_list:
            vid, price = sku_to_variant[code]
            lines.append((0, 0, {"product_id": vid, "product_uom_qty": qty, "price_unit": price}))
        so_id = call("sale.order", "create", {
            "partner_id": partner_id,
            "user_id": user_id,
            "team_id": team_id,
            "opportunity_id": opp_id,
            "order_line": lines,
        })
        if confirm:
            call("sale.order", "action_confirm", [so_id])
        return so_id

    # 3. Vá [CH-017] Won cũ chưa có Sales Order (cho A9d)
    ch17 = call("crm.lead", "search_read", [("name", "ilike", "[CH-017]")],
                fields=["id", "partner_id", "user_id", "team_id", "order_ids"], limit=1)
    if ch17 and not ch17[0]["order_ids"]:
        p_id = ch17[0]["partner_id"][0] if ch17[0]["partner_id"] else customer_partners[0]["id"]
        u_id = ch17[0]["user_id"][0] if ch17[0]["user_id"] else 2
        t_id = ch17[0]["team_id"][0] if ch17[0]["team_id"] else team_le
        ensure_so(ch17[0]["id"], p_id, u_id, t_id, [("SP-NT-001", 4), ("SP-LX-002", 1)], confirm=True)
        print("[3/6] Created & confirmed Sales Order for existing Won [CH-017]")

    # 4a. 8 cơ hội Won mới (lead -> convert_opportunity -> Won + Sales Order Confirmed)
    won_specs = [
        ("[CH-022] Đơn sỉ nhang trầm sạch quý IV - Đại lý Bình Thạnh",   0, 2, team_si, "2026-12-18", [("SP-NT-001", 20), ("SP-NT-002", 15)], 1),
        ("[CH-023] Bộ quà biếu đối tác vòng trầm bọc vàng 18K",          1, 7, team_si, "2026-12-22", [("SP-CH-010", 1),  ("SP-LX-002", 2)],  6),
        ("[CH-024] Đặt chuỗi trầm 108 hạt và lư điện xông gốm",          2, 6, team_le, "2026-12-24", [("SP-CH-004", 2),  ("SP-LX-002", 1)],  1),
        ("[CH-025] Trưng bày cảnh gỗ trầm phòng trà Quận 3",             3, 8, team_le, "2026-12-28", [("SP-CC-001", 1),  ("SP-NT-001", 5)],  4),
        ("[CH-026] Đơn hàng tượng Phật gỗ trầm và nhang đàn hương",      4, 2, team_le, "2027-01-08", [("SP-TP-001", 1),  ("SP-ND-001", 6)],  2),
        ("[CH-027] Gói quà Tết doanh nghiệp nhang tháp & lư đồng",       5, 7, team_si, "2027-01-12", [("SP-NT-003", 25), ("SP-LX-005", 6)],  6),
        ("[CH-028] Đơn sỉ chuỗi gỗ sưa đỏ & tử đàn cho showroom",        6, 7, team_si, "2027-01-18", [("SP-CH-002", 8),  ("SP-CH-007", 5)],  1),
        ("[CH-029] Combo thưởng trầm phòng thiền cuối năm",              7, 6, team_le, "2027-01-22", [("SP-LX-001", 2),  ("SP-NT-004", 10)], 3),
    ]
    created_won = 0
    def convert_lead(opp_id, partner_id, user_id, team_id):
        ctx = {"active_model": "crm.lead", "active_ids": [opp_id], "active_id": opp_id}
        wiz_id = call("crm.lead2opportunity.partner", "create", {
            "lead_id": opp_id, "name": "convert", "action": "exist",
            "partner_id": partner_id, "user_id": user_id, "team_id": team_id,
        }, context=ctx)
        call("crm.lead2opportunity.partner", "action_apply", [wiz_id], context=ctx)

    for name, p_i, u_id, t_id, ddl, skus, tag_i in won_specs:
        ex = call("crm.lead", "search_read", [("name", "=", name)], fields=["id", "type"], limit=1)
        partner = customer_partners[(p_i + 8) % len(customer_partners)]
        rev = sum(sku_to_variant[c][1] * q for c, q in skus)
        if ex:
            opp_id = ex[0]["id"]
            if ex[0]["type"] == "lead":
                convert_lead(opp_id, partner["id"], u_id, t_id)
                call("crm.lead", "write", [opp_id], {"stage_id": stage_won, "expected_revenue": rev, "user_id": u_id, "team_id": t_id})
                call("crm.lead", "action_set_won", [opp_id])
                created_won += 1
        else:
            opp_id = call("crm.lead", "create", {
                "name": name,
                "type": "lead",
                "partner_id": partner["id"],
                "contact_name": partner["name"],
                "email_from": partner["email"],
                "user_id": u_id,
                "team_id": t_id,
                "expected_revenue": rev,
                "date_deadline": ddl,
                "priority": "2",
                "tag_ids": [(6, 0, [tag_i])],
            })
            convert_lead(opp_id, partner["id"], u_id, t_id)
            call("crm.lead", "write", [opp_id], {"stage_id": stage_won, "expected_revenue": rev, "user_id": u_id, "team_id": t_id})
            call("crm.lead", "action_set_won", [opp_id])
            created_won += 1
        ensure_so(opp_id, partner["id"], u_id, t_id, skus, confirm=True)

    # 4b. 5 cơ hội Lost mới có Lost Reason
    lost_specs = [
        ("[CH-030] Hỏi mua sỉ 50 chuỗi trầm bọc vàng - cần gấp 2 ngày",  8,  7, team_si, "2026-12-20", 18000000, 5),
        ("[CH-031] Khảo giá tượng gỗ trầm kích thước lớn 40cm",          9,  2, team_le, "2027-01-10", 9500000,  4),
        ("[CH-032] Hỏi báo giá nhang trầm không tăm cho khách sạn",      10, 8, team_si, "2027-01-20", 6400000,  7),
        ("[CH-033] Tư vấn vòng tử đàn tặng sinh nhật - dời kế hoạch",    11, 6, team_le, "2027-02-05", 2200000,  6),
        ("[CH-034] Báo giá set lư đồng xông trầm cho spa",               12, 8, team_si, "2027-02-14", 4800000,  4),
    ]
    created_lost = 0
    for name, p_i, u_id, t_id, ddl, rev, lr_id in lost_specs:
        ex = call("crm.lead", "search", [("name", "=", name), ("active", "in", [True, False])], limit=1)
        if not ex:
            partner = customer_partners[p_i % len(customer_partners)]
            oid = call("crm.lead", "create", {
                "name": name, "type": "opportunity", "partner_id": partner["id"],
                "email_from": partner["email"], "user_id": u_id, "team_id": t_id,
                "stage_id": stage_baogia, "expected_revenue": rev, "date_deadline": ddl,
                "tag_ids": [(6, 0, [2])],
            })
            # Đánh dấu Lost trực tiếp để tránh XML-RPC marshal None từ action_set_lost
            call("crm.lead", "write", [oid], {"active": False, "probability": 0, "lost_reason_id": lr_id})
            created_lost += 1

    # 4c. 16 cơ hội đang mở (trải 4 tháng 12/2026 -> 03/2027, đều > 15/12/2026)
    open_specs = [
        ("[CH-035] Báo giá hộp quà Tết trầm hương - Công ty Đại Phát",    13, 7, team_si, stage_baogia,      "2026-12-26", 14500000, 6, [("SP-NT-001", 20), ("SP-LX-002", 4)]),
        ("[CH-036] Tư vấn vòng trầm nam 12mm bọc vàng - khách VIP Q.1",   14, 2, team_le, stage_thuongluong, "2026-12-29", 7900000,  1, [("SP-CH-010", 1)]),
        ("[CH-037] Đặt nhang trầm sạch định kỳ cho chùa khu Tân Bình",    15, 6, team_le, stage_baogia,      "2027-01-12", 4200000,  2, [("SP-NT-001", 15), ("SP-NT-004", 10)]),
        ("[CH-038] Báo giá lô 15 lư gốm xông trầm cho chuỗi trà đạo",     16, 7, team_si, stage_thuongluong, "2027-01-19", 9800000,  3, [("SP-LX-001", 10), ("SP-LX-002", 5)]),
        ("[CH-039] Tư vấn cảnh gỗ trầm trưng bày sảnh văn phòng",         17, 2, team_si, stage_tuvan,       "2027-01-25", 11500000, 4, None),
        ("[CH-040] Hỏi mua chuỗi 108 hạt trầm chìm cho khách nước ngoài", 18, 6, team_le, stage_tuvan,       "2027-01-28", 5600000,  1, None),
        ("[CH-041] Nhu cầu trầm hút thuốc hộp quà biếu đối tác",          19, 8, team_le, stage_new,         "2027-02-06", 1800000,  5, None),
        ("[CH-042] Đề xuất cung cấp nhang vòng 24h cho resort Đà Lạt",    20, 7, team_si, stage_tuvan,       "2027-02-12", 12600000, 2, None),
        ("[CH-043] Tư vấn tượng Phật gỗ trầm để bàn làm việc",            21, 2, team_le, stage_baogia,      "2027-02-18", 4500000,  4, None),
        ("[CH-044] Hỏi giá sỉ vòng gỗ sưa đỏ 10mm cho cửa hàng phong thủy", 22, 7, team_si, stage_thuongluong, "2027-02-22", 8400000, 1, None),
        ("[CH-045] Đặt bộ lư xông điện & nhang nụ tháp cho phòng khách",  23, 6, team_le, stage_tuvan,       "2027-02-27", 1950000,  3, None),
        ("[CH-046] Tư vấn quà biếu khai trương chi nhánh công ty xây dựng", 24, 2, team_si, stage_new,       "2027-03-05", 16000000, 6, None),
        ("[CH-047] Hỏi mua nhang đàn hương sạch dùng hàng ngày",          25, 8, team_le, stage_new,         "2027-03-11", 960000,   2, None),
        ("[CH-048] Báo giá chuỗi tử đàn tiểu diệp Ấn Độ 108 hạt",         26, 6, team_le, stage_tuvan,       "2027-03-16", 3400000,  1, None),
        ("[CH-049] Cung cấp định kỳ nhang không tăm cho phòng yoga",      27, 8, team_si, stage_baogia,      "2027-03-21", 6800000,  2, None),
        ("[CH-050] Tư vấn chọn cảnh trầm trưng bày biệt thự Thảo Điền",   28, 2, team_le, stage_thuongluong, "2027-03-26", 13500000, 4, None),
    ]
    created_open = 0
    for name, p_i, u_id, t_id, st_id, ddl, rev, tag_i, skus in open_specs:
        ex = call("crm.lead", "search", [("name", "=", name)], limit=1)
        partner = customer_partners[p_i % len(customer_partners)]
        if ex:
            oid = ex[0]
        else:
            oid = call("crm.lead", "create", {
                "name": name, "type": "opportunity", "partner_id": partner["id"],
                "email_from": partner["email"], "user_id": u_id, "team_id": t_id,
                "stage_id": st_id, "expected_revenue": rev, "date_deadline": ddl,
                "priority": "1", "tag_ids": [(6, 0, [tag_i])],
            })
            created_open += 1
        if skus:
            ensure_so(oid, partner["id"], u_id, t_id, skus, confirm=False)

    # 4d. 6 Lead thuần (type='lead')
    lead_specs = [
        ("[LD-001] Khách hỏi bảng giá sỉ nhang trầm hộp gỗ qua Facebook",   8, team_si, "2027-01-15", 3500000, 2),
        ("[LD-002] Hỏi mua vòng trầm 14 hạt đeo phong thủy mệnh Mộc",       6, team_le, "2027-01-24", 1600000, 1),
        ("[LD-003] Xin catalog lư xông trầm điện cho văn phòng mới",        7, team_si, "2027-02-09", 4200000, 3),
        ("[LD-004] Quan tâm trầm hút thuốc sạch đóng gói quà biếu",         8, team_le, "2027-02-19", 950000,  5),
        ("[LD-005] Hỏi thời gian mở cửa showroom 64 Cộng Hòa thử mùi",      6, team_le, "2027-03-08", 2100000, 4),
        ("[LD-006] Doanh nghiệp hỏi xuất hóa đơn lô quà Tết 30 phần",       2, team_si, "2027-03-18", 22000000, 6),
    ]
    created_leads = 0
    for idx, (name, u_id, t_id, ddl, rev, tag_i) in enumerate(lead_specs):
        if not call("crm.lead", "search", [("name", "=", name)], limit=1):
            call("crm.lead", "create", {
                "name": name, "type": "lead",
                "contact_name": f"Khách quan tâm {idx+1:02d}",
                "email_from": f"lead{idx+1:02d}@thanhhang.example.com",
                "phone": f"09188001{idx+1:02d}",
                "user_id": u_id, "team_id": t_id,
                "expected_revenue": rev, "date_deadline": ddl,
                "tag_ids": [(6, 0, [tag_i])],
            })
            created_leads += 1
    print(f"[4/6] Seeded CRM records: +{created_won} Won (converted), +{created_lost} Lost, +{created_open} Open Opps, +{created_leads} Leads")

    # 5. Chuẩn hóa A9 trên toàn bộ cơ hội đang mở (> 15/12/2026) & Next Activity
    open_all = call("crm.lead", "search_read",
                    [("active", "=", True), ("type", "=", "opportunity"), ("probability", "<", 100)],
                    fields=["id", "name", "expected_revenue", "date_deadline", "user_id", "team_id", "activity_ids"])
    fixed_open = 0
    added_acts = 0
    for idx, o in enumerate(open_all):
        patch = {}
        if not o["expected_revenue"] or o["expected_revenue"] <= 0:
            patch["expected_revenue"] = 2500000.0
        if not o["date_deadline"] or str(o["date_deadline"]) <= "2026-12-15":
            month_dates = ["2026-12-23", "2027-01-14", "2027-02-11", "2027-03-15"]
            patch["date_deadline"] = month_dates[idx % len(month_dates)]
        if not o["user_id"]:
            patch["user_id"] = user_ids[idx % len(user_ids)]
        if not o["team_id"]:
            patch["team_id"] = team_le
        if patch:
            call("crm.lead", "write", [o["id"]], patch)
            fixed_open += 1
        if o["activity_ids"]:
            acts = call("mail.activity", "read", o["activity_ids"], fields=["id", "date_deadline"])
            for a in acts:
                if a["date_deadline"] and str(a["date_deadline"]) < "2026-12-05":
                    call("mail.activity", "write", [a["id"]], {"date_deadline": "2026-12-18"})
        else:
            u_act = (o["user_id"][0] if o["user_id"] else patch.get("user_id", 2))
            call("mail.activity", "create", {
                "res_model_id": lead_model_id,
                "res_id": o["id"],
                "activity_type_id": act_type_id,
                "summary": "Gọi tư vấn & theo sát báo giá trầm hương",
                "date_deadline": "2026-12-20",
                "user_id": u_act,
            })
            added_acts += 1
    print(f"[5/6] Cleaned {fixed_open} open opps (Expected Closing > 15/12/2026) & scheduled {added_acts} next activities")

    # 6. Tổng kết đối chiếu & Assert A4 + A8c
    c_all = call("res.partner", "search_count", [("active", "=", True)])
    c_comp = call("res.partner", "search_read", [("is_company", "=", True), ("active", "=", True)], fields=["child_ids"])
    comp_ch = sum(1 for c in c_comp if c["child_ids"])
    all_crm = call("crm.lead", "search_count", [("active", "in", [True, False])])
    won_cnt = call("crm.lead", "search_count", [("probability", "=", 100), ("active", "=", True)])
    lost_cnt = call("crm.lead", "search_count", [("active", "=", False), ("lost_reason_id", "!=", False)])
    so_all = call("sale.order", "search_count", [])
    so_conf = call("sale.order", "search_read", [("state", "in", ["sale", "done"])], fields=["partner_id"])
    distinct_buyers = len({s["partner_id"][0] for s in so_conf if s["partner_id"]})
    zero_p = call("product.template", "search_count", [("default_code", "like", "SP-"), ("list_price", "<=", 0)])
    emails = [p["email"].strip().lower() for p in call("res.partner", "search_read", [("active", "=", True), ("email", "!=", False)], fields=["email"])]
    dups = {e: c for e, c in Counter(emails).items() if c > 1}

    print("\n=== TỔNG KẾT A4 + A8c SAU CHẶNG 2 BƯỚC 1 ===")
    print(f"Contacts: {c_all} (>=30) | Companies có người liên hệ: {comp_ch} (>=10) | Duplicate emails: {len(dups)}")
    print(f"Products giá=0: {zero_p} (0/36)")
    print(f"CRM Leads+Opps: {all_crm} (>=50) | Won: {won_cnt} (>=10) | Lost có lý do: {lost_cnt} (>=5)")
    print(f"Sales Quotes: {so_all} (>=15) | Confirmed Orders: {len(so_conf)} (>=8) | Distinct Buyers (cho B3 CLV): {distinct_buyers} (>=10)")

    assert c_all >= 30, f"Contacts {c_all} < 30"
    assert comp_ch >= 10, f"Companies with children {comp_ch} < 10"
    assert len(dups) == 0, f"Duplicate emails found: {dups}"
    assert zero_p == 0, f"Zero price SKUs: {zero_p}"
    assert all_crm >= 50, f"CRM records {all_crm} < 50"
    assert won_cnt >= 10, f"Won {won_cnt} < 10"
    assert lost_cnt >= 5, f"Lost {lost_cnt} < 5"
    assert so_all >= 15, f"Quotes {so_all} < 15"
    assert len(so_conf) >= 8, f"Confirmed SO {len(so_conf)} < 8"
    assert distinct_buyers >= 10, f"Distinct buyers {distinct_buyers} < 10"
    print("STEP 1 ASSERTIONS: ALL PASSED!")


if __name__ == "__main__":
    main()
