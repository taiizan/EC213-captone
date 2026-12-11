import json
import os
import urllib.request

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


class OdooJsonRpc:
    def __init__(self, url, db, uid, key):
        self.url = url.rstrip("/") + "/jsonrpc"
        self.db = db
        self.uid = uid
        self.key = key
        self._id = 0

    def execute_kw(self, model, method, args, kwargs=None):
        self._id += 1
        payload = {
            "jsonrpc": "2.0",
            "method": "call",
            "id": self._id,
            "params": {
                "service": "object",
                "method": "execute_kw",
                "args": [self.db, self.uid, self.key, model, method, args, kwargs or {}],
            },
        }
        req = urllib.request.Request(
            self.url,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "User-Agent": "Mozilla/5.0",
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        if "error" in data:
            raise RuntimeError(f"Odoo JSON-RPC error on {model}.{method}: {data['error']}")
        return data.get("result")


def main():
    env = load_env(ENV_PATH)
    db = env["ODOO_DB"]
    key = env["ODOO_API_KEY"]
    base_url = env.get("ODOO_PUBLIC_URL") or "https://odoo.tramhuongthanhhang.me"
    odoo = OdooJsonRpc(base_url, db, 2, key)

    # 1. A1c: Archive empty departments (employee_ids = False)
    empty_depts = odoo.execute_kw(
        "hr.department",
        "search_read",
        [[("active", "=", True), ("member_ids", "=", False)]],
        {"fields": ["id", "name"]},
    )
    if empty_depts:
        ids_to_archive = [d["id"] for d in empty_depts]
        odoo.execute_kw("hr.department", "write", [ids_to_archive, {"active": False}])
        print(f"[A1c] Archived empty departments: {[(d['id'], d['name']) for d in empty_depts]}")
    else:
        print("[A1c] No empty active departments found (already clean)")

    # 2. A2b: Synchronize vi_VN translation of 5 crm.stage records to custom names
    stage_names = {
        1: "Mới tiếp nhận",
        2: "Đang tư vấn",
        3: "Đã gửi báo giá",
        5: "Thương lượng",
        4: "Chốt đơn",
    }
    for sid, sname in stage_names.items():
        odoo.execute_kw("crm.stage", "write", [[sid], {"name": sname}], {"context": {"lang": "en_US"}})
        odoo.execute_kw("crm.stage", "write", [[sid], {"name": sname}], {"context": {"lang": "vi_VN"}})
    print(f"[A2b] Synchronized en_US & vi_VN names for {len(stage_names)} stages")

    # 3. A4a: Normalize bare @example.com emails -> @thanhhang.example.com (checking collisions)
    uit_users = odoo.execute_kw(
        "res.users",
        "search_read",
        [[("share", "=", False)]],
        {"fields": ["partner_id"]},
    )
    excluded_pids = {u["partner_id"][0] for u in uit_users if u.get("partner_id")} | {1}

    all_active_partners = odoo.execute_kw(
        "res.partner",
        "search_read",
        [[("active", "=", True), ("email", "!=", False)]],
        {"fields": ["id", "name", "email"]},
    )
    used_emails = {(p["email"] or "").strip().lower() for p in all_active_partners}

    partner_updates = 0
    for p in all_active_partners:
        if p["id"] in excluded_pids:
            continue
        em = (p["email"] or "").strip()
        if em.lower().endswith("@example.com"):
            local = em.split("@", 1)[0]
            new_em = f"{local}@thanhhang.example.com"
            if new_em.lower() in used_emails:
                raise RuntimeError(f"Email collision detected: {new_em} already exists!")
            used_emails.add(new_em.lower())
            odoo.execute_kw("res.partner", "write", [[p["id"]], {"email": new_em}])
            partner_updates += 1
    print(f"[A4a] Normalized {partner_updates} res.partner emails -> @thanhhang.example.com")

    leads_bare = odoo.execute_kw(
        "crm.lead",
        "search_read",
        [["|", ("active", "=", True), ("active", "=", False), ("email_from", "ilike", "@example.com")]],
        {"fields": ["id", "email_from"]},
    )
    lead_updates = 0
    for l in leads_bare:
        em = (l.get("email_from") or "").strip()
        if em.lower().endswith("@example.com"):
            local = em.split("@", 1)[0]
            new_em = f"{local}@thanhhang.example.com"
            odoo.execute_kw("crm.lead", "write", [[l["id"]], {"email_from": new_em}])
            lead_updates += 1
    print(f"[A4a] Normalized {lead_updates} crm.lead.email_from -> @thanhhang.example.com")

    # 4. A7f / B5.4: Update ir.actions.server id=479 webhook_field_ids
    lead_model_id = odoo.execute_kw("ir.model", "search", [[("model", "=", "crm.lead")]])[0]
    wanted_fields = [
        "name",
        "partner_id",
        "expected_revenue",
        "create_uid",
        "partner_name",
        "contact_name",
    ]
    field_ids = odoo.execute_kw(
        "ir.model.fields",
        "search",
        [[("model_id", "=", lead_model_id), ("name", "in", wanted_fields)]],
    )
    odoo.execute_kw("ir.actions.server", "write", [[479], {"webhook_field_ids": [(6, 0, field_ids)]}])
    print(f"[A7f/B5.4] Updated ir.actions.server id=479 webhook_field_ids -> {wanted_fields}")


if __name__ == "__main__":
    main()
