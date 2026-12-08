# -*- coding: utf-8 -*-
"""
Script kiểm kê dữ liệu Báo cáo CRM & Sales ở chế độ STRICT READ-ONLY cho Chương 4 (TASK 3 – A4.6).
- Chỉ cho phép các lời gọi JSON-RPC chỉ đọc: version, authenticate, search_read, search_count, read.
- Ghi đầy đủ nhật ký lệnh RPC vào output_baocao/chuong4_rpc_log.json (0 đột biến).
- Xuất số liệu phân tích đa chiều + db_fingerprint ra output_baocao/chuong4_audit.json.
"""

import json
import urllib.request
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

BASE_DIR = Path(r"C:\Users\NHAN TAI\odoo crm thanh hằng")
OUT_DIR = BASE_DIR / "output_baocao"
AUDIT_JSON = OUT_DIR / "chuong4_audit.json"
RPC_LOG_JSON = OUT_DIR / "chuong4_rpc_log.json"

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
            headers={"Content-Type": "application/json", "User-Agent": "OdooAuditCh4ReadOnly/1.0"},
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
        self._post("common", "version", [])
        self.uid = self._post("common", "authenticate", [self.db, self.email, self.secret, {}])
        if not self.uid:
            raise RuntimeError("Authentication failed")

    def search_read(self, model, domain, fields=None, **opts):
        kw = dict(opts)
        if fields is not None:
            kw["fields"] = fields
        return self._post("object", "execute_kw", [self.db, self.uid, self.secret, model, "search_read", [domain], kw], model)

    def search_count(self, model, domain, **opts):
        return self._post("object", "execute_kw", [self.db, self.uid, self.secret, model, "search_count", [domain], opts], model)


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    env = load_env()
    base_url = env.get("ODOO_URL", "https://odoo.tramhuongthanhhang.me").rstrip("/")
    c = ReadOnlyOdooClient(base_url, env["ODOO_DB"], env["ODOO_ADMIN_EMAIL"], env.get("ODOO_API_KEY") or env["ODOO_ADMIN_PASSWORD"])
    c.connect()

    stages = c.search_read("crm.stage", [], ["id", "name", "sequence", "is_won"], order="sequence asc")
    stage_order = [s["name"] for s in stages]
    won_stage_names = {s["name"] for s in stages if s.get("is_won")}

    leads = c.search_read(
        "crm.lead",
        [],
        [
            "id", "name", "type", "active", "stage_id", "team_id", "user_id",
            "source_id", "lost_reason_id", "expected_revenue", "date_deadline", "create_date", "probability",
        ],
        context={"active_test": False},
        order="id asc",
    )

    total_all_rev = sum(float(l.get("expected_revenue") or 0) for l in leads)
    active_leads = [l for l in leads if l.get("active")]
    lost_leads = [l for l in leads if not l.get("active")]
    total_active_rev = sum(float(l.get("expected_revenue") or 0) for l in active_leads)
    total_lost_rev = sum(float(l.get("expected_revenue") or 0) for l in lost_leads)

    # 1. Theo Stage
    stage_active = defaultdict(lambda: {"count": 0, "expected_revenue": 0.0})
    stage_all = defaultdict(lambda: {"count": 0, "expected_revenue": 0.0})
    for l in leads:
        st = l["stage_id"][1] if l.get("stage_id") else "N/A"
        rev = float(l.get("expected_revenue") or 0)
        stage_all[st]["count"] += 1
        stage_all[st]["expected_revenue"] += rev
        if l.get("active"):
            stage_active[st]["count"] += 1
            stage_active[st]["expected_revenue"] += rev

    by_stage_active = []
    by_stage_all = []
    for st in stage_order:
        a = stage_active[st]
        al = stage_all[st]
        by_stage_active.append({
            "stage": st,
            "is_won": st in won_stage_names,
            "count": a["count"],
            "expected_revenue": a["expected_revenue"],
            "share_pct": round((a["expected_revenue"] / total_active_rev * 100) if total_active_rev else 0, 1),
        })
        by_stage_all.append({
            "stage": st,
            "is_won": st in won_stage_names,
            "count": al["count"],
            "expected_revenue": al["expected_revenue"],
            "share_pct": round((al["expected_revenue"] / total_all_rev * 100) if total_all_rev else 0, 1),
        })

    # 2. Theo Sales Team
    team_acc = defaultdict(lambda: {
        "total_count": 0, "active_count": 0, "won_count": 0, "lost_count": 0,
        "total_expected_revenue": 0.0, "active_expected_revenue": 0.0, "won_expected_revenue": 0.0,
    })
    for l in leads:
        tm = l["team_id"][1] if l.get("team_id") else "Chưa phân đội"
        st = l["stage_id"][1] if l.get("stage_id") else ""
        rev = float(l.get("expected_revenue") or 0)
        team_acc[tm]["total_count"] += 1
        team_acc[tm]["total_expected_revenue"] += rev
        if l.get("active"):
            team_acc[tm]["active_count"] += 1
            team_acc[tm]["active_expected_revenue"] += rev
            if st in won_stage_names:
                team_acc[tm]["won_count"] += 1
                team_acc[tm]["won_expected_revenue"] += rev
        else:
            team_acc[tm]["lost_count"] += 1

    by_team = []
    for tm, d in sorted(team_acc.items(), key=lambda kv: -kv[1]["total_expected_revenue"]):
        d_out = dict(d)
        d_out["team"] = tm
        d_out["share_pct"] = round((d["total_expected_revenue"] / total_all_rev * 100) if total_all_rev else 0, 1)
        by_team.append(d_out)

    # 3. Theo Salesperson
    user_acc = defaultdict(lambda: {"total_count": 0, "active_count": 0, "won_count": 0, "lost_count": 0, "total_expected_revenue": 0.0})
    for l in leads:
        us = l["user_id"][1] if l.get("user_id") else "Chưa gán"
        st = l["stage_id"][1] if l.get("stage_id") else ""
        rev = float(l.get("expected_revenue") or 0)
        user_acc[us]["total_count"] += 1
        user_acc[us]["total_expected_revenue"] += rev
        if l.get("active"):
            user_acc[us]["active_count"] += 1
            if st in won_stage_names:
                user_acc[us]["won_count"] += 1
        else:
            user_acc[us]["lost_count"] += 1
    by_salesperson = [
        {"salesperson": u, **vals}
        for u, vals in sorted(user_acc.items(), key=lambda kv: -kv[1]["total_expected_revenue"])
    ]

    # 4. Theo Tháng Expected Closing (date_deadline)
    deadline_acc = defaultdict(lambda: {"count": 0, "expected_revenue": 0.0})
    for l in leads:
        m = (l.get("date_deadline") or "Chưa đặt hạn")[:7] if l.get("date_deadline") else "Chưa đặt hạn"
        deadline_acc[m]["count"] += 1
        deadline_acc[m]["expected_revenue"] += float(l.get("expected_revenue") or 0)
    by_deadline_month = [
        {"month": m, **vals}
        for m, vals in sorted(deadline_acc.items(), key=lambda kv: (kv[0] == "Chưa đặt hạn", kv[0]))
    ]

    # 5. Theo Nguồn UTM (source_id)
    utm_acc = defaultdict(lambda: {"count": 0, "expected_revenue": 0.0})
    for l in leads:
        ut = l["source_id"][1] if l.get("source_id") else "Trực tiếp / Chưa gắn UTM"
        utm_acc[ut]["count"] += 1
        utm_acc[ut]["expected_revenue"] += float(l.get("expected_revenue") or 0)
    by_utm_source = []
    for ut, vals in sorted(utm_acc.items(), key=lambda kv: -kv[1]["expected_revenue"]):
        by_utm_source.append({
            "source": ut,
            "count": vals["count"],
            "expected_revenue": vals["expected_revenue"],
            "share_pct": round((vals["expected_revenue"] / total_all_rev * 100) if total_all_rev else 0, 1),
        })

    # 6. Theo Nguyên nhân thất bại (Lost Reasons)
    lost_acc = defaultdict(lambda: {"count": 0, "expected_revenue": 0.0, "leads": []})
    for l in lost_leads:
        lr = l["lost_reason_id"][1] if l.get("lost_reason_id") else "Không rõ"
        lost_acc[lr]["count"] += 1
        lost_acc[lr]["expected_revenue"] += float(l.get("expected_revenue") or 0)
        lost_acc[lr]["leads"].append(l["name"])
    by_lost_reason = [
        {"reason": lr, **vals}
        for lr, vals in sorted(lost_acc.items(), key=lambda kv: -kv[1]["expected_revenue"])
    ]

    # 7. Phân hệ Sales (sale.order & sale.report)
    sale_orders = c.search_read(
        "sale.order",
        [],
        ["id", "name", "partner_id", "amount_untaxed", "amount_total", "state", "date_order", "team_id", "user_id"],
        order="id asc",
    )
    so_state_acc = defaultdict(lambda: {"count": 0, "amount_total": 0.0, "amount_untaxed": 0.0})
    so_team_acc = defaultdict(lambda: {"count": 0, "amount_total": 0.0, "confirmed_count": 0, "confirmed_total": 0.0})
    so_cust_acc = defaultdict(lambda: {"team": "", "orders": 0, "state": "", "amount_total": 0.0})
    for so in sale_orders:
        st = so["state"]
        tot = float(so.get("amount_total") or 0)
        unt = float(so.get("amount_untaxed") or 0)
        tm = so["team_id"][1] if so.get("team_id") else "N/A"
        pn = so["partner_id"][1] if so.get("partner_id") else "N/A"
        so_state_acc[st]["count"] += 1
        so_state_acc[st]["amount_total"] += tot
        so_state_acc[st]["amount_untaxed"] += unt
        so_team_acc[tm]["count"] += 1
        so_team_acc[tm]["amount_total"] += tot
        if st == "sale":
            so_team_acc[tm]["confirmed_count"] += 1
            so_team_acc[tm]["confirmed_total"] += tot
        so_cust_acc[pn]["team"] = tm
        so_cust_acc[pn]["orders"] += 1
        so_cust_acc[pn]["state"] = st
        so_cust_acc[pn]["amount_total"] += tot

    sale_report_lines = c.search_read(
        "sale.report",
        [],
        ["name", "state", "partner_id", "team_id", "categ_id", "price_total", "price_subtotal", "product_uom_qty"],
        order="id asc",
    )
    cat_acc = defaultdict(lambda: {"qty": 0.0, "price_total": 0.0})
    for sr_line in sale_report_lines:
        cat = sr_line["categ_id"][1] if sr_line.get("categ_id") else "Khác"
        cat_acc[cat]["qty"] += float(sr_line.get("product_uom_qty") or 0)
        cat_acc[cat]["price_total"] += float(sr_line.get("price_total") or 0)

    # 8. DB Fingerprint
    fp_models = ["product.template", "res.partner", "crm.lead", "sale.order", "res.users", "hr.department", "ir.mail_server"]
    db_fingerprint = {}
    for m in fp_models:
        cnt = c.search_count(m, [], context={"active_test": False})
        latest = c.search_read(m, [], ["write_date"], order="write_date desc", limit=1, context={"active_test": False})
        db_fingerprint[m] = {"count": cnt, "max_write_date": latest[0]["write_date"] if latest else None}

    audit_data = {
        "audited_at": datetime.now(timezone.utc).isoformat(),
        "mode": "STRICT_READ_ONLY",
        "crm_summary": {
            "total_opportunities": len(leads),
            "active_opportunities": len(active_leads),
            "lost_opportunities": len(lost_leads),
            "total_expected_revenue_all": total_all_rev,
            "total_expected_revenue_active": total_active_rev,
            "total_expected_revenue_lost": total_lost_rev,
            "by_stage_active": by_stage_active,
            "by_stage_all": by_stage_all,
            "by_team": by_team,
            "by_salesperson": by_salesperson,
            "by_expected_closing_month": by_deadline_month,
            "by_utm_source": by_utm_source,
            "by_lost_reason": by_lost_reason,
        },
        "sales_summary": {
            "total_documents": len(sale_orders),
            "total_amount_all": sum(float(s.get("amount_total") or 0) for s in sale_orders),
            "confirmed_count": so_state_acc["sale"]["count"],
            "confirmed_amount_total": so_state_acc["sale"]["amount_total"],
            "confirmed_amount_untaxed": so_state_acc["sale"]["amount_untaxed"],
            "pending_count": so_state_acc["sent"]["count"] + so_state_acc["draft"]["count"],
            "pending_amount_total": so_state_acc["sent"]["amount_total"] + so_state_acc["draft"]["amount_total"],
            "by_state": [
                {"state": st, **vals} for st, vals in sorted(so_state_acc.items(), key=lambda kv: -kv[1]["amount_total"])
            ],
            "by_team": [
                {"team": tm, **vals} for tm, vals in sorted(so_team_acc.items(), key=lambda kv: -kv[1]["amount_total"])
            ],
            "by_customer": [
                {"customer": cu, **vals} for cu, vals in sorted(so_cust_acc.items(), key=lambda kv: -kv[1]["amount_total"])
            ],
            "by_category": [
                {"category": cat, **vals} for cat, vals in sorted(cat_acc.items(), key=lambda kv: -kv[1]["price_total"])
            ],
        },
        "db_fingerprint": db_fingerprint,
    }

    AUDIT_JSON.write_text(json.dumps(audit_data, ensure_ascii=False, indent=2), encoding="utf-8")
    RPC_LOG_JSON.write_text(json.dumps(c.rpc_log, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[AUDIT CH4 OK] {AUDIT_JSON} ({len(c.rpc_log)} RPC calls READ-ONLY)")
    print(f"  CRM: {len(leads)} opps (18 Active={total_active_rev:,.0f}, 3 Lost={total_lost_rev:,.0f}, All={total_all_rev:,.0f})")
    print(f"  Sales: {len(sale_orders)} orders (Confirmed={so_state_acc['sale']['amount_total']:,.0f}, Total={audit_data['sales_summary']['total_amount_all']:,.0f})")


if __name__ == "__main__":
    main()
