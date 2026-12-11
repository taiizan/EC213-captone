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
    uid = None
    for _ in range(15):
        try:
            uid = common.authenticate(db, user, pwd, {})
            if uid:
                break
        except Exception:
            time.sleep(2)
    assert uid, "Could not authenticate to Odoo after restart"
    models = xmlrpc.client.ServerProxy("http://localhost:8069/xmlrpc/2/object")

    def ex(m, fn, args, kw=None):
        return models.execute_kw(db, uid, pwd, m, fn, args, kw or {})

    # 1. Create or ensure Project 'Helpdesk - Chăm sóc sau bán' with 3 stages including 'Đã giải quyết (Solved)'
    proj_name = "Helpdesk - Chăm sóc sau bán"
    proj_ids = ex("project.project", "search", [[("name", "=", proj_name)]], {"limit": 1})
    if proj_ids:
        proj_id = proj_ids[0]
    else:
        proj_id = ex("project.project", "create", [{"name": proj_name, "privacy_visibility": "employees"}])
    print(f"[Project C6] Ready: id={proj_id} '{proj_name}'")

    stages_spec = [
        ("Mới tiếp nhận", 1, False),
        ("Đang xử lý", 2, False),
        ("Đã giải quyết (Solved)", 3, True),
    ]
    for st_name, seq, fold in stages_spec:
        st_ids = ex("project.task.type", "search", [[("name", "=", st_name)]], {"limit": 1})
        if st_ids:
            ex("project.task.type", "write", [st_ids, {"sequence": seq, "fold": fold, "project_ids": [(4, proj_id)]}])
        else:
            ex("project.task.type", "create", [{"name": st_name, "sequence": seq, "fold": fold, "project_ids": [(4, proj_id)]}])
    print("[Project C6] Stages ready: Mới tiếp nhận -> Đang xử lý -> Đã giải quyết (Solved)")

    # 2. Grant C3 (Invoicing), C6 (Project), C7 (Automation Rules) permissions to all 4 UIT users
    #    while preserving A1d Sales split (AllDocs vs OwnDocs)!
    def get_gid(mod, xml_name):
        res = ex("ir.model.data", "search_read", [[("module", "=", mod), ("name", "=", xml_name)]], {"fields": ["res_id"]})
        return res[0]["res_id"]

    add_gids = [
        get_gid("account", "group_account_invoice"),
        get_gid("account", "group_account_manager"),
        get_gid("project", "group_project_user"),
        get_gid("project", "group_project_manager"),
        get_gid("base", "group_system"),
    ]
    all_docs_gid = get_gid("sales_team", "group_sale_salesman_all_leads")
    own_docs_gid = get_gid("sales_team", "group_sale_salesman")

    uit_users = ex("res.users", "search_read", [[("login", "like", "@gm.uit.edu.vn")]], {"fields": ["id", "name", "login", "groups_id"]})
    for u in uit_users:
        ex("res.users", "write", [[u["id"]], {"groups_id": [(4, g) for g in add_gids]}])

    # Re-verify A1d Sales split & print Sales Team membership
    uit_after = ex("res.users", "search_read", [[("login", "like", "@gm.uit.edu.vn")]], {"fields": ["id", "name", "login", "groups_id"]})
    teams = ex("crm.team", "search_read", [[]], {"fields": ["id", "name", "alias_name", "alias_domain", "member_ids", "user_id"]})
    print("\n[User Permissions & Team Mapping]")
    for u in uit_after:
        sales_lvl = "AllDocs" if all_docs_gid in u["groups_id"] else ("OwnDocs" if own_docs_gid in u["groups_id"] else "None")
        u_teams = [
            f"{t['name']} ({t['alias_name']}@{t['alias_domain']})"
            for t in teams
            if u["id"] in (t.get("member_ids") or []) or (t.get("user_id") and t["user_id"][0] == u["id"])
        ]
        print(f"  - {u['login']} ({u['name']}): Sales={sales_lvl} | Teams={u_teams}")

    # 3. Spread Expected Closing (date_deadline) on open opps across >= 3 future months (2026-12, 2027-01, 2027-02)
    open_opps = ex(
        "crm.lead",
        "search_read",
        [[("active", "=", True), ("type", "=", "opportunity"), ("probability", "<", 100)]],
        {"fields": ["id", "date_deadline"], "order": "id asc"},
    )
    dl_months = set((o["date_deadline"] or "")[:7] for o in open_opps if o.get("date_deadline"))
    print(f"\n[A4c Expected Closing] Before spread: {sorted(dl_months)}")
    if len(dl_months) < 3 and len(open_opps) >= 9:
        future_dates = [
            "2026-12-18", "2026-12-22", "2026-12-28",
            "2027-01-08", "2027-01-15", "2027-01-24",
            "2027-02-06", "2027-02-14", "2027-02-22",
        ]
        for idx, opp in enumerate(open_opps):
            target = future_dates[idx % len(future_dates)]
            ex("crm.lead", "write", [[opp["id"]], {"date_deadline": target}])
        open_after = ex(
            "crm.lead",
            "search_read",
            [[("active", "=", True), ("type", "=", "opportunity"), ("probability", "<", 100)]],
            {"fields": ["date_deadline"]},
        )
        dl_after = sorted(set((o["date_deadline"] or "")[:7] for o in open_after if o.get("date_deadline")))
        print(f"[A4c Expected Closing] After spread: {dl_after} (all >= 2026-12-18)")
    print("\nPREPARE SHARED C1-C8 ON crm_thanhhang: ALL DONE!")


if __name__ == "__main__":
    main()
