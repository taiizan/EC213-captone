#!/usr/bin/env python3
"""
Kiểm kê CHỈ ĐỌC các tiêu chí A1–A3 (+ một phần A4/A8c) trên Odoo 18 Community `crm_thanhhang`.
- Đọc thông tin kết nối từ .env (không in khóa ra màn hình).
- Chỉ gọi search_count / search_read / read  -> không ghi dữ liệu.
Chạy: py -3 .scratch/chang1/audit_a1_a3.py
"""
import os
import xmlrpc.client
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


env = load_env(os.path.join(ROOT, ".env"))
URL = env.get("ODOO_LOCAL_URL") or "http://localhost:8069"
DB = env["ODOO_DB"]
USER = env["ODOO_ADMIN_EMAIL"]
KEY = env.get("ODOO_API_KEY") or env["ODOO_ADMIN_PASSWORD"]

common = xmlrpc.client.ServerProxy(f"{URL}/xmlrpc/2/common")
uid = common.authenticate(DB, USER, KEY, {})
assert uid, "Đăng nhập thất bại"
obj = xmlrpc.client.ServerProxy(f"{URL}/xmlrpc/2/object", allow_none=True)


def call(model, method, *args, **kw):
    return obj.execute_kw(DB, uid, KEY, model, method, list(args), kw)


def count(model, domain=None):
    return call(model, "search_count", domain or [])


def has_model(model):
    return count("ir.model", [("model", "=", model)]) > 0


def mark(ok):
    return "PASS" if ok else "FAIL"


report = []


def check(code, label, ok, detail=""):
    report.append((code, label, ok, detail))


# ---------- A1. Công ty, User, Phòng ban, Phân quyền, Document Layout ----------
company = call("res.company", "search_read", [], fields=["name", "currency_id", "street", "city", "logo", "primary_color", "external_report_layout_id"], limit=1)[0]
check("A1a", "Công ty VND + địa chỉ + logo",
      company["currency_id"][1] == "VND" and bool(company["street"]) and bool(company["logo"]),
      f"{company['name']} | {company['currency_id'][1]} | {company['street']}, {company['city']}")

users = call("res.users", "search_read", [("share", "=", False), ("active", "=", True)],
             fields=["name", "login", "tz", "lang", "image_128"])
users = [u for u in users if u["login"] not in ("__system__", "public", "default")]
no_avatar = [u["login"] for u in users if not u["image_128"]]
bad_tz = [u["login"] for u in users if u["tz"] != "Asia/Ho_Chi_Minh"]
vi_users = [u["login"] for u in users if u["lang"] == "vi_VN"]
check("A1b", "Mọi user có avatar + TZ Asia/Ho_Chi_Minh + >=1 user Tiếng Việt",
      not no_avatar and not bad_tz and len(vi_users) >= 1,
      f"{len(users)} users | thiếu avatar={no_avatar} | sai TZ={bad_tz} | vi_VN={vi_users}")

uit_users = [u["login"] for u in users if u["login"].endswith("@gm.uit.edu.vn")]
check("A1b+", "Đủ 4 user email UIT", len(uit_users) >= 4, f"{uit_users}")

if has_model("hr.department"):
    depts = call("hr.department", "search_read", [], fields=["name", "total_employee"])
    ok_depts = [d for d in depts if d["total_employee"] >= 1]
    check("A1c", ">=3 phòng ban, mỗi phòng >=1 nhân viên", len(ok_depts) >= 3,
          ", ".join(f"{d['name']}({d['total_employee']})" for d in depts))
else:
    check("A1c", ">=3 phòng ban", False, "Chưa cài app Employees")

g_all = call("ir.model.data", "search_read", [("module", "=", "sales_team"), ("name", "in", ["group_sale_salesman_all_leads", "group_sale_salesman"])], fields=["name", "res_id"])
gid = {g["name"]: g["res_id"] for g in g_all}
all_docs = call("res.users", "search_read", [("groups_id", "in", [gid["group_sale_salesman_all_leads"]]), ("share", "=", False)], fields=["login"])
own_only = call("res.users", "search_read", [("groups_id", "in", [gid["group_sale_salesman"]]), ("groups_id", "not in", [gid["group_sale_salesman_all_leads"]]), ("share", "=", False)], fields=["login"])
check("A1d", ">=1 user All Documents & >=1 user Own Documents Only",
      len(all_docs) >= 1 and len(own_only) >= 1,
      f"All={[u['login'] for u in all_docs]} | Own={[u['login'] for u in own_only]}")

layout = company["external_report_layout_id"][1] if company["external_report_layout_id"] else "(chưa chọn)"
check("A1e", "Document Layout + màu nhận diện khác mặc định",
      bool(company["external_report_layout_id"]) and (company.get("primary_color") or "").upper() not in ("", "#000000"),
      f"layout={layout} | primary_color={company.get('primary_color')}")

