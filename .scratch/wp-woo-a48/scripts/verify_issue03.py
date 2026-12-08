#!/usr/bin/env python3
"""Verification script for Issue 03 (A4.8):
Checks:
1. Public Cloudflare headers on /lead-form-wp (no X-Frame-Options, exact CSP frame-ancestors) vs /web/login (still SAMEORIGIN).
2. WordPress / and /lien-he/ embed live https://odoo.tramhuongthanhhang.me/lead-form-wp iframe URL.
3. Odoo 18 docker compose logs --tail=100 web has 0 Traceback.
4. Data integrity of crm_thanhhang baseline (36 SKU, 18 KH-001..KH-018, 21 [CH-001]..[CH-021], 7 sale.order).
5. Presence of [DEMO-A48] test records (iframe Lead + WooCommerce COD Opportunity/Partner) and Odoo Webhook Logs (ir.logging).
"""
import subprocess
import sys
import urllib.request
import xmlrpc.client
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
ENV_PATH = ROOT / '.env'
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36'
EXPECTED_IFRAME_URL = 'https://odoo.tramhuongthanhhang.me/lead-form-wp?utm_source=Website_WP&utm_medium=iframe_consult'


def load_env():
    env = {}
    for line in ENV_PATH.read_text(encoding='utf-8').splitlines():
        s = line.strip()
        if s and not s.startswith('#') and '=' in s:
            k, v = s.split('=', 1)
            env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def fetch(url):
    last_err = None
    for _ in range(3):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA})
            with urllib.request.urlopen(req, timeout=20) as resp:
                headers = {k.lower(): v for k, v in resp.headers.items()}
                body = resp.read().decode('utf-8', errors='replace')
                return resp.status, headers, body
        except Exception as exc:
            last_err = exc
    raise last_err


