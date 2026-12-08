# -*- coding: utf-8 -*-
"""
Phần A: Thực thi đúng 5 chỉnh sửa có kiểm soát trên Odoo (crm_thanhhang).
TUYỆT ĐỐI KHÔNG sửa/xóa 36 SKU (SP-...), 18 KH (KH-001..KH-018), 21 cơ hội ([CH-001]..[CH-021]), 7 sale.order.
"""

import json
import urllib.request
from pathlib import Path

BASE_DIR = Path(r"C:\Users\NHAN TAI\odoo crm thanh hằng")


def load_env():
    env = {}
    for ln in (BASE_DIR / ".env").read_text(encoding="utf-8").splitlines():
        ln = ln.strip()
        if ln and not ln.startswith("#") and "=" in ln:
            k, v = ln.split("=", 1)
            env[k.strip()] = v.strip().strip('"').strip("'")
    return env


class OdooClient:
    def __init__(self, url, db, email, secret):
        self.url = url.rstrip("/") + "/jsonrpc"
        self.db = db
        self.email = email
        self.secret = secret
        self.uid = None
        self._id = 0

    def rpc(self, service, method, args):
        self._id += 1
        payload = json.dumps(
            {
                "jsonrpc": "2.0",
                "method": "call",
                "params": {"service": service, "method": method, "args": args},
                "id": self._id,
            }
        ).encode("utf-8")
        req = urllib.request.Request(
            self.url,
            data=payload,
            headers={"Content-Type": "application/json", "User-Agent": "PartAFixControlled/1.0"},
        )
        with urllib.request.urlopen(req, timeout=25) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        if "error" in data:
            raise RuntimeError(f"Odoo RPC Error: {data['error']}")
        return data["result"]

    def connect(self):
        self.uid = self.rpc("common", "authenticate", [self.db, self.email, self.secret, {}])
        if not self.uid:
            raise RuntimeError("Odoo authenticate failed")
        return self.uid

    def kw(self, model, method, args, kwargs=None):
        return self.rpc("object", "execute_kw", [self.db, self.uid, self.secret, model, method, args, kwargs or {}])


def snapshot_protected_counts(c):
    return {
        "skus": c.kw("product.template", "search_count", [[["default_code", "=like", "SP-%"]]], {"context": {"active_test": False}}),
        "kh_partners": c.kw("res.partner", "search_count", [[["ref", "=like", "KH-%"]]], {"context": {"active_test": False}}),
        "ch_leads": c.kw("crm.lead", "search_count", [[["name", "ilike", "[CH-"]]], {"context": {"active_test": False}}),
        "sale_orders": c.kw("sale.order", "search_count", [[]]),
    }


