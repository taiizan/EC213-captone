"""
Bộ công cụ (Tools) kết nối trực tiếp Odoo 18 Community & Telegram Bot
Phục vụ AI Agent Nhóm 06 (Trầm Hương Thanh Hằng - Tiêu chí B10).
Toàn bộ khóa bí mật đọc từ file .env, tuyệt đối không hardcode.
"""

import datetime
import json
import os
import urllib.request
import xmlrpc.client

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ENV_PATH = os.path.join(ROOT_DIR, ".env")


def load_env(path=ENV_PATH):
    """Đọc biến môi trường từ file .env (chỉ lấy dòng hợp lệ key=value)."""
    data = {}
    if not os.path.exists(path):
        return data
    with open(path, encoding="utf-8") as f:
        for line in f:
            s = line.strip()
            if not s or s.startswith("#") or "=" not in s:
                continue
            k, v = s.split("=", 1)
            data[k.strip()] = v.strip().strip('"').strip("'")
    return data


class OdooTools:
    """Tập hợp 4 Tool chuẩn mà 2 AI Agent được phép gọi sang Odoo 18 & Telegram."""

    def __init__(self):
        self.env = load_env()
        self.local_url = (self.env.get("ODOO_LOCAL_URL") or "http://localhost:8069").rstrip("/")
        self.public_url = (self.env.get("ODOO_URL") or "https://odoo.tramhuongthanhhang.me").rstrip("/")
        self.db = self.env.get("ODOO_DB", "crm_thanhhang")
        self.user = self.env["ODOO_ADMIN_EMAIL"]
        self.api_key = self.env.get("ODOO_API_KEY") or self.env["ODOO_ADMIN_PASSWORD"]

        common = xmlrpc.client.ServerProxy(f"{self.local_url}/xmlrpc/2/common")
        self.uid = common.authenticate(self.db, self.user, self.api_key, {})
        if not self.uid:
            raise RuntimeError("Không xác thực được với Odoo 18 XML-RPC.")
        self.models = xmlrpc.client.ServerProxy(f"{self.local_url}/xmlrpc/2/object")

    def execute(self, model, method, args, kwargs=None):
        """Hàm gọi chung Odoo External API bằng API Key."""
        return self.models.execute_kw(self.db, self.uid, self.api_key, model, method, args, kwargs or {})

    # --- TOOL 1: Đọc danh mục 36 sản phẩm trầm hương thật từ Odoo ---
    def get_products_36(self):
        rows = self.execute(
            "product.template",
            "search_read",
            [[("default_code", "like", "SP-"), ("active", "=", True)]],
            {"fields": ["id", "default_code", "name", "list_price", "categ_id"], "order": "default_code asc"},
        )
        return [
            {
                "id": r["id"],
                "sku": r["default_code"],
                "name": r["name"],
                "price": float(r["list_price"] or 0),
                "category": r["categ_id"][1] if r.get("categ_id") else "Trầm hương",
            }
            for r in rows
        ]

    # --- TOOL 2: Tạo Lead tư vấn trực tiếp vào CRM Odoo 18 ---
    def create_consult_lead(self, contact_name, phone, email, query_text, recommended, budget_vnd=0, element=""):
        # Lấy hoặc tạo UTM Source 'AI Agent Tư Vấn'
        src_ids = self.execute("utm.source", "search", [[("name", "=", "AI Agent Tư Vấn")]], {"limit": 1})
        if src_ids:
            source_id = src_ids[0]
        else:
            source_id = self.execute("utm.source", "create", [{"name": "AI Agent Tư Vấn"}])

        # Phân luồng Sales Team tự động theo ngân sách (>= 10 triệu -> Đội Sỉ & B2B)
        team_keyword = "Sỉ" if budget_vnd >= 10_000_000 else "Lẻ"
        team_ids = self.execute("crm.team", "search", [[("name", "ilike", team_keyword)]], {"limit": 1})
        team_id = team_ids[0] if team_ids else False

        sku_lines = "\n".join(
            f"- [{item['sku']}] {item['name']} ({int(item['price']):,} VNĐ)".replace(",", ".")
            for item in recommended
        )
        est_rev = sum(item["price"] for item in recommended[:1]) if recommended else float(budget_vnd or 1_000_000)
        desc_html = (
            f"<p><strong>Yêu cầu khách hàng (qua AI Agent B10):</strong> {query_text}</p>"
            f"<p><strong>Ngũ hành nhận diện:</strong> {element or 'Tất cả mệnh'} | "
            f"<strong>Ngân sách ước tính:</strong> {int(budget_vnd):,} VNĐ</p>"
            f"<p><strong>Top SKU AI đề xuất từ kho 36 sản phẩm Odoo:</strong><br/>"
            + sku_lines.replace("\n", "<br/>")
            + "</p>"
        ).replace(",", ".")

        vals = {
            "name": f"Tư vấn quà trầm ({element or 'Tự nhiên'}) - {contact_name}",
            "type": "lead",
            "contact_name": contact_name,
            "phone": phone,
            "email_from": email,
            "expected_revenue": est_rev,
            "source_id": source_id,
            "team_id": team_id,
            "user_id": self.uid,
            "description": desc_html,
        }
        lead_id = self.execute("crm.lead", "create", [vals])
        return {
            "lead_id": lead_id,
            "lead_name": vals["name"],
            "lead_url": f"{self.public_url}/odoo/crm/{lead_id}",
        }

    # --- TOOL 3: Quét toàn bộ chỉ số sức khỏe Pipeline A9 & A8c ---
    def fetch_pipeline_metrics(self):
        today = datetime.date.today().isoformat()
        open_opps = self.execute(
            "crm.lead",
            "search_read",
            [[("active", "=", True), ("type", "=", "opportunity"), ("probability", "<", 100)]],
            {"fields": ["id", "name", "expected_revenue", "date_deadline", "activity_ids", "user_id", "team_id"]},
        )
        won_opps = self.execute(
            "crm.lead",
            "search_read",
            [[("probability", "=", 100)]],
            {"fields": ["id", "name", "expected_revenue", "order_ids"]},
        )
        overdue_acts = self.execute(
            "mail.activity",
            "search_read",
            [[("res_model", "=", "crm.lead"), ("date_deadline", "<", today)]],
            {"fields": ["id", "summary", "date_deadline", "user_id"]},
        )
        partners = self.execute("res.partner", "search_read", [[("active", "=", True)]], {"fields": ["email"]})
        emails = [p["email"].strip().lower() for p in partners if p.get("email")]
        dup_emails = sorted(e for e in set(emails) if emails.count(e) > 1)

        total_open = len(open_opps)
        with_act = sum(1 for o in open_opps if o.get("activity_ids"))
        zero_rev = sum(1 for o in open_opps if float(o.get("expected_revenue") or 0) <= 0)
        past_closing = sum(1 for o in open_opps if not o.get("date_deadline") or o["date_deadline"] < today)
        won_with_so = sum(1 for w in won_opps if w.get("order_ids"))

        # Chấm điểm sức khỏe Pipeline (thang 100)
        score = 100
        act_pct = round(with_act * 100.0 / total_open, 1) if total_open else 100.0
        if act_pct < 80:
            score -= 25
        score -= min(25, len(overdue_acts) * 8)
        score -= min(20, zero_rev * 5 + past_closing * 5)
        score -= min(15, len(dup_emails) * 5)
        if won_opps and won_with_so < len(won_opps):
            score -= 15
        score = max(0, score)

        top_open = sorted(open_opps, key=lambda o: float(o.get("expected_revenue") or 0), reverse=True)[:3]
        return {
            "checked_at": datetime.datetime.now().strftime("%d/%m/%Y %H:%M"),
            "health_score": score,
            "total_open": total_open,
            "open_with_activity": with_act,
            "open_activity_pct": act_pct,
            "overdue_activities": len(overdue_acts),
            "zero_revenue_open": zero_rev,
            "past_closing_open": past_closing,
            "won_total": len(won_opps),
            "won_with_order": won_with_so,
            "duplicate_emails": len(dup_emails),
            "total_open_revenue": sum(float(o.get("expected_revenue") or 0) for o in open_opps),
            "top_priority_opps": [
                {
                    "id": o["id"],
                    "name": o["name"],
                    "revenue": float(o.get("expected_revenue") or 0),
                    "deadline": o.get("date_deadline") or "",
                    "owner": o["user_id"][1] if o.get("user_id") else "Chưa phân công",
                }
                for o in top_open
            ],
        }

    # --- TOOL 4: Gửi báo cáo sang nhóm Telegram của nhóm ---
    def send_telegram_report(self, text):
        token = self.env.get("TELEGRAM_BOT_TOKEN")
        chat_id = self.env.get("TELEGRAM_CHAT_ID")
        if not token or not chat_id:
            return {"ok": False, "error": "Chưa cấu hình TELEGRAM_BOT_TOKEN hoặc TELEGRAM_CHAT_ID trong .env"}
        url = f"https://api.telegram.org/bot{token}/sendMessage"
        payload = json.dumps({"chat_id": chat_id, "text": text}).encode("utf-8")
        req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode("utf-8"))
