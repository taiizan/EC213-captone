#!/usr/bin/env python3
"""
Áp dụng hoàn thiện cấu hình A1, A2 và thiết lập Incoming Mail Server (IMAP Gmail) cho A3 trên `crm_thanhhang`.
- KHÔNG in mật khẩu hay App Password ra màn hình.
- Đọc thông tin kết nối từ .env.
"""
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


env = load_env(os.path.join(ROOT, ".env"))
URL = env.get("ODOO_LOCAL_URL") or "http://localhost:8069"
DB = env["ODOO_DB"]
USER = env["ODOO_ADMIN_EMAIL"]
KEY = env.get("ODOO_API_KEY") or env["ODOO_ADMIN_PASSWORD"]

common = xmlrpc.client.ServerProxy(f"{URL}/xmlrpc/2/common")
uid = common.authenticate(DB, USER, KEY, {})
assert uid, "Đăng nhập Odoo thất bại"
obj = xmlrpc.client.ServerProxy(f"{URL}/xmlrpc/2/object", allow_none=True)


def call(model, method, *args, **kw):
    return obj.execute_kw(DB, uid, KEY, model, method, list(args), kw)


# 1. A1b: Bật ngôn ngữ vi_VN (nếu chưa active) & đặt vi_VN cho 24520038 và 24520499
vi_langs = call("res.lang", "with_context", {"active_test": False}) if False else call("res.lang", "search_read", [("code", "=", "vi_VN")], fields=["id", "active"], context={"active_test": False})
if vi_langs and not vi_langs[0]["active"]:
    call("base.language.install", "create", {"lang_ids": [(6, 0, [vi_langs[0]["id"]])]})
    # Kích hoạt trực tiếp lang
    call("res.lang", "write", [vi_langs[0]["id"]], {"active": True})
    print("Activated vi_VN language")

vi_users = call("res.users", "search", [("login", "in", ["24520038@gm.uit.edu.vn", "24520499@gm.uit.edu.vn"])])
if vi_users:
    call("res.users", "write", vi_users, {"lang": "vi_VN"})
    print(f"A1b: Set vi_VN for {len(vi_users)} users")

# 2. A1d: Phân quyền Sales — Tài & Phúc (All Documents), Hiếu & Khánh An (Own Documents Only)
g_data = call("ir.model.data", "search_read",
              [("module", "=", "sales_team"), ("name", "in", ["group_sale_salesman_all_leads", "group_sale_salesman", "group_sale_manager"])],
              fields=["name", "res_id"])
gid = {g["name"]: g["res_id"] for g in g_data}
own_users = call("res.users", "search", [("login", "in", ["24520038@gm.uit.edu.vn", "24520499@gm.uit.edu.vn"])])
if own_users:
    cmds = [(3, gid["group_sale_manager"]), (3, gid["group_sale_salesman_all_leads"]), (4, gid["group_sale_salesman"])]
    call("res.users", "write", own_users, {"groups_id": cmds})
    print(f"A1d: Set Own Documents Only for {len(own_users)} users")

# 3. A1e: Cập nhật màu nhận diện Document Layout sang #8F1D18 (đỏ son Trầm Hương Thanh Hằng)
comp_ids = call("res.company", "search", [], limit=1)
if comp_ids:
    call("res.company", "write", comp_ids, {"primary_color": "#8F1D18", "secondary_color": "#235789"})
    print("A1e: Updated company Document Layout colors (#8F1D18 / #235789)")

# 4. A2e: Bật Discounts (Sales Settings: group_discount_per_so_line) trên res.config.settings
cfg_id = call("res.config.settings", "create", {"group_discount_per_so_line": True, "group_use_lead": True})
call("res.config.settings", "execute", [cfg_id])
print("A2e: Enabled Leads & Discounts")

# 5. A3-ALIAS & A2a: Lấy Gmail từ ir.mail_server hiện có để thiết lập Alias Domain + Sales Team Targets/Aliases
out_srvs = call("ir.mail_server", "search_read", [], fields=["id", "name", "smtp_user", "smtp_pass", "smtp_host"], limit=1)
gmail_user = out_srvs[0]["smtp_user"] if out_srvs else ""
gmail_pass = out_srvs[0]["smtp_pass"] if out_srvs else ""
gmail_domain = gmail_user.split("@")[1] if "@" in gmail_user else "tramhuongthanhhang.me"
gmail_local = gmail_user.split("@")[0] if "@" in gmail_user else "info"