def main():
    env = load_env()
    c = OdooClient(
        env.get("ODOO_URL", "https://odoo.tramhuongthanhhang.me"),
        env["ODOO_DB"],
        env["ODOO_ADMIN_EMAIL"],
        env.get("ODOO_API_KEY") or env["ODOO_ADMIN_PASSWORD"],
    )
    uid = c.connect()
    print(f"[CONNECTED] uid={uid}")

    before = snapshot_protected_counts(c)
    print(f"[BEFORE PROTECTED COUNTS] {before}")
    assert before == {"skus": 36, "kh_partners": 18, "ch_leads": 21, "sale_orders": 7}, f"Unexpected initial counts: {before}"

    # 1. Dọn sạch dữ liệu test [LAB-API]
    lab_leads = c.kw(
        "crm.lead",
        "search_read",
        [["|", ["name", "ilike", "LAB"], ["name", "ilike", "TEST"]]],
        {"fields": ["id", "name"], "context": {"active_test": False}},
    )
    for l in lab_leads:
        assert "[LAB" in l["name"].upper() or "[TEST" in l["name"].upper()
        try:
            c.kw("crm.lead", "unlink", [[l["id"]]])
            print(f"[1a] Unlinked crm.lead id={l['id']}: {l['name']}")
        except Exception as e:
            print(f"[1a WARN] unlink failed ({e}), archiving crm.lead id={l['id']}")
            c.kw("crm.lead", "write", [[l["id"]], {"active": False}])

    lab_partners = c.kw(
        "res.partner",
        "search_read",
        [["|", ["name", "ilike", "LAB"], ["name", "ilike", "TEST"]]],
        {"fields": ["id", "name", "ref"], "context": {"active_test": False}},
    )
    for p in lab_partners:
        assert not (p.get("ref") or "").startswith("KH-")
        try:
            c.kw("res.partner", "unlink", [[p["id"]]])
            print(f"[1b] Unlinked res.partner id={p['id']}: {p['name']}")
        except Exception as e:
            print(f"[1b WARN] unlink failed ({e}), archiving res.partner id={p['id']}")
            c.kw("res.partner", "write", [[p["id"]], {"active": False}])

    # Kiểm chứng lại tổng crm.lead và res.partner
    total_leads = c.kw("crm.lead", "search_count", [[]], {"context": {"active_test": False}})
    rem_lab_leads = c.kw("crm.lead", "search_count", [["|", ["name", "ilike", "LAB"], ["name", "ilike", "TEST"]]], {"context": {"active_test": False}})
    rem_lab_partners = c.kw("res.partner", "search_count", [["|", ["name", "ilike", "LAB"], ["name", "ilike", "TEST"]]], {"context": {"active_test": False}})
    print(f"[1 CHECK] total crm.lead={total_leads}, rem_lab_leads={rem_lab_leads}, rem_lab_partners={rem_lab_partners}")
    assert total_leads == 21 and rem_lab_leads == 0 and rem_lab_partners == 0

    # 2. Thiết lập lại Phân quyền RBAC theo nguyên tắc quyền tối thiểu
    # uid=8 (Nguyễn Chí Hiếu - Phòng Marketing): Sales/CRM User: All Documents + Contact Creation
    c.kw("res.users", "write", [[8], {
        "sel_groups_15_16_17": 16,
        "sel_groups_28_31": False,
        "sel_groups_44_45": False,
        "sel_groups_2_4": False,
        "sel_groups_46_47": False,
        "sel_groups_12": False,
        "in_group_9": True,
        "in_group_13": False,
        "in_group_25": False,
    }])
    print("[2a] Updated RBAC for uid=8 (Nguyễn Chí Hiếu): Sales User All Docs + Contacts")

    # uid=7 (Ngụy Trọng Phúc - Phòng Kinh Doanh): Sales/CRM User: All Documents + Contact Creation
    c.kw("res.users", "write", [[7], {
        "sel_groups_15_16_17": 16,
        "sel_groups_28_31": False,
        "sel_groups_44_45": False,
        "sel_groups_2_4": False,
        "sel_groups_46_47": False,
        "sel_groups_12": False,
        "in_group_9": True,
        "in_group_13": False,
        "in_group_25": False,
    }])
    print("[2b] Updated RBAC for uid=7 (Ngụy Trọng Phúc): Sales User All Docs + Contacts")

    # uid=6 (Chu Huỳnh Khánh An - Phòng Chăm sóc khách hàng): Sales/CRM Administrator + Invoicing Billing (28) + Contact Creation
    c.kw("res.users", "write", [[6], {
        "sel_groups_15_16_17": 17,
        "sel_groups_28_31": 28,
        "sel_groups_44_45": False,
        "sel_groups_2_4": False,
        "sel_groups_46_47": False,
        "in_group_9": True,
        "in_group_13": False,
        "in_group_25": False,
    }])
    print("[2c] Updated RBAC for uid=6 (Chu Huỳnh Khánh An): Sales Admin + Invoicing Billing + Contacts")

    # Kiểm tra lại groups của 4 user
    users_after = c.kw("res.users", "search_read", [[["id", "in", [2, 6, 7, 8]]]], {"fields": ["id", "name", "groups_id"], "order": "id asc"})
    for u in users_after:
        ginfo = c.kw("res.groups", "search_read", [[["id", "in", u["groups_id"]]]], {"fields": ["full_name"]})
        rel = sorted(g["full_name"] for g in ginfo if any(g["full_name"].startswith(p) for p in ("Sales /", "Invoicing /", "Employees /", "Administration /", "Extra Rights / Contact")))
        print(f"    -> uid={u['id']} ({u['name']}): {rel}")

    # 3. Chuẩn hóa Múi giờ & Khóa Tham số hệ thống
    c.kw("res.users", "write", [[2, 6, 7, 8], {"tz": "Asia/Ho_Chi_Minh"}])
    print("[3a] Set tz='Asia/Ho_Chi_Minh' for uid=[2, 6, 7, 8]")

    wbu = c.kw("ir.config_parameter", "search_read", [[["key", "=", "web.base.url"]]], {"fields": ["id", "value"]})
    if wbu:
        c.kw("ir.config_parameter", "write", [[wbu[0]["id"]], {"value": "https://odoo.tramhuongthanhhang.me"}])
    else:
        c.kw("ir.config_parameter", "create", [{"key": "web.base.url", "value": "https://odoo.tramhuongthanhhang.me"}])

    wbuf = c.kw("ir.config_parameter", "search_read", [[["key", "=", "web.base.url.freeze"]]], {"fields": ["id", "value"]})
    if wbuf:
        c.kw("ir.config_parameter", "write", [[wbuf[0]["id"]], {"value": "True"}])
    else:
        c.kw("ir.config_parameter", "create", [{"key": "web.base.url.freeze", "value": "True"}])
    print("[3b] Set web.base.url='https://odoo.tramhuongthanhhang.me' & web.base.url.freeze='True'")

    # 4. Hoàn thiện Sales Team & Lost Reason
    c.kw("crm.team", "write", [[1], {"user_id": 7}])
    print("[4a] Assigned Team Leader uid=7 (Ngụy Trọng Phúc) to Đội Kinh Doanh Sỉ & B2B (id=1)")

    lr4 = c.kw("crm.lost.reason", "search_read", [[["id", "=", 4]]], {"fields": ["id", "name"], "context": {"active_test": False}})
    if lr4 and lr4[0]["name"].endswith(","):
        c.kw("crm.lost.reason", "write", [[4], {"name": "Giá cao / Vượt ngân sách"}])
        print("[4b] Cleaned trailing comma on crm.lost.reason id=4 -> 'Giá cao / Vượt ngân sách'")

    after = snapshot_protected_counts(c)
    print(f"[AFTER PROTECTED COUNTS] {after}")
    assert after == before, f"PROTECTED DATA CHANGED! Before={before}, After={after}"
    print("[SUCCESS] All 5 Part A controlled fixes applied cleanly with 0 impact on protected master/CRM data.")


if __name__ == "__main__":
    main()
