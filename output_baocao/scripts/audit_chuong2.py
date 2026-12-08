# -*- coding: utf-8 -*-
"""
Script kiểm kê hệ thống Odoo 18 Community ở chế độ STRICT READ-ONLY cho Chương 2 (A4.2.1 & A4.2.2).
- Chỉ cho phép các lời gọi JSON-RPC chỉ đọc: version, authenticate, search_read, search_count, read.
- Ghi đầy đủ nhật ký mọi lệnh RPC vào output_baocao/chuong2_rpc_log.json để kiểm chứng 0 đột biến.
- Xuất số liệu thực tế + db_fingerprint + cleanup_warnings ra output_baocao/chuong2_audit.json.
"""

import json
import subprocess
import urllib.request
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

BASE_DIR = Path(r"C:\Users\NHAN TAI\odoo crm thanh hằng")
OUT_DIR = BASE_DIR / "output_baocao"
AUDIT_JSON = OUT_DIR / "chuong2_audit.json"
RPC_LOG_JSON = OUT_DIR / "chuong2_rpc_log.json"

ALLOWED_RPC_METHODS = {"version", "authenticate", "search_read", "search_count", "read"}


def load_env():
    env = {}
    for ln in (BASE_DIR / ".env").read_text(encoding="utf-8").splitlines():
        ln = ln.strip()
        if ln and not ln.startswith("#") and "=" in ln:
            k, v = ln.split("=", 1)
            env[k.strip()] = v.strip().strip('"').strip("'")
    return env


