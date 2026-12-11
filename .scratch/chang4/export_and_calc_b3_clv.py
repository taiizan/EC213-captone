import csv
import json
import os
import subprocess
import urllib.request

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ENV_PATH = os.path.join(ROOT, ".env")
CSV_OUT = os.path.join(ROOT, "output_baocao", "B3_Sales_Orders_Export.csv")
XLSX_OUT = os.path.join(ROOT, "output_baocao", "B3_CLV_KhachHang.xlsx")
MD_OUT = os.path.join(ROOT, "docs", "B3_CLV_Analysis.md")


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


class OdooJsonRpc:
    def __init__(self, url, db, uid, key):
        self.url = url.rstrip("/") + "/jsonrpc"
        self.db = db
        self.uid = uid
        self.key = key
        self._id = 0

    def execute_kw(self, model, method, args, kwargs=None):
        self._id += 1
        payload = {
            "jsonrpc": "2.0",
            "method": "call",
            "id": self._id,
            "params": {
                "service": "object",
                "method": "execute_kw",
                "args": [self.db, self.uid, self.key, model, method, args, kwargs or {}],
            },
        }
        req = urllib.request.Request(
            self.url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        if "error" in data:
            raise RuntimeError(f"Odoo error: {data['error']}")
        return data.get("result")


def fmt_vnd(val):
    return f"{round(val):,}".replace(",", ".")


def build_xlsx_via_container(orders, partner_map, rows, margin, lifespan, out_path):
    payload = {
        "orders": [
            [
                o["name"],
                o["date_order"],
                o["partner_id"][1],
                partner_map.get(o["partner_id"][0], {}).get("email") or "",
                o["user_id"][1] if o.get("user_id") else "",
                o["team_id"][1] if o.get("team_id") else "",
                o["state"],
                round(o.get("amount_untaxed") or 0),
                round(o.get("amount_total") or 0),
            ]
            for o in orders
        ],
        "clv_rows": [
            [
                idx,
                r["name"],
                r["type"],
                r["email"],
                r["orders"],
                round(r["revenue"]),
                round(r["aov"]),
                r["f_year"],
                margin,
                lifespan,
                round(r["clv"]),
                r["tier"],
            ]
            for idx, r in enumerate(rows, 1)
        ],
    }
    py_script = """
import json, sys
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

data = json.loads(sys.stdin.read())
wb = Workbook()
ws_clv = wb.active
ws_clv.title = "CLV_Analysis"
ws_orders = wb.create_sheet("Sales_Orders_Export")

hdr_fill = PatternFill("solid", fgColor="8F1D18")
hdr_font = Font(bold=True, color="FFFFFF")

ws_orders.append([
    "Order Reference", "Order Date", "Customer", "Customer Email",
    "Salesperson", "Sales Team", "Status", "Untaxed Amount (VND)", "Total (VND)"
])
for cell in ws_orders[1]:
    cell.fill = hdr_fill
    cell.font = hdr_font
for row in data["orders"]:
    ws_orders.append(row)

ws_clv.append([
    "STT", "Khách hàng", "Phân loại", "Email", "Số đơn (4 tháng)",
    "Tổng doanh thu (VND)", "AOV (VND)", "Tần suất F (đơn/năm)",
    "Biên LN gộp (M)", "Vòng đời T (năm)", "CLV (VND)", "Phân nhóm CLV"
])
for cell in ws_clv[1]:
    cell.fill = hdr_fill
    cell.font = hdr_font
for row in data["clv_rows"]:
    ws_clv.append(row)

for ws in (ws_orders, ws_clv):
    for col in ws.columns:
        max_len = max(len(str(c.value or "")) for c in col)
        ws.column_dimensions[col[0].column_letter].width = min(max_len + 4, 42)
    for r in ws.iter_rows(min_row=2):
        for c in r:
            if isinstance(c.value, int) and c.value >= 1000:
                c.number_format = "#,##0"
            c.alignment = Alignment(vertical="center")

wb.save("/tmp/B3_CLV_KhachHang.xlsx")
"""
    res = subprocess.run(
        ["docker", "exec", "-i", "odoo_crm_web", "python3", "-c", py_script],
        input=json.dumps(payload),
        text=True,
        capture_output=True,
        encoding="utf-8",
    )
    if res.returncode != 0:
        raise RuntimeError(f"Container openpyxl failed: {res.stderr}")
    subprocess.run(["docker", "cp", "odoo_crm_web:/tmp/B3_CLV_KhachHang.xlsx", out_path], check=True)


def main():
    env = load_env(ENV_PATH)
    db = env["ODOO_DB"]
    key = env["ODOO_API_KEY"]
    base_url = env.get("ODOO_PUBLIC_URL") or "https://odoo.tramhuongthanhhang.me"
    odoo = OdooJsonRpc(base_url, db, 2, key)

    orders = odoo.execute_kw(
        "sale.order",
        "search_read",
        [[("state", "in", ["sale", "done"])]],
        {
            "fields": [
                "name",
                "date_order",
                "partner_id",
                "user_id",
                "team_id",
                "state",
                "amount_untaxed",
                "amount_total",
            ],
            "order": "date_order asc, id asc",
        },
    )
    partner_ids = sorted({o["partner_id"][0] for o in orders if o.get("partner_id")})
    partners = odoo.execute_kw(
        "res.partner",
        "read",
        [partner_ids],
        {"fields": ["id", "name", "email", "is_company"]},
    )
    partner_map = {p["id"]: p for p in partners}

    os.makedirs(os.path.dirname(CSV_OUT), exist_ok=True)
    with open(CSV_OUT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "Order Reference",
                "Order Date",
                "Customer",
                "Customer Email",
                "Salesperson",
                "Sales Team",
                "Status",
                "Untaxed Amount (VND)",
                "Total (VND)",
            ]
        )
        for o in orders:
            pid = o["partner_id"][0]
            p = partner_map.get(pid, {})
            w.writerow(
                [
                    o["name"],
                    o["date_order"],
                    o["partner_id"][1],
                    p.get("email") or "",
                    o["user_id"][1] if o.get("user_id") else "",
                    o["team_id"][1] if o.get("team_id") else "",
                    "Sales Order" if o["state"] == "sale" else "Locked",
                    round(o.get("amount_untaxed") or 0),
                    round(o.get("amount_total") or 0),
                ]
            )

    MARGIN = 0.35
    LIFESPAN_YEARS = 3.0
    PERIOD_ANNUAL_FACTOR = 3.0

    cust_agg = {}
    for o in orders:
        pid = o["partner_id"][0]
        p = partner_map[pid]
        rec = cust_agg.setdefault(
            pid,
            {
                "id": pid,
                "name": p["name"],
                "email": p.get("email") or "",
                "type": "B2B/Công ty" if p.get("is_company") else "Cá nhân",
                "orders": 0,
                "revenue": 0.0,
            },
        )
        rec["orders"] += 1
        rec["revenue"] += float(o.get("amount_total") or 0.0)

    rows = []
    for rec in cust_agg.values():
        aov = rec["revenue"] / rec["orders"]
        f_year = rec["orders"] * PERIOD_ANNUAL_FACTOR
        clv = aov * f_year * MARGIN * LIFESPAN_YEARS
        if clv >= 30_000_000:
            tier = "Nhóm A – VIP / Kim Cương (>= 30 triệu)"
        elif clv >= 15_000_000:
            tier = "Nhóm B – Tiềm năng / Vàng (15–30 triệu)"
        else:
            tier = "Nhóm C – Phổ thông / Bạc (< 15 triệu)"
        rec["aov"] = aov
        rec["f_year"] = f_year
        rec["clv"] = clv
        rec["tier"] = tier
        rows.append(rec)

    rows.sort(key=lambda r: r["clv"], reverse=True)
    assert len(rows) >= 10, f"Expected >= 10 distinct customers, got {len(rows)}"

    build_xlsx_via_container(orders, partner_map, rows, MARGIN, LIFESPAN_YEARS, XLSX_OUT)

    total_rev = sum(r["revenue"] for r in rows)
    total_clv = sum(r["clv"] for r in rows)
    tier_counts = {}
    for r in rows:
        tier_counts[r["tier"]] = tier_counts.get(r["tier"], 0) + 1

    lines = [
        "# B3 · Phân tích Giá trị Vòng đời Khách hàng (CLV)",
        "",
        f"- **Nguồn dữ liệu:** Xuất trực tiếp từ Odoo 18 (`Sales › Orders`, lọc trạng thái `Sales Order` đã xác nhận), tổng **{len(orders)} đơn bán** của **{len(rows)} khách hàng** riêng biệt (kỳ 09/2026–12/2026).",
        f"- **File dữ liệu gốc đính kèm:** [B3_Sales_Orders_Export.csv](file:///c:/Users/NHAN%20TAI/odoo%20crm%20thanh%20h%E1%BA%B1ng/output_baocao/B3_Sales_Orders_Export.csv) và bảng tính [B3_CLV_KhachHang.xlsx](file:///c:/Users/NHAN%20TAI/odoo%20crm%20thanh%20h%E1%BA%B1ng/output_baocao/B3_CLV_KhachHang.xlsx).",
        "",
        "## 1. Công thức và ý nghĩa từng tham số",
        "",
        "$$CLV = AOV \\times F \\times M \\times T$$",
        "",
        "- **$AOV$ (Average Order Value — Giá trị đơn hàng trung bình):** $= \\frac{\\text{Tổng doanh thu của khách hàng}}{\\text{Số đơn hàng}}$ (VNĐ/đơn).",
        "- **$F$ (Purchase Frequency — Tần suất mua quy đổi/năm):** Số đơn thực tế trong 4 tháng quan sát (09–12/2026) nhân hệ số quy đổi năm ($\\times 3$) để phản ánh mức mua hàng năm.",
        "- **$M$ (Gross Profit Margin — Tỷ suất lợi nhuận gộp):** Lấy mức **35% (`0,35`)**, phản ánh biên lợi nhuận gộp đặc thù ngành bán lẻ & quà tặng trầm hương tự nhiên (trầm nụ, nhang trầm, vòng tay trầm).",
        "- **$T$ (Customer Lifespan — Thời gian gắn bó kỳ vọng):** Lấy mốc **3 năm** cho nhóm khách hàng thưởng trầm định kỳ và đối tác quà tặng doanh nghiệp.",
        "",
        "## 2. Bảng tính CLV chi tiết cho 11 khách hàng",
        "",
        "| STT | Khách hàng | Loại | Số đơn | Tổng doanh thu (VNĐ) | AOV (VNĐ) | F (đơn/năm) | CLV (VNĐ) | Phân nhóm |",
        "| :---: | :--- | :---: | :---: | ---: | ---: | :---: | ---: | :--- |",
    ]
    for idx, r in enumerate(rows, 1):
        lines.append(
            f"| {idx} | {r['name']} | {r['type']} | {r['orders']} | {fmt_vnd(r['revenue'])} | {fmt_vnd(r['aov'])} | {int(r['f_year'])} | **{fmt_vnd(r['clv'])}** | {r['tier'].split(' – ')[0]} |"
        )
    lines.extend(
        [
            "",
            f"- **Tổng doanh thu đã xác nhận (11 khách hàng):** `{fmt_vnd(total_rev)} VNĐ`.",
            f"- **Tổng giá trị vòng đời kỳ vọng (Total CLV 3 năm):** `{fmt_vnd(total_clv)} VNĐ`.",
            "",
            "## 3. Phân nhóm khách hàng theo CLV & Hành động đề xuất (`B3b`)",
            "",
            "| Phân nhóm CLV | Ngưỡng CLV (3 năm) | Số lượng KH | Hành động chăm sóc & tăng doanh thu trên Odoo CRM |",
            "| :--- | :--- | :---: | :--- |",
            f"| **Nhóm A — VIP / Kim Cương** | $\\ge 30.000.000$ VNĐ | {tier_counts.get('Nhóm A – VIP / Kim Cương (>= 30 triệu)', 0)} | **Hành động 1:** Gắn tag `VIP` và phân Trưởng nhóm theo dõi (Follower) trực tiếp trên Odoo; gửi mẫu thử trầm cao cấp/chế tác theo yêu cầu trước mỗi dịp Tết & lễ lớn, kèm ưu đãi chiết khấu đơn sỉ 10–15% để giữ vững thời gian gắn bó $T \\ge 3$ năm. |",
            f"| **Nhóm B — Tiềm năng / Vàng** | $15.000.000 \\le \\text{{CLV}} < 30.000.000$ VNĐ | {tier_counts.get('Nhóm B – Tiềm năng / Vàng (15–30 triệu)', 0)} | **Hành động 2:** Tạo Automation Rule nhắc nhân viên kinh doanh gọi hỏi thăm & tạo cơ hội **Bán thêm / Bán chéo (Upsell)** (ví dụ khách mua vòng tay 108 hạt được gợi ý thêm hộp nhang trầm / lư đốt đồng) nhằm nâng $AOV$ thêm 20–30%. |",
            f"| **Nhóm C — Phổ thông / Bạc** | $< 15.000.000$ VNĐ | {tier_counts.get('Nhóm C – Phổ thông / Bạc (< 15 triệu)', 0)} | **Hành động 3:** CSKH lên lịch Activity tự động nhắc tái mua nhang trầm/trầm nụ sau 30–45 ngày kể từ khi giao hàng kèm mã ưu đãi đơn kế tiếp để tăng tần suất mua lặp lại $F$. |",
        ]
    )
    with open(MD_OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    print(f"[PASS] Exported {len(orders)} orders / {len(rows)} customers -> {CSV_OUT}")
    print(f"[PASS] Generated CLV Excel -> {XLSX_OUT}")
    print(f"[PASS] Generated CLV Markdown -> {MD_OUT}")


if __name__ == "__main__":
    main()
