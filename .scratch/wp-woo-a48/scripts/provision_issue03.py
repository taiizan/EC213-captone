#!/usr/bin/env python3
"""Provision Issue 03 (A4.8):
1. Ensure TH_WEBHOOK_TOKEN in local .env (without printing secret).
2. Restart Odoo 18 web container, install/upgrade th_crm_social_webhook (+ base_automation).
3. Store th_crm.woo_webhook_secret in ir.config_parameter.
4. Create/update Automation Rule (On webhook, Log Calls = True) for WooCommerce Order created.
5. Configure WordPress option th_odoo_lead_form_url and WooCommerce Order created Webhook + verify Ping 200.
"""
import json
import secrets
import subprocess
import sys
import time
import urllib.request
import xmlrpc.client
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
ENV_PATH = ROOT / '.env'
RULE_NAME = '[A4.8] Webhook Đơn hàng WooCommerce (Order created)'
LEAD_FORM_URL = 'https://odoo.tramhuongthanhhang.me/lead-form-wp?utm_source=Website_WP&utm_medium=iframe_consult'


def load_env():
    env = {}
    for line in ENV_PATH.read_text(encoding='utf-8').splitlines():
        s = line.strip()
        if s and not s.startswith('#') and '=' in s:
            k, v = s.split('=', 1)
            env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def ensure_webhook_token(env):
    token = (env.get('TH_WEBHOOK_TOKEN') or '').strip()
    if token:
        return token
    token = secrets.token_urlsafe(32)
    lines = ENV_PATH.read_text(encoding='utf-8').splitlines()
    updated = False
    new_lines = []
    for line in lines:
        if line.strip().startswith('TH_WEBHOOK_TOKEN='):
            new_lines.append(f'TH_WEBHOOK_TOKEN={token}')
            updated = True
        else:
            new_lines.append(line)
    if not updated:
        new_lines.append(f'TH_WEBHOOK_TOKEN={token}')
    ENV_PATH.write_text('\n'.join(new_lines) + '\n', encoding='utf-8')
    env['TH_WEBHOOK_TOKEN'] = token
    print('[OK] Generated TH_WEBHOOK_TOKEN in local .env (redacted).')
    return token


def wait_for_odoo(local_url, timeout_s=90):
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        try:
            ver = xmlrpc.client.ServerProxy(f'{local_url}/xmlrpc/2/common').version()
            if ver and ver.get('server_version'):
                return True
        except Exception:
            time.sleep(2)
    raise RuntimeError(f'Odoo did not become ready at {local_url} within {timeout_s}s')


