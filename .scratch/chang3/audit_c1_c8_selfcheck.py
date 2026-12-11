"""
Công cụ tự kiểm tra (CHỈ ĐỌC) tiến độ phần cá nhân C1-C8 cho 4 thành viên trên crm_thanhhang.
Chạy lệnh: py -3 .scratch/chang3/audit_c1_c8_selfcheck.py
"""

import os
import xmlrpc.client

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ENV_PATH = os.path.join(ROOT, ".env")

MSSVS = [
    ("24521546", "La Vi Nhân Tài"),
    ("24520499", "Nguyễn Chí Hiếu"),
    ("24520038", "Chu Huỳnh Khánh An"),
    ("24521383", "Ngụy Trọng Phúc"),
]


def load_env(path):
    d = {}
    for l in open(path, encoding="utf-8"):
        s = l.strip()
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

    for mssv, full_name in MSSVS:
        login = f"{mssv}@gm.uit.edu.vn"
        u_rec = ex("res.users", "search_read", [[("login", "=", login)]], {"fields": ["id", "tz", "signature", "image_128"]})
        if not u_rec:
            continue
        u = u_rec[0]
        uid_m = u["id"]
        suffix = f" - {mssv}"

        comps = ex("res.partner", "search_count", [[("is_company", "=", True), ("name", "ilike", suffix), ("create_uid", "=", uid_m)]])
        indivs = ex("res.partner", "search_count", [[("is_company", "=", False), ("parent_id", "!=", False), ("name", "ilike", suffix), ("create_uid", "=", uid_m)]])
        leads_all = ex("crm.lead", "search_count", [["|", ("active", "=", True), ("active", "=", False), ("name", "ilike", suffix), ("create_uid", "=", uid_m)]])
        won_c3 = ex("crm.lead", "search_count", [[("probability", "=", 100), ("name", "ilike", suffix), ("user_id", "=", uid_m)]])
        tasks = ex("project.task", "search_count", [[("name", "ilike", suffix), ("create_uid", "=", uid_m)]])
        rules = ex("base.automation", "search_count", [[("name", "ilike", suffix), ("create_uid", "=", uid_m), ("active", "=", True)]])
        favs = ex("ir.filters", "search_count", [[("user_id", "=", uid_m), ("name", "ilike", suffix)]])

        print(f"=== {full_name} ({mssv}) ===")
        print(f"  [C1] Profile(avatar={bool(u['image_128'])}, tz={u['tz']}, sig={bool(u['signature'])}) | Companies={comps}/3 | Contacts={indivs}/6")
        print(f"  [C2-C5] Leads/Opps created={leads_all} | Won opps={won_c3}/3 (2 C3 + 1 C5)")
        print(f"  [C6] Project Tasks={tasks}/1 | [C7] Automation Rules={rules}/1 | [C8] Private Favorites={favs}/2")


if __name__ == "__main__":
    main()
