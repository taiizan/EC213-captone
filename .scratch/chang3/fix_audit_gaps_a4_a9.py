import os
import subprocess
import sys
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


def run_psql(db_name, sql):
    res = subprocess.run(
        ["docker", "exec", "-i", "odoo_crm_db", "psql", "-U", "odoo", "-d", db_name, "-v", "ON_ERROR_STOP=1", "-c", sql],
        text=True,
        capture_output=True,
        encoding="utf-8",
    )
    if res.returncode != 0:
        raise RuntimeError(f"psql failed: {res.stderr}")
    return res.stdout.strip()


def run_odoo_py(py_code):
    res = subprocess.run(
        ["docker", "exec", "-i", "odoo_crm_web", "python3", "-"],
        input=py_code,
        text=True,
        capture_output=True,
        encoding="utf-8",
    )
    if res.stdout:
        print(res.stdout.rstrip())
    if res.returncode != 0:
        if res.stderr:
            print(res.stderr.rstrip(), file=sys.stderr)
        raise RuntimeError(f"odoo python failed ({res.returncode})")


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

    # 1. Fix overdue activity id=23
    act23 = ex("mail.activity", "search_read", [[("id", "=", 23)]], {"fields": ["summary", "date_deadline"]})
    if act23:
        ex("mail.activity", "write", [[23], {"date_deadline": "2026-12-18"}])
        print("[Fix 1a] Updated activity id=23 deadline -> 2026-12-18")

    # 2. Rename '[DEMO-A48] Nguyễn Văn Test...' -> 'Nguyễn Văn Hùng'
    lead26 = ex("crm.lead", "search_read", [[("id", "=", 26)]], {"fields": ["name"]})
    if lead26 and "Test" in lead26[0]["name"]:
        new_name = lead26[0]["name"].replace("Nguyễn Văn Test", "Nguyễn Văn Hùng")
        ex("crm.lead", "write", [[26], {"name": new_name}])
        print(f"[Fix 1b] Renamed lead id=26 -> {new_name}")

    # 3. Fill empty customer emails with unique @thanhhang.example.com
    uit_pids = [u["partner_id"][0] for u in ex("res.users", "search_read", [[("login", "like", "@gm.uit.edu.vn")]], {"fields": ["partner_id"]})]
    comp_pids = [c["partner_id"][0] for c in ex("res.company", "search_read", [[]], {"fields": ["partner_id"]})]
    empty_partners = ex(
        "res.partner",
        "search_read",
        [[("id", "not in", uit_pids + comp_pids), ("active", "=", True), ("email", "=", False)]],
        {"fields": ["id", "name"]},
    )
    for p in empty_partners:
        email = f"khach.p{p['id']}@thanhhang.example.com"
        ex("res.partner", "write", [[p["id"]], {"email": email}])
        print(f"[Fix 1c] Set unique email for partner id={p['id']} ({p['name']}) -> {email}")

    # 4. Spread crm_lead create_date & sale_order date_order across 4 months (2026-09 .. 2026-12)
    sql_spread = """
    WITH ranked_leads AS (
        SELECT id,
               ROW_NUMBER() OVER (ORDER BY id) AS rn,
               COUNT(*) OVER () AS total_cnt
        FROM crm_lead
        WHERE name NOT ILIKE '%[WP-Form]%'
          AND id < 95
    )
    UPDATE crm_lead l
    SET create_date = CASE
            WHEN r.rn <= 12 THEN ('2026-09-' || LPAD(((r.rn % 25) + 2)::text, 2, '0') || ' 09:30:00')::timestamp
            WHEN r.rn <= 27 THEN ('2026-10-' || LPAD(((r.rn % 26) + 2)::text, 2, '0') || ' 10:15:00')::timestamp
            WHEN r.rn <= 42 THEN ('2026-11-' || LPAD(((r.rn % 25) + 2)::text, 2, '0') || ' 14:20:00')::timestamp
            ELSE ('2026-12-' || LPAD(((r.rn % 7) + 1)::text, 2, '0') || ' 11:00:00')::timestamp
        END
    FROM ranked_leads r
    WHERE l.id = r.id;

    UPDATE crm_lead
    SET date_closed = create_date + interval '5 days'
    WHERE probability = 100
      AND (date_closed IS NULL OR date_closed < create_date);

    WITH ranked_orders AS (
        SELECT id,
               ROW_NUMBER() OVER (ORDER BY id) AS rn
        FROM sale_order
        WHERE (client_order_ref IS NULL OR client_order_ref NOT LIKE 'WC-%')
          AND id < 24
    )
    UPDATE sale_order o
    SET date_order = CASE
            WHEN r.rn <= 4 THEN ('2026-09-' || LPAD((r.rn * 4 + 3)::text, 2, '0') || ' 10:00:00')::timestamp
            WHEN r.rn <= 9 THEN ('2026-10-' || LPAD(((r.rn - 4) * 4 + 2)::text, 2, '0') || ' 15:00:00')::timestamp
            WHEN r.rn <= 15 THEN ('2026-11-' || LPAD(((r.rn - 9) * 3 + 4)::text, 2, '0') || ' 11:30:00')::timestamp
            ELSE ('2026-12-0' || ((r.rn % 7) + 1)::text || ' 09:45:00')::timestamp
        END
    FROM ranked_orders r
    WHERE o.id = r.id;
    """
    run_psql(db, sql_spread)
    print("[Fix 2] Spread crm_lead create_date and sale_order date_order across 2026-09..2026-12")

    # 5. Create & pay 5 customer invoices on confirmed sale orders (excluding WC-*)
    inv_script = f"""
import os, odoo
from odoo import SUPERUSER_ID
from odoo.modules.registry import Registry

odoo.tools.config.parse_config([
    '-c', '/etc/odoo/odoo.conf',
    '--db_host', os.environ.get('HOST', 'db'),
    '--db_port', os.environ.get('PORT', '5432'),
    '--db_user', os.environ.get('USER', 'odoo'),
    '--db_password', os.environ.get('PASSWORD', 'odoo'),
])

registry = Registry.new({db!r})
with registry.cursor() as cr:
    env = odoo.api.Environment(cr, SUPERUSER_ID, {{}})
    orders = env['sale.order'].search([
        ('state', 'in', ['sale', 'done']),
        ('invoice_status', '=', 'to invoice'),
        '|', ('client_order_ref', '=', False), ('client_order_ref', 'not like', 'WC-%'),
    ], order='id asc', limit=5)
    print('Candidate orders to invoice:', [(o.id, o.name, o.amount_total) for o in orders])
    created = []
    for order in orders:
        invs = order._create_invoices()
        invs.action_post()
        for inv in invs:
            reg = env['account.payment.register'].with_context(
                active_model='account.move', active_ids=inv.ids
            ).create({{}})
            reg.action_create_payments()
            created.append((inv.name, inv.state, inv.payment_state, inv.amount_total))
    cr.commit()
    print('Created & paid invoices:', created)
"""
    run_odoo_py(inv_script)

    # 6. Final Re-Audit Assertions
    print("\n=== FINAL VERIFICATION ASSERTIONS ===")
    all_partners = ex("res.partner", "search_read", [[("id", "not in", uit_pids + comp_pids), ("active", "=", True)]], {"fields": ["name", "email"]})
    empty_emails = [p for p in all_partners if not p.get("email")]
    all_active_p = ex("res.partner", "search_read", [[("active", "=", True)]], {"fields": ["email"]})
    email_list = [p["email"].strip().lower() for p in all_active_p if p.get("email")]
    dup_emails = {e: email_list.count(e) for e in set(email_list) if email_list.count(e) > 1}
    assert len(empty_emails) == 0, f"Empty emails remain: {empty_emails}"
    assert len(dup_emails) == 0, f"Duplicate emails: {dup_emails}"

    overdue_acts = ex("mail.activity", "search_read", [[("res_model", "=", "crm.lead"), ("date_deadline", "<", "2026-12-09")]], {"fields": ["id", "summary", "date_deadline"]})
    assert len(overdue_acts) == 0, f"Overdue activities remain: {overdue_acts}"

    test_leads = ex("crm.lead", "search_read", [["|", ("active", "=", True), ("active", "=", False), "|", ("name", "ilike", "TEST"), ("name", "ilike", "Postman")]], {"fields": ["id", "name"]})
    assert len(test_leads) == 0, f"Test leads remain: {test_leads}"

    leads = ex("crm.lead", "search_read", [["|", ("active", "=", True), ("active", "=", False)]], {"fields": ["create_date"]})
    months = sorted(set((l["create_date"] or "")[:7] for l in leads))
    assert len(months) >= 4, f"Expected >= 4 months, got {months}"

    open_opps = ex("crm.lead", "search_read", [[("active", "=", True), ("type", "=", "opportunity"), ("probability", "<", 100)]], {"fields": ["date_deadline", "expected_revenue", "activity_ids"]})
    assert all(o["date_deadline"] and o["date_deadline"] >= "2026-12-15" for o in open_opps)
    assert all((o["expected_revenue"] or 0) > 0 for o in open_opps)
    assert all(o["activity_ids"] for o in open_opps)

    invs = ex("account.move", "search_read", [[("move_type", "=", "out_invoice"), ("state", "=", "posted")]], {"fields": ["name", "payment_state", "amount_total"]})
    paid_invs = [i for i in invs if i["payment_state"] in ("paid", "in_payment")]
    assert len(paid_invs) >= 5, f"Expected >= 5 paid/in_payment invoices, got {paid_invs}"

    print(f"empty_customer_emails={len(empty_emails)}, dup_emails={len(dup_emails)}, overdue_acts={len(overdue_acts)}, test_leads={len(test_leads)}")
    print(f"lead_months={months}, open_opps_clean={len(open_opps)}/{len(open_opps)} (100%), posted_paid_invoices={len(paid_invs)}")
    print("STEP 1 AUDIT & FIXES: ALL PASSED 100%!")


if __name__ == "__main__":
    main()