# Tạo mail.alias.domain (Odoo 18 dùng model mail.alias.domain)
alias_domains = call("mail.alias.domain", "search_read", [("name", "=", gmail_domain)], fields=["id", "name"])
if alias_domains:
    ad_id = alias_domains[0]["id"]
    call("mail.alias.domain", "write", [ad_id], {
        "catchall_alias": gmail_local,
        "bounce_alias": gmail_local,
    })
else:
    ad_id = call("mail.alias.domain", "create", {
        "name": gmail_domain,
        "catchall_alias": gmail_local,
        "bounce_alias": gmail_local,
    })
if comp_ids:
    call("res.company", "write", comp_ids, {"alias_domain_id": ad_id})
print(f"A3-ALIAS: Configured mail.alias.domain = {gmail_domain} (catchall={gmail_local})")

# Cập nhật 2 Sales Teams: Invoicing Target > 0 & Email Alias (+si / +le cho Gmail routing chuẩn)
teams = call("crm.team", "search_read", [], fields=["id", "name"])
for t in teams:
    if "Sỉ" in t["name"] or "B2B" in t["name"]:
        call("crm.team", "write", [t["id"]], {
            "invoiced_target": 120000000,
            "alias_name": f"{gmail_local}+si",
            "alias_domain_id": ad_id,
        })
        print(f"A2a: Updated '{t['name']}' target=120M, alias={gmail_local}+si@{gmail_domain}")
    elif "Lẻ" in t["name"] or "VIP" in t["name"]:
        call("crm.team", "write", [t["id"]], {
            "invoiced_target": 80000000,
            "alias_name": f"{gmail_local}+le",
            "alias_domain_id": ad_id,
        })
        print(f"A2a: Updated '{t['name']}' target=80M, alias={gmail_local}+le@{gmail_domain}")

# 6. A3-IMAP: Tạo/cập nhật Incoming Mail Server (imap.gmail.com:993, SSL/TLS)
# Quan trọng cho A3b: Đặt object_id = crm.lead -> Odoo ưu tiên kiểm tra In-Reply-To/References trước
# (nếu là Reply từ khách -> nhảy thẳng vào Chatter cơ hội gốc; nếu là email mới -> tạo Lead mới!).
if gmail_user and gmail_pass:
    crm_lead_model = call("ir.model", "search", [("model", "=", "crm.lead")], limit=1)
    existing_in = call("fetchmail.server", "search", [("server", "=", "imap.gmail.com")], limit=1)
    vals = {
        "name": "Gmail Incoming (Trầm Hương Thanh Hằng)",
        "server_type": "imap",
        "server": "imap.gmail.com",
        "port": 993,
        "is_ssl": True,
        "user": gmail_user,
        "password": gmail_pass,
        "object_id": crm_lead_model[0] if crm_lead_model else False,
        "active": True,
    }
    if existing_in:
        in_id = existing_in[0]
        call("fetchmail.server", "write", [in_id], vals)
    else:
        in_id = call("fetchmail.server", "create", vals)
    try:
        call("fetchmail.server", "button_confirm_login", [in_id])
        st = call("fetchmail.server", "read", [in_id], fields=["state"])[0]["state"]
        print(f"A3-IMAP: button_confirm_login OK -> state={st}")
    except Exception as e:
        print(f"A3-IMAP: confirm_login error: {e}")
else:
    print("A3-IMAP: SKIPPED (no gmail_user/pass in ir.mail_server)")

# 7. Kiểm tra nguyên nhân trùng email 24521546@gm.uit.edu.vn (A8c)
dup_p = call("res.partner", "search_read", [("email", "ilike", "24521546@gm.uit.edu.vn")], fields=["id", "name", "email", "is_company", "user_ids"])
print("A8c duplicate inspect:", dup_p)
