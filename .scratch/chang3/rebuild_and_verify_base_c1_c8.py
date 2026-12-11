import json
import os
import re
import subprocess
import sys
import xmlrpc.client
import zipfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
BASE_ZIP = os.path.join(ROOT, "backups", "crm_thanhhang_base_C1_C8.zip")
ENV_PATH = os.path.join(ROOT, ".env")

UIT_LOGINS = [
    "24521546@gm.uit.edu.vn",
    "24520499@gm.uit.edu.vn",
    "24520038@gm.uit.edu.vn",
    "24521383@gm.uit.edu.vn",
]
LOCAL_DEFAULT_PASS = "ThanhHang@2026"
CONTAINER = "odoo_crm_web"


def load_env(path):
    env = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            s = line.strip()
            if not s or s.startswith("#") or "=" not in s:
                continue
            k, v = s.split("=", 1)
            env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def run_in_container(py_code):
    res = subprocess.run(
        ["docker", "exec", "-i", CONTAINER, "python3", "-"],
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
        raise RuntimeError(f"Container python exited with code {res.returncode}")
    return res.stdout


CONTAINER_PATCH_SCRIPT = f"""
import os
import odoo
from odoo import SUPERUSER_ID
from odoo.service import db as db_service
from odoo.modules.registry import Registry

odoo.tools.config.parse_config([
    '-c', '/etc/odoo/odoo.conf',
    '--db_host', os.environ.get('HOST', 'db'),
    '--db_port', os.environ.get('PORT', '5432'),
    '--db_user', os.environ.get('USER', 'odoo'),
    '--db_password', os.environ.get('PASSWORD', 'odoo'),
])

def safe_drop(db_name):
    if db_service.exp_db_exist(db_name):
        db_service.exp_drop(db_name)
        print('Dropped existing temp DB:', db_name)

safe_drop('crm_base_build_tmp')
safe_drop('crm_verify_restore_tmp')

db_service.restore_db('crm_base_build_tmp', '/tmp/base_in.zip', copy=True)
print('Restored /tmp/base_in.zip -> crm_base_build_tmp')

registry = Registry.new('crm_base_build_tmp')
try:
    with registry.cursor() as cr:
        env = odoo.api.Environment(cr, SUPERUSER_ID, {{}})

        # 1. Phan quyen du & dat mat khau thong nhat cho 4 user UIT
        req_xmlids = [
            'base.group_system',
            'sales_team.group_sale_manager',
            'account.group_account_invoice',
            'account.group_account_manager',
            'project.group_project_manager',
        ]
        group_ids = [env.ref(xid).id for xid in req_xmlids]
        users = env['res.users'].search([('login', 'in', {UIT_LOGINS!r})])
        assert len(users) == 4, f'Expected 4 UIT users, got {{len(users)}}'
        for u in users:
            u.write({{
                'groups_id': [(4, gid) for gid in group_ids],
                'tz': 'Asia/Ho_Chi_Minh',
                'password': {LOCAL_DEFAULT_PASS!r},
            }})
        print('Patched groups, tz, and password for 4 UIT users')

        # 2. Xoa secret & mo khoa web.base.url cho localhost
        icp = env['ir.config_parameter'].sudo()
        th_keys = icp.search([('key', 'like', 'th_crm.%')])
        if th_keys:
            print('Removing ir.config_parameter keys:', th_keys.mapped('key'))
            th_keys.unlink()
        icp.set_param('web.base.url', 'http://localhost:8069')
        icp.set_param('web.base.url.freeze', 'False')

        # 3. Xoa Gmail App Password khoi SMTP va IMAP
        smtp_servers = env['ir.mail_server'].sudo().search([('active', 'in', [True, False])])
        smtp_servers.write({{'smtp_pass': False}})
        imap_servers = env['fetchmail.server'].sudo().search([('active', 'in', [True, False])])
        imap_servers.write({{'password': False, 'active': False, 'state': 'draft'}})
        print(f'Cleared secrets on {{len(smtp_servers)}} SMTP and {{len(imap_servers)}} IMAP servers')

        # 4. Kiem tra du lieu C1-C8
        sp_prods = env['product.template'].sudo().search([('default_code', 'like', 'SP-')])
        zero_prods = sp_prods.filtered(lambda p: (p.list_price or 0.0) <= 0.0)
        assert len(sp_prods) == 36, f'Expected 36 SP- products, got {{len(sp_prods)}}'
        assert len(zero_prods) == 0, f'Found zero price products: {{zero_prods.mapped("default_code")}}'

        cskh_proj = env['project.project'].sudo().search([('name', 'ilike', 'Chăm sóc sau bán')], limit=1)
        assert cskh_proj, 'Missing Chăm sóc sau bán project'
        solved_stage = env['project.task.type'].sudo().search([('name', 'ilike', 'Đã giải quyết')], limit=1)
        assert solved_stage, 'Missing Đã giải quyết task stage'

        th_mods = env['ir.module.module'].sudo().search([('state', '=', 'installed')]).filtered(lambda m: m.name.startswith('th_'))
        assert len(th_mods) == 0, f'Unexpected custom modules installed: {{th_mods.mapped("name")}}'

        for req_mod in ['crm', 'sale_management', 'account', 'calendar', 'project', 'base_automation']:
            m = env['ir.module.module'].sudo().search([('name', '=', req_mod)], limit=1)
            assert m and m.state == 'installed', f'Required module {{req_mod}} not installed'

        cr.commit()
        print('Verified C1-C8 prerequisites inside crm_base_build_tmp')
finally:
    Registry.delete('crm_base_build_tmp')

with open('/tmp/base_out.zip', 'wb') as out_f:
    db_service.dump_db('crm_base_build_tmp', out_f, backup_format='zip')
print('Dumped clean crm_base_build_tmp -> /tmp/base_out.zip')

safe_drop('crm_base_build_tmp')
db_service.restore_db('crm_verify_restore_tmp', '/tmp/base_out.zip', copy=True)
print('Restored /tmp/base_out.zip -> crm_verify_restore_tmp for E2E XML-RPC verification')
"""


CONTAINER_CLEANUP_SCRIPT = """
import os
import odoo
from odoo.service import db as db_service

odoo.tools.config.parse_config([
    '-c', '/etc/odoo/odoo.conf',
    '--db_host', os.environ.get('HOST', 'db'),
    '--db_port', os.environ.get('PORT', '5432'),
    '--db_user', os.environ.get('USER', 'odoo'),
    '--db_password', os.environ.get('PASSWORD', 'odoo'),
])
for name in ['crm_base_build_tmp', 'crm_verify_restore_tmp']:
    if db_service.exp_db_exist(name):
        db_service.exp_drop(name)
        print('Dropped temp DB:', name)
for p in ['/tmp/base_in.zip', '/tmp/base_out.zip']:
    if os.path.exists(p):
        try:
            os.remove(p)
        except OSError:
            pass
dbs = db_service.exp_list()
print('Remaining Odoo DBs:', dbs)
assert dbs == ['crm_thanhhang'], f'Unexpected DB list: {dbs}'
"""


def verify_xmlrpc_on_restored_db():
    url = "http://localhost:8069"
    db = "crm_verify_restore_tmp"
    common = xmlrpc.client.ServerProxy(f"{url}/xmlrpc/2/common")
    models = xmlrpc.client.ServerProxy(f"{url}/xmlrpc/2/object")

    req_models = [
        "res.partner",
        "crm.lead",
        "sale.order",
        "account.move",
        "project.task",
        "base.automation",
    ]
    for login in UIT_LOGINS:
        uid = common.authenticate(db, login, LOCAL_DEFAULT_PASS, {})
        assert uid, f"XML-RPC login failed for {login} on {db}"
        for mdl in req_models:
            ok = models.execute_kw(
                db, uid, LOCAL_DEFAULT_PASS, mdl, "check_access_rights", ["create"], {"raise_exception": False}
            )
            assert ok, f"User {login} lacks create permission on {mdl}"
        print(f"XML-RPC auth & C1-C8 create permissions OK: {login} (uid={uid})")

    # Check data via admin uid (24521546)
    uid0 = common.authenticate(db, UIT_LOGINS[0], LOCAL_DEFAULT_PASS, {})
    installed_mods = models.execute_kw(
        db, uid0, LOCAL_DEFAULT_PASS, "ir.module.module", "search_read", [[("state", "=", "installed")]], {"fields": ["name"]}
    )
    th_cnt = sum(1 for m in installed_mods if m["name"].startswith("th_"))
    assert th_cnt == 0, f"Expected 0 th_* installed, got {th_cnt}"
    sp_prods = models.execute_kw(
        db, uid0, LOCAL_DEFAULT_PASS, "product.template", "search_read", [[("default_code", "like", "SP-")]], {"fields": ["default_code", "list_price"]}
    )
    assert len(sp_prods) == 36
    assert all((p["list_price"] or 0) > 0 for p in sp_prods)
    print(f"XML-RPC data check OK: 0 custom th_* modules, {len(sp_prods)} SP- products with list_price > 0")


def audit_zip_zero_leak(zip_path, env):
    with zipfile.ZipFile(zip_path) as z:
        names = z.namelist()
        assert "dump.sql" in names and "manifest.json" in names
        man = json.loads(z.read("manifest.json"))
        print("Backup manifest:", man)
        sql = z.read("dump.sql").decode("utf-8", errors="ignore")
        for k, val in env.items():
            if any(s in k.upper() for s in ["PASS", "SECRET", "KEY", "TOKEN"]) and val and len(val) >= 6:
                assert val not in sql, f"LEAK FOUND: .env {k} appears in dump.sql!"
        assert "th_crm.woo_webhook_secret" not in sql, "LEAK FOUND: th_crm.woo_webhook_secret still in dump.sql!"
        m_cp = re.search(r"COPY public\.ir_config_parameter \((.*?)\) FROM stdin;\n(.*?)\n\\\.", sql, re.S)
        cols = m_cp.group(1).split(", ")
        ki, vi = cols.index("key"), cols.index("value")
        icp_map = {r.split("\t")[ki]: r.split("\t")[vi] for r in m_cp.group(2).splitlines()}
        assert icp_map.get("web.base.url") == "http://localhost:8069", f"Unexpected web.base.url: {icp_map.get('web.base.url')}"
        assert icp_map.get("web.base.url.freeze") == "False", f"Unexpected freeze: {icp_map.get('web.base.url.freeze')}"
        print("Zero-Leak & localhost config audit on dump.sql: ALL PASSED!")


def main():
    env = load_env(ENV_PATH)
    assert os.path.exists(BASE_ZIP), f"Missing {BASE_ZIP}"
    print("[1/4] Copying existing base zip into container...")
    subprocess.run(["docker", "cp", BASE_ZIP, f"{CONTAINER}:/tmp/base_in.zip"], check=True)

    print("[2/4] Patching & re-exporting clean DB inside container...")
    try:
        run_in_container(CONTAINER_PATCH_SCRIPT)

        print("[3/4] Running live XML-RPC verification on crm_verify_restore_tmp...")
        verify_xmlrpc_on_restored_db()

        print("[4/4] Extracting verified base zip to host & running Zero-Leak audit...")
        subprocess.run(["docker", "cp", f"{CONTAINER}:/tmp/base_out.zip", BASE_ZIP], check=True)
        audit_zip_zero_leak(BASE_ZIP, env)
    finally:
        print("[Cleanup] Dropping temp DBs & temp files inside container...")
        run_in_container(CONTAINER_CLEANUP_SCRIPT)

    size_mb = os.path.getsize(BASE_ZIP) / (1024 * 1024)
    print(f"SUCCESS! Rebuilt & verified {BASE_ZIP} ({size_mb:.2f} MB)")


if __name__ == "__main__":
    main()
