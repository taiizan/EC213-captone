#!/usr/bin/env python3
"""Targeted cleanup utility for [DEMO-A48] test records ONLY.
Default mode is --dry-run (strictly read-only). Pass --confirm to actually delete [DEMO-A48] records.
Never touches 36 SKU, KH-001..KH-018, [CH-001]..[CH-021], or existing sale.order records.
"""
import argparse
import xmlrpc.client
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
ENV_PATH = ROOT / '.env'


def load_env():
    env = {}
    for line in ENV_PATH.read_text(encoding='utf-8').splitlines():
        s = line.strip()
        if s and not s.startswith('#') and '=' in s:
            k, v = s.split('=', 1)
            env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--confirm', action='store_true', help='Actually unlink [DEMO-A48] leads & partners')
    args = parser.parse_args()

    env = load_env()
    local_url = env.get('ODOO_LOCAL_URL', 'http://localhost:8069').rstrip('/')
    db = env['ODOO_DB']
    user = env['ODOO_ADMIN_EMAIL']
    pwd = env.get('ODOO_API_KEY') or env.get('ODOO_ADMIN_PASSWORD')

    common = xmlrpc.client.ServerProxy(f'{local_url}/xmlrpc/2/common', allow_none=True)
    uid = common.authenticate(db, user, pwd, {})
    models = xmlrpc.client.ServerProxy(f'{local_url}/xmlrpc/2/object', allow_none=True)

    leads = models.execute_kw(
        db, uid, pwd, 'crm.lead', 'search_read',
        [[['active', 'in', [True, False]], ['name', 'ilike', '[DEMO-A48]']]],
        {'fields': ['id', 'name']},
    )
    partners = models.execute_kw(
        db, uid, pwd, 'res.partner', 'search_read',
        [[['name', 'ilike', '[DEMO-A48]'], ['ref', '=', False]]],
        {'fields': ['id', 'name', 'email']},
    )

    print(f'Found {len(leads)} [DEMO-A48] crm.lead record(s): {leads}')
    print(f'Found {len(partners)} [DEMO-A48] res.partner record(s): {partners}')

    if not args.confirm:
        print('[DRY-RUN] No records deleted. Re-run with --confirm to remove [DEMO-A48] records.')
        return

    if leads:
        models.execute_kw(db, uid, pwd, 'crm.lead', 'unlink', [[l['id'] for l in leads]])
        print(f'[OK] Deleted {len(leads)} [DEMO-A48] crm.lead record(s).')
    if partners:
        models.execute_kw(db, uid, pwd, 'res.partner', 'unlink', [[p['id'] for p in partners]])
        print(f'[OK] Deleted {len(partners)} [DEMO-A48] res.partner record(s).')


if __name__ == '__main__':
    main()
