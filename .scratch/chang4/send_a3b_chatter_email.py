import json
import os
import urllib.request

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ENV_PATH = os.path.join(ROOT, ".env")
TARGET_EMAIL = "lyd067617@gmail.com"
LEAD_ID = 50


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
            headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"},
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

    existing = odoo.execute_kw(
        "res.partner",
        "search_read",
        [[("email", "=", TARGET_EMAIL), ("active", "in", [True, False])]],
        {"fields": ["id", "active"]},
    )
    if existing:
        pid = existing[0]["id"]
        if not existing[0]["active"]:
            odoo.execute_kw("res.partner", "write", [[pid], {"active": True}])
    else:
        pid = odoo.execute_kw(
            "res.partner",
            "create",
            [{"name": "Khách hàng thử nghiệm Email (Thành viên Nhóm 06)", "email": TARGET_EMAIL, "active": True}],
        )

    msg_id = None
    try:
        msg_id = odoo.execute_kw(
            "crm.lead",
            "message_post",
            [[LEAD_ID]],
            {
                "subject": "[Trầm Hương Thanh Hằng] Tư vấn tượng Phật gỗ trầm để bàn làm việc ([CH-043])",
                "body": (
                    "<p>Kính chào Quý khách,<br/>"
                    "Trầm Hương Thanh Hằng xin gửi thông tin tư vấn mẫu Tượng Phật gỗ trầm để bàn làm việc "
                    "và báo giá ưu đãi. Quý khách vui lòng bấm <b>Reply (Trả lời)</b> trực tiếp email này "
                    "để xác nhận lịch xem mẫu tại 64 Cộng Hòa hoặc trao đổi thêm nhu cầu ạ.</p>"
                ),
                "message_type": "comment",
                "subtype_xmlid": "mail.mt_comment",
                "partner_ids": [pid],
                "notify_author": False,
                "email_add_signature": True,
            },
        )
        print(f"[A3b] Posted message id={msg_id} on crm.lead id={LEAD_ID}")

        mails = odoo.execute_kw(
            "mail.mail",
            "search_read",
            [[("mail_message_id", "=", msg_id)]],
            {"fields": ["id", "state", "failure_reason"]},
        )
        outgoing_ids = [m["id"] for m in mails if m["state"] == "outgoing"]
        if outgoing_ids:
            odoo.execute_kw("mail.mail", "send", [outgoing_ids])
            print(f"[A3b] Triggered immediate send for mail.mail ids={outgoing_ids}")

        notifs = odoo.execute_kw(
            "mail.notification",
            "search_read",
            [[("mail_message_id", "=", msg_id)]],
            {"fields": ["id", "notification_status", "failure_reason", "res_partner_id"]},
        )
        print("[A3b] Notifications:", notifs)
        if not any(n.get("notification_status") == "sent" for n in notifs):
            raise RuntimeError(f"Expected notification_status='sent', got: {notifs}")
    finally:
        odoo.execute_kw("res.partner", "write", [[pid], {"active": False}])
        print(f"[A3b] Archived temp partner id={pid} to preserve A4a/A8c")


if __name__ == "__main__":
    main()