# ---------- A2. Sales Teams, Stages, Tags, Lost Reasons, Settings ----------
teams = call("crm.team", "search_read", [], fields=["name", "user_id", "member_ids", "invoiced_target", "alias_name"])
good_teams = [t for t in teams if t["user_id"] and len(t["member_ids"]) >= 2 and (t["invoiced_target"] or 0) > 0]
check("A2a", ">=2 Sales Teams (Leader, >=2 members, Invoicing Target>0, alias)",
      len(good_teams) >= 2 and all(t["alias_name"] for t in good_teams),
      " | ".join(f"{t['name']}: leader={bool(t['user_id'])}, members={len(t['member_ids'])}, target={t['invoiced_target']}, alias={t['alias_name']}" for t in teams))

stages = call("crm.stage", "search_read", [], fields=["name", "sequence"], order="sequence")
default_names = {"New", "Qualified", "Proposition", "Won"}
new_names = [s["name"] for s in stages if s["name"] not in default_names]
check("A2b", ">=5 Stages (>=3 tên mới)", len(stages) >= 5 and len(new_names) >= 3, " -> ".join(s["name"] for s in stages))

tags = count("crm.tag")
check("A2c", ">=5 CRM Tags", tags >= 5, f"{tags} tags")

lost = call("crm.lost.reason", "search_read", [], fields=["name"])
default_lost = {"Too expensive", "We don't have people/skills", "Not enough stock"}
custom_lost = [l["name"] for l in lost if l["name"] not in default_lost]
check("A2d", ">=4 Lost Reasons tự tạo", len(custom_lost) >= 4, f"{custom_lost}")

grp = lambda mod, name: call("ir.model.data", "search_read", [("module", "=", mod), ("name", "=", name)], fields=["res_id"])
admin_groups = call("res.users", "read", [uid], fields=["groups_id"])[0]["groups_id"]
g_leads = grp("crm", "group_use_lead")
g_disc = grp("sale", "group_discount_per_so_line")
check("A2e", "Bật Leads (CRM) & Discounts (Sales)",
      bool(g_leads) and g_leads[0]["res_id"] in admin_groups and bool(g_disc) and g_disc[0]["res_id"] in admin_groups,
      f"Leads={'ON' if g_leads and g_leads[0]['res_id'] in admin_groups else 'OFF'} | Discounts={'ON' if g_disc and g_disc[0]['res_id'] in admin_groups else 'OFF'}")

mods = call("ir.module.module", "search_read", [("name", "in", ["crm", "sale_management", "account", "contacts", "calendar", "hr", "project", "base_automation", "th_crm_social_webhook", "th_crm_social_report"])], fields=["name", "state"])
check("APP", "Các app cần thiết", all(m["state"] == "installed" for m in mods if m["name"] in ("crm", "sale_management", "contacts", "calendar", "base_automation")),
      ", ".join(f"{m['name']}={m['state']}" for m in mods))

# ---------- A3. Mail servers ----------
out_srv = call("ir.mail_server", "search_read", [], fields=["name", "smtp_host", "smtp_port"])
in_srv = call("fetchmail.server", "search_read", [], fields=["name", "server", "port", "state", "server_type"]) if has_model("fetchmail.server") else []
check("A3-SMTP", "Outgoing Mail Server", len(out_srv) >= 1, f"{[(s['smtp_host'], s['smtp_port']) for s in out_srv]}")
check("A3-IMAP", "Incoming Mail Server (IMAP) đã xác nhận", any(s["state"] == "done" for s in in_srv),
      f"{[(s['server'], s['port'], s['state']) for s in in_srv]}" if in_srv else "Chưa có")
catchall = call("ir.config_parameter", "search_read", [("key", "in", ["mail.catchall.domain", "mail.catchall.alias", "mail.bounce.alias", "web.base.url"])], fields=["key", "value"])
check("A3-ALIAS", "Alias domain đã khai báo", any(c["key"] == "mail.catchall.domain" and c["value"] for c in catchall) or count("mail.alias.domain") > 0,
      f"{[(c['key'], c['value']) for c in catchall]} | alias_domains={count('mail.alias.domain')}")

# ---------- A4 nhanh & A8c ----------
partners = call("res.partner", "search_read", [("active", "=", True), ("email", "!=", False)], fields=["email", "is_company"])
emails = Counter(p["email"].strip().lower() for p in partners)
dups = {e: c for e, c in emails.items() if c > 1}
check("A8c", "0 liên hệ trùng email", not dups, f"trùng={dups}" if dups else "OK")
non_example = [e for e in emails if not e.endswith("example.com") and not e.endswith("gm.uit.edu.vn")]
check("A4a-mail", "Email khách hàng dùng miền *.example.com", not non_example, f"{len(non_example)} email khác miền, vd {non_example[:5]}")
zero_price = count("product.template", [("sale_ok", "=", True), ("list_price", "<=", 0), ("default_code", "like", "SP-")])
total_sku = count("product.template", [("default_code", "like", "SP-")])
check("A4b", "SKU có giá bán > 0", zero_price == 0, f"{total_sku} SKU | giá=0: {zero_price}")

print(f"\n=== KIỂM KÊ A1–A3 trên {DB} ({URL}) ===")
for code, label, ok, detail in report:
    print(f"[{mark(ok)}] {code:9s} {label}\n           {detail}")
print(f"\nTổng: {sum(1 for r in report if r[2])}/{len(report)} PASS")