class ReadOnlyOdooClient:
    def __init__(self, url, db, email, secret):
        self.url = url.rstrip("/") + "/jsonrpc"
        self.db = db
        self.email = email
        self.secret = secret
        self.uid = None
        self.rpc_log = []

    def _post(self, service, method, args, meta_model=None):
        if service == "common":
            if method not in ("version", "authenticate"):
                raise RuntimeError(f"BLOCKED common method: {method}")
        elif service == "object":
            if method != "execute_kw":
                raise RuntimeError(f"BLOCKED object method: {method}")
            kw_method = args[4]
            if kw_method not in ALLOWED_RPC_METHODS:
                raise RuntimeError(f"STRICT READ-ONLY VIOLATION: {kw_method} is forbidden!")
        else:
            raise RuntimeError(f"BLOCKED service: {service}")

        payload = json.dumps(
            {
                "jsonrpc": "2.0",
                "method": "call",
                "params": {"service": service, "method": method, "args": args},
                "id": len(self.rpc_log) + 1,
            }
        ).encode("utf-8")
        req = urllib.request.Request(
            self.url,
            data=payload,
            headers={"Content-Type": "application/json", "User-Agent": "OdooAuditReadOnly/1.0"},
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        if "error" in data:
            raise RuntimeError(f"Odoo RPC Error: {data['error']}")

        self.rpc_log.append(
            {
                "seq": len(self.rpc_log) + 1,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "service": service,
                "method": args[4] if service == "object" else method,
                "model": meta_model or (args[3] if service == "object" else None),
            }
        )
        return data["result"]

    def connect(self):
        ver = self._post("common", "version", [])
        self.uid = self._post("common", "authenticate", [self.db, self.email, self.secret, {}])
        if not self.uid:
            raise RuntimeError("Authentication failed on Odoo")
        return ver

    def search_read(self, model, domain, fields=None, **opts):
        kw = dict(opts)
        if fields is not None:
            kw["fields"] = fields
        return self._post("object", "execute_kw", [self.db, self.uid, self.secret, model, "search_read", [domain], kw], model)

    def search_count(self, model, domain, **opts):
        return self._post("object", "execute_kw", [self.db, self.uid, self.secret, model, "search_count", [domain], opts], model)


def collect_local_infra():
    docker_out = subprocess.check_output(
        ["docker", "ps", "--format", "{{.Names}}|{{.Image}}|{{.Status}}|{{.Ports}}"],
        text=True,
        encoding="utf-8",
    ).strip().splitlines()
    containers = []
    for ln in docker_out:
        parts = ln.split("|")
        if len(parts) == 4:
            containers.append({"name": parts[0], "image": parts[1], "status": parts[2], "ports": parts[3]})

    cf_status = "Unknown"
    try:
        ps_out = subprocess.check_output(
            ["powershell", "-NoProfile", "-Command", "(Get-Service Cloudflared -ErrorAction SilentlyContinue).Status"],
            text=True,
            encoding="utf-8",
        ).strip()
        cf_status = ps_out or "Not Found"
    except Exception:
        pass
    return {"docker_containers": containers, "cloudflared_service": cf_status}


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    env = load_env()
    base_url = env.get("ODOO_URL", "https://odoo.tramhuongthanhhang.me").rstrip("/")
    db_name = env["ODOO_DB"]
    admin_email = env["ODOO_ADMIN_EMAIL"]
    secret = env.get("ODOO_API_KEY") or env["ODOO_ADMIN_PASSWORD"]

    client = ReadOnlyOdooClient(base_url, db_name, admin_email, secret)
    version_info = client.connect()
    infra = collect_local_infra()

    # 1. System Parameters & Installed Apps
    sys_params = client.search_read(
        "ir.config_parameter",
        [["key", "in", ["web.base.url", "web.base.url.freeze", "crm.pls_fields"]]],
        ["key", "value"],
    )
    param_map = {p["key"]: p["value"] for p in sys_params}
    apps = client.search_read(
        "ir.module.module",
        [["state", "=", "installed"], ["application", "=", True]],
        ["name", "shortdesc", "installed_version"],
    )

    # 2. Company, Layout, Currency, Languages
    comp = client.search_read(
        "res.company",
        [["id", "=", 1]],
        [
            "name", "street", "city", "phone", "email", "vat",
            "currency_id", "external_report_layout_id", "paperformat_id",
            "primary_color", "secondary_color", "font", "report_header", "report_footer", "logo",
        ],
    )[0]
    comp["has_logo"] = bool(comp.pop("logo", None))

    currencies = client.search_read("res.currency", [["active", "=", True]], ["name", "symbol", "position"])
    languages = client.search_read("res.lang", [["active", "=", True]], ["name", "code", "iso_code"])

    # 3. Users, Groups (RBAC), Departments, Employees
    users = client.search_read(
        "res.users",
        [["share", "=", False]],
        ["id", "name", "login", "tz", "active", "image_128", "groups_id"],
        order="id asc",
    )
    all_gid = sorted({gid for u in users for gid in u.get("groups_id", [])})
    groups = client.search_read("res.groups", [["id", "in", all_gid]], ["id", "name", "full_name", "category_id"])
    gmap = {g["id"]: g for g in groups}
    use_leads_enabled = any("Leads" in (g.get("full_name") or "") or g.get("name") == "Show Lead Menu" for g in groups)

    user_details = []
    for u in users:
        ugroups = [gmap[gid]["full_name"] for gid in u.get("groups_id", []) if gid in gmap]
        relevant_rbac = [
            fn for fn in sorted(ugroups)
            if any(
                fn.startswith(pref)
                for pref in (
                    "Sales /",
                    "Invoicing /",
                    "Employees /",
                    "Administration /",
                    "Extra Rights / Contact",
                    "Technical / Show Lead",
                )
            )
        ]
        user_details.append(
            {
                "id": u["id"],
                "name": u["name"],
                "login": u["login"],
                "tz": u["tz"],
                "active": u["active"],
                "has_custom_avatar": bool(u.pop("image_128", None)),
                "group_count": len(u.get("groups_id", [])),
                "rbac_highlights": relevant_rbac,
            }
        )

    departments = client.search_read("hr.department", [], ["id", "name", "manager_id", "total_employee"], order="id asc")
    employees = client.search_read("hr.employee", [], ["id", "name", "work_email", "department_id", "job_title", "user_id"], order="id asc")

    # 4. Outgoing Mail Server (tuyệt đối không đọc smtp_pass)
    smtp_servers = client.search_read(
        "ir.mail_server",
        [],
        ["id", "name", "smtp_host", "smtp_port", "smtp_encryption", "smtp_authentication", "smtp_user", "active"],
    )

    # 5. CRM Config: Sales Teams, Stages, Lost Reasons
    teams = client.search_read("crm.team", [], ["id", "name", "user_id", "member_ids", "use_leads", "use_opportunities", "alias_name"], order="id asc")
    stages = client.search_read("crm.stage", [], ["id", "name", "sequence", "is_won", "team_id"], order="sequence asc")
    lost_reasons = client.search_read("crm.lost.reason", [["active", "in", [True, False]]], ["id", "name", "active", "leads_count"], order="id asc")

    # 6. Master Data & Transactional Data
    products = client.search_read(
        "product.template",
        [["default_code", "!=", False]],
        ["id", "default_code", "name", "categ_id", "uom_id", "list_price", "image_128"],
        order="default_code asc",
    )
    priced_products = [p for p in products if (p.get("list_price") or 0) > 0]
    img_products = [p for p in products if bool(p.get("image_128"))]
    for p in products:
        p["has_image"] = bool(p.pop("image_128", None))
    th_categories = client.search_read("product.category", [["name", "ilike", "TH -"]], ["id", "complete_name"], order="complete_name asc")
    uoms_used = sorted({p["uom_id"][1] for p in products if p.get("uom_id")})

    partners_kh = client.search_read(
        "res.partner",
        [["ref", "=like", "KH-%"]],
        ["id", "ref", "name", "is_company", "email", "phone", "category_id"],
        order="ref asc",
    )
    partner_tags = client.search_read("res.partner.category", [], ["id", "name"])
    ptag_map = {t["id"]: t["name"] for t in partner_tags}
    tag_counter = Counter()
    for pr in partners_kh:
        for tid in pr.get("category_id", []):
            tag_counter[ptag_map.get(tid, str(tid))] += 1

    all_leads = client.search_read(
        "crm.lead",
        [],
        ["id", "name", "type", "partner_id", "stage_id", "team_id", "user_id", "source_id", "lost_reason_id", "expected_revenue", "date_deadline", "create_date", "active"],
        context={"active_test": False},
        order="id asc",
    )
    ch_leads = [l for l in all_leads if "[CH-" in (l.get("name") or "")]
    lab_leads = [l for l in all_leads if "[LAB" in (l.get("name") or "").upper() or "[TEST" in (l.get("name") or "").upper()]
    lab_partners = client.search_read(
        "res.partner",
        ["|", ["name", "ilike", "LAB"], ["name", "ilike", "TEST"]],
        ["id", "name", "ref", "email"],
    )

    stage_counter = Counter(l["stage_id"][1] if l.get("stage_id") else "N/A" for l in ch_leads)
    active_ch = [l for l in ch_leads if l.get("active")]
    lost_ch = [l for l in ch_leads if not l.get("active")]
    team_counter = Counter(l["team_id"][1] if l.get("team_id") else "N/A" for l in ch_leads)
    utm_counter = Counter(l["source_id"][1] if l.get("source_id") else "Chưa gắn UTM" for l in ch_leads)
    month_counter = Counter((l.get("date_deadline") or "N/A")[:7] for l in ch_leads)
    total_ch_expected = sum(float(l.get("expected_revenue") or 0) for l in ch_leads)

    sale_orders = client.search_read(
        "sale.order",
        [],
        ["id", "name", "partner_id", "amount_total", "state", "date_order", "team_id", "opportunity_id"],
        order="id asc",
    )
    so_state_counter = Counter(so["state"] for so in sale_orders)
    confirmed_so_total = sum(float(so["amount_total"] or 0) for so in sale_orders if so["state"] == "sale")

    open_activities = client.search_count("mail.activity", [])
    done_activities = client.search_count("mail.message", [["mail_activity_type_id", "!=", False]])
    lead_log_notes = client.search_count("mail.message", [["model", "=", "crm.lead"], ["message_type", "in", ["comment", "email"]]])

    # 7. DB Fingerprint để Verify Read-Only tuyệt đối
    fp_models = ["product.template", "res.partner", "crm.lead", "sale.order", "res.users", "hr.department", "ir.mail_server"]
    db_fingerprint = {}
    for m in fp_models:
        cnt = client.search_count(m, [], context={"active_test": False})
        latest = client.search_read(m, [], ["write_date"], order="write_date desc", limit=1, context={"active_test": False})
        db_fingerprint[m] = {"count": cnt, "max_write_date": latest[0]["write_date"] if latest else None}

    # 8. Cleanup Warnings
    cleanup_warnings = []
    for l in lab_leads:
        cleanup_warnings.append(
            {
                "code": "LAB_LEAD_PRESENT",
                "severity": "HIGH",
                "model": "crm.lead",
                "record_id": l["id"],
                "summary": f"Bản ghi kiểm thử {l['name']!r} (expected_revenue={l['expected_revenue']:,.0f} ₫) vẫn đang active trên Pipeline.",
                "recommended_action": "Archive hoặc xóa bản ghi test này trước khi chụp biểu đồ báo cáo Task 3 (A4.6) để không làm sai lệch doanh thu.",
            }
        )
    for pr in lab_partners:
        cleanup_warnings.append(
            {
                "code": "LAB_PARTNER_PRESENT",
                "severity": "MEDIUM",
                "model": "res.partner",
                "record_id": pr["id"],
                "summary": f"Đối tác kiểm thử {pr['name']!r} ({pr.get('email')}) còn tồn tại trong Contacts.",
                "recommended_action": "Xóa hoặc Archive đối tác test sau khi hoàn tất đối chiếu API để danh sách khách hàng chỉ còn đúng 18 KH-001..KH-018.",
            }
        )
    wbu = param_map.get("web.base.url", "")
    wbuf = param_map.get("web.base.url.freeze", "")
    if not wbu.startswith("https://") or str(wbuf).lower() not in ("true", "1"):
        cleanup_warnings.append(
            {
                "code": "WEB_BASE_URL_NOT_FROZEN_HTTPS",
                "severity": "MEDIUM",
                "model": "ir.config_parameter",
                "record_id": None,
                "summary": f"web.base.url hiện là {wbu!r} (chưa phải https://) và web.base.url.freeze={wbuf!r} (chưa khóa).",
                "recommended_action": "Khi được phép cấu hình, cập nhật web.base.url = https://odoo.tramhuongthanhhang.me và web.base.url.freeze = True để tránh Odoo tự ghi đè thành http://localhost:8069.",
            }
        )

    audit_data = {
        "audited_at": datetime.now(timezone.utc).isoformat(),
        "mode": "STRICT_READ_ONLY",
        "server": {
            "https_url": base_url,
            "database": db_name,
            "server_version": version_info.get("server_version"),
            "protocol_version": version_info.get("protocol_version"),
            "system_parameters": param_map,
            "installed_apps": [a["name"] for a in apps],
            "infrastructure": infra,
        },
        "company_and_layout": comp,
        "i18n_and_currency": {
            "active_currencies": currencies,
            "active_languages": languages,
        },
        "users_departments_rbac": {
            "internal_users_count": len(user_details),
            "users": user_details,
            "departments_count": len(departments),
            "departments": departments,
            "employees_count": len(employees),
            "employees": employees,
        },
        "smtp": smtp_servers,
        "crm_config": {
            "use_leads_enabled": use_leads_enabled,
            "sales_teams_count": len(teams),
            "sales_teams": teams,
            "pipeline_stages_count": len(stages),
            "pipeline_stages": stages,
            "lost_reasons_count": len(lost_reasons),
            "lost_reasons": lost_reasons,
        },
        "master_and_transactional_data": {
            "products": {
                "total_skus": len(products),
                "priced_skus_simulated": len(priced_products),
                "with_image_count": len(img_products),
                "th_categories_count": len(th_categories),
                "th_categories": [c["complete_name"] for c in th_categories],
                "uoms_used": uoms_used,
            },
            "customers": {
                "kh_customers_count": len(partners_kh),
                "tag_breakdown": dict(tag_counter),
            },
            "opportunities": {
                "business_opportunities_count": len(ch_leads),
                "active_ch_count": len(active_ch),
                "lost_ch_count": len(lost_ch),
                "raw_total_crm_lead_rows": len(all_leads),
                "lab_test_leads_count": len(lab_leads),
                "total_expected_revenue_simulated": total_ch_expected,
                "by_stage": dict(stage_counter),
                "by_team": dict(team_counter),
                "by_utm_source": dict(utm_counter),
                "by_deadline_month": dict(sorted(month_counter.items())),
            },
            "sale_orders": {
                "total_orders": len(sale_orders),
                "by_state": dict(so_state_counter),
                "confirmed_sales_total_simulated": confirmed_so_total,
            },
            "activities_and_chatter": {
                "open_activities": open_activities,
                "done_activities_logged": done_activities,
                "total_activities_tracked": open_activities + done_activities,
                "crm_lead_messages_and_notes": lead_log_notes,
            },
        },
        "db_fingerprint": db_fingerprint,
        "cleanup_warnings": cleanup_warnings,
    }

    AUDIT_JSON.write_text(json.dumps(audit_data, ensure_ascii=False, indent=2), encoding="utf-8")
    RPC_LOG_JSON.write_text(json.dumps(client.rpc_log, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[AUDIT OK] Đã ghi {AUDIT_JSON} và {RPC_LOG_JSON} ({len(client.rpc_log)} RPC calls READ-ONLY).")
    print(f"[CLEANUP WARNINGS] Số lượng cảnh báo: {len(cleanup_warnings)}")
    for w in cleanup_warnings:
        print(f"  - [{w['severity']}] {w['code']}: {w['summary']}")


if __name__ == "__main__":
    main()