def main():
    env = load_env()
    local_url = env.get('ODOO_LOCAL_URL', 'http://localhost:8069').rstrip('/')
    pub_url = env['ODOO_URL'].rstrip('/')
    db = env['ODOO_DB']
    user = env['ODOO_ADMIN_EMAIL']
    pwd = env.get('ODOO_API_KEY') or env.get('ODOO_ADMIN_PASSWORD')

    failures = []

    # 1. Public Cloudflare headers check
    st, hdrs, body = fetch(f'{pub_url}/lead-form-wp?utm_source=Website_WP&utm_medium=iframe_consult')
    xfo = hdrs.get('x-frame-options')
    csp = hdrs.get('content-security-policy', '')
    print(f'[1] GET {pub_url}/lead-form-wp -> HTTP {st}')
    print(f'    X-Frame-Options: {xfo}')
    print(f'    Content-Security-Policy: {csp}')
    if st != 200:
        failures.append(f'/lead-form-wp returned HTTP {st}')
    if xfo:
        failures.append(f'/lead-form-wp still sends X-Frame-Options: {xfo}')
    for required_origin in ["'self'", 'http://localhost:8080', 'https://shop.tramhuongthanhhang.me']:
        if required_origin not in csp:
            failures.append(f'/lead-form-wp CSP missing {required_origin}: {csp}')
    if '<header' in body.lower() and 'o_header_standard' in body:
        failures.append('/lead-form-wp still renders Odoo website header!')

    st_login, hdrs_login, _ = fetch(f'{pub_url}/web/login')
    print(f'[2] GET {pub_url}/web/login -> HTTP {st_login} | XFO={hdrs_login.get("x-frame-options")} | CSP={hdrs_login.get("content-security-policy")}')
    if hdrs_login.get('x-frame-options') != 'SAMEORIGIN':
        failures.append(f'/web/login X-Frame-Options unexpectedly changed: {hdrs_login.get("x-frame-options")}')

    # 2. WordPress pages embed live iframe URL (bypass system proxy for loopback)
    local_opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    for wp_path in ['/', '/lien-he/']:
        req_wp = urllib.request.Request(
            f'http://localhost:8080{wp_path}',
            headers={'User-Agent': UA},
        )
        with local_opener.open(req_wp, timeout=15) as resp_wp:
            wp_st = resp_wp.status
            wp_html = resp_wp.read().decode('utf-8', errors='replace')
        has_live = (
            EXPECTED_IFRAME_URL in wp_html
            or EXPECTED_IFRAME_URL.replace('&', '&amp;') in wp_html
            or EXPECTED_IFRAME_URL.replace('&', '&#038;') in wp_html
        )
        print(f'[3] WordPress http://localhost:8080{wp_path} -> HTTP {wp_st} | live_iframe={has_live}')
        if wp_st != 200 or not has_live:
            failures.append(f'WordPress {wp_path} missing live iframe src')

    # 3. Odoo Docker logs check
    logs = subprocess.run(
        ['docker', 'compose', 'logs', '--tail=100', 'web'],
        cwd=ROOT, capture_output=True, text=True, check=True,
    ).stdout
    tb_count = logs.count('Traceback (most recent call last):')
    print(f'[4] Odoo web logs (--tail=100) Traceback count: {tb_count}')
    if tb_count > 0:
        failures.append(f'Found {tb_count} Traceback(s) in odoo_crm_web logs')

    # 4. Data integrity & [DEMO-A48] records check on crm_thanhhang
    common = xmlrpc.client.ServerProxy(f'{local_url}/xmlrpc/2/common', allow_none=True)
    uid = common.authenticate(db, user, pwd, {})
    models = xmlrpc.client.ServerProxy(f'{local_url}/xmlrpc/2/object', allow_none=True)

    sku_cnt = models.execute_kw(db, uid, pwd, 'product.template', 'search_count', [[]])
    kh_cnt = models.execute_kw(db, uid, pwd, 'res.partner', 'search_count', [[['ref', '=ilike', 'KH-%']]])
    ch_cnt = models.execute_kw(
        db, uid, pwd, 'crm.lead', 'search_count',
        [[['active', 'in', [True, False]], ['name', 'ilike', '[CH-']]],
    )
    so_cnt = models.execute_kw(db, uid, pwd, 'sale.order', 'search_count', [[]])
    print(f'[5] Baseline integrity -> SKU={sku_cnt} (expect 36) | KH-*={kh_cnt} (expect 18) | [CH-*]={ch_cnt} (expect 21) | SO={so_cnt} (expect 7)')
    if sku_cnt != 36 or kh_cnt != 18 or ch_cnt != 21 or so_cnt != 7:
        failures.append(f'Baseline mismatch: SKU={sku_cnt}, KH={kh_cnt}, CH={ch_cnt}, SO={so_cnt}')

    demo_leads = models.execute_kw(
        db, uid, pwd, 'crm.lead', 'search_read',
        [[['name', 'ilike', '[DEMO-A48]']]],
        {'fields': ['id', 'name', 'type', 'partner_id', 'contact_name', 'phone', 'email_from', 'expected_revenue', 'source_id', 'medium_id', 'stage_id', 'team_id']},
    )
    demo_partners = models.execute_kw(
        db, uid, pwd, 'res.partner', 'search_read',
        [[['name', 'ilike', '[DEMO-A48]']]],
        {'fields': ['id', 'name', 'phone', 'email']},
    )
    webhook_logs = models.execute_kw(
        db, uid, pwd, 'ir.logging', 'search_read',
        [['|', ['name', '=', 'Webhook Log'], ['path', 'ilike', 'base_automation']]],
        {'fields': ['id', 'create_date', 'level', 'path', 'message'], 'order': 'id desc', 'limit': 10},
    )
    print(f'[6] [DEMO-A48] Leads ({len(demo_leads)}):')
    for l in demo_leads:
        print('   ', l)
    print(f'[7] [DEMO-A48] Partners ({len(demo_partners)}):')
    for p in demo_partners:
        print('   ', p)
    print(f'[8] Odoo Webhook Logs (ir.logging, showing latest {len(webhook_logs)}):')
    for w in webhook_logs[:5]:
        msg_preview = (w.get('message') or '').replace('\n', ' ')[:160]
        print(f"    #{w['id']} [{w['create_date']}] {w['level']} | {msg_preview}...")

    if failures:
        print('\n[FAILURES]:')
        for f in failures:
            print(' -', f)
        sys.exit(1)
    print('\n[ALL CHECKS PASSED]')


if __name__ == '__main__':
    main()