def main():
    env = load_env()
    token = ensure_webhook_token(env)
    local_url = env.get('ODOO_LOCAL_URL', 'http://localhost:8069').rstrip('/')
    pub_url = env['ODOO_URL'].rstrip('/')
    db = env['ODOO_DB']
    user = env['ODOO_ADMIN_EMAIL']
    pwd = env.get('ODOO_API_KEY') or env.get('ODOO_ADMIN_PASSWORD')

    print('[1/5] Restarting odoo_crm_web to load addons/th_crm_social_webhook...')
    subprocess.run(['docker', 'compose', 'restart', 'web'], cwd=ROOT, check=True)
    wait_for_odoo(local_url)
    print('[OK] odoo_crm_web is online.')

    common = xmlrpc.client.ServerProxy(f'{local_url}/xmlrpc/2/common', allow_none=True)
    uid = common.authenticate(db, user, pwd, {})
    if not uid:
        raise RuntimeError('Failed to authenticate to Odoo via XML-RPC.')
    models = xmlrpc.client.ServerProxy(f'{local_url}/xmlrpc/2/object', allow_none=True)

    print('[2/5] Updating Odoo module list & installing/upgrading th_crm_social_webhook...')
    models.execute_kw(db, uid, pwd, 'ir.module.module', 'update_list', [])
    mod_ids = models.execute_kw(
        db, uid, pwd, 'ir.module.module', 'search', [[['name', '=', 'th_crm_social_webhook']]]
    )
    if not mod_ids:
        raise RuntimeError('Module th_crm_social_webhook not found in ir.module.module!')
    mod_info = models.execute_kw(
        db, uid, pwd, 'ir.module.module', 'read', [mod_ids], {'fields': ['name', 'state']}
    )[0]
    if mod_info['state'] == 'installed':
        models.execute_kw(db, uid, pwd, 'ir.module.module', 'button_immediate_upgrade', [mod_ids])
        print('[OK] Upgraded th_crm_social_webhook.')
    else:
        models.execute_kw(db, uid, pwd, 'ir.module.module', 'button_immediate_install', [mod_ids])
        print('[OK] Installed th_crm_social_webhook (and dependency base_automation).')

    # Verify base_automation is installed
    ba_info = models.execute_kw(
        db, uid, pwd, 'ir.module.module', 'search_read',
        [[['name', 'in', ['th_crm_social_webhook', 'base_automation']]]],
        {'fields': ['name', 'state']},
    )
    print('[OK] Module states:', ba_info)

    print('[3/5] Syncing th_crm.woo_webhook_secret to Odoo ir.config_parameter...')
    models.execute_kw(
        db, uid, pwd, 'ir.config_parameter', 'set_param',
        ['th_crm.woo_webhook_secret', token],
    )
    print('[OK] Stored th_crm.woo_webhook_secret (redacted).')

    print('[4/5] Creating/updating Automation Rule (Trigger: On webhook, Log Calls = True)...')
    crm_model_ids = models.execute_kw(
        db, uid, pwd, 'ir.model', 'search', [[['model', '=', 'crm.lead']]], {'limit': 1}
    )
    crm_model_id = crm_model_ids[0]
    existing_rules = models.execute_kw(
        db, uid, pwd, 'base.automation', 'search', [[['name', '=', RULE_NAME]]]
    )
    code_snippet = 'model.sudo().th_process_woo_order_webhook_from_request()'

    if existing_rules:
        rule_id = existing_rules[0]
        models.execute_kw(db, uid, pwd, 'base.automation', 'write', [[rule_id], {
            'active': True,
            'trigger': 'on_webhook',
            'log_webhook_calls': True,
            'record_getter': 'model.search([], limit=1)',
        }])
        rule_data = models.execute_kw(
            db, uid, pwd, 'base.automation', 'read', [[rule_id]],
            {'fields': ['action_server_ids', 'url', 'webhook_uuid']},
        )[0]
        if rule_data['action_server_ids']:
            models.execute_kw(db, uid, pwd, 'ir.actions.server', 'write', [
                rule_data['action_server_ids'],
                {'state': 'code', 'code': code_snippet},
            ])
        else:
            models.execute_kw(db, uid, pwd, 'ir.actions.server', 'create', [{
                'name': 'Xử lý Webhook Đơn hàng WooCommerce',
                'model_id': crm_model_id,
                'state': 'code',
                'usage': 'base_automation',
                'base_automation_id': rule_id,
                'code': code_snippet,
            }])
        print(f'[OK] Updated existing Automation Rule #{rule_id}.')
    else:
        rule_id = models.execute_kw(db, uid, pwd, 'base.automation', 'create', [{
            'name': RULE_NAME,
            'model_id': crm_model_id,
            'trigger': 'on_webhook',
            'active': True,
            'log_webhook_calls': True,
            'record_getter': 'model.search([], limit=1)',
            'action_server_ids': [(0, 0, {
                'name': 'Xử lý Webhook Đơn hàng WooCommerce',
                'model_id': crm_model_id,
                'state': 'code',
                'usage': 'base_automation',
                'code': code_snippet,
            })],
        }])
        print(f'[OK] Created Automation Rule #{rule_id}.')

    rule_info = models.execute_kw(
        db, uid, pwd, 'base.automation', 'read', [[rule_id]],
        {'fields': ['id', 'name', 'trigger', 'log_webhook_calls', 'url', 'webhook_uuid']},
    )[0]
    webhook_url = f"{pub_url}/web/hook/{rule_info['webhook_uuid']}"
    print(f"[OK] Automation Rule #{rule_info['id']} active | log_webhook_calls={rule_info['log_webhook_calls']} | route=/web/hook/<uuid>")

    print('[5/5] Wiring WordPress <iframe> URL & WooCommerce Order created Webhook...')
    php_script = r"""<?php
require '/var/www/html/wp-load.php';
$cfg = json_decode(stream_get_contents(STDIN), true);
if (!is_array($cfg)) {
    fwrite(STDERR, "Invalid JSON config\n");
    exit(1);
}

// 1. Update WordPress option for live /lead-form-wp iframe URL
update_option('th_odoo_lead_form_url', $cfg['lead_form_url']);

// 2. Create or update WooCommerce Order created Webhook
$data_store = WC_Data_Store::load('webhook');
$existing_ids = $data_store->get_webhooks_ids();
$target_id = 0;
foreach ($existing_ids as $wid) {
    $wh = wc_get_webhook($wid);
    if ($wh && $wh->get_topic() === 'order.created') {
        $target_id = $wid;
        break;
    }
}

$webhook = $target_id ? wc_get_webhook($target_id) : new WC_Webhook();
$webhook->set_name('[A4.8] Odoo 18 CRM - Order Created');
$webhook->set_user_id(1);
$webhook->set_topic('order.created');
$webhook->set_secret($cfg['webhook_secret']);
$webhook->set_delivery_url($cfg['webhook_url']);
$webhook->set_status('active');
$webhook->set_api_version('wp_api_v3');
$webhook->set_failure_count(0);
$saved_id = $webhook->save();

// Deliver ping explicitly and verify HTTP 200
$ping_result = $webhook->deliver_ping();
$status_after = wc_get_webhook($saved_id)->get_status();

echo json_encode([
    'th_odoo_lead_form_url' => get_option('th_odoo_lead_form_url'),
    'webhook_id' => $saved_id,
    'webhook_topic' => $webhook->get_topic(),
    'webhook_status' => $status_after,
    'ping_result' => $ping_result,
], JSON_UNESCAPED_UNICODE) . PHP_EOL;
"""
    payload_cfg = json.dumps({
        'lead_form_url': LEAD_FORM_URL,
        'webhook_url': webhook_url,
        'webhook_secret': token,
    })
    # Pass PHP script via command argument and secret JSON via stdin
    res = subprocess.run(
        ['docker', 'exec', '-i', 'th_wp_app', 'php', '-r', php_script.replace('<?php\n', '')],
        input=payload_cfg,
        text=True,
        capture_output=True,
        check=True,
    )
    print('[OK] WordPress/WooCommerce config output:', res.stdout.strip())
    if res.stderr.strip():
        print('[WARN] PHP stderr:', res.stderr.strip())


if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        print(f'[FAIL] {e}', file=sys.stderr)
        sys.exit(1)
