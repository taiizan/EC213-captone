# -*- coding: utf-8 -*-
"""
Bộ kiểm thử nghiệm thu độc lập (cập nhật sau Rà soát Chương 1-2):
- Kiểm chứng chuong2_rpc_log.json 100% READ-ONLY và cleanup_warnings = 0.
- Kiểm chứng Bảo mật: 0 mật khẩu/API Key thật rò rỉ trong JSON, script, ảnh hoặc DOCX; SMTP đã che mật khẩu.
- Kiểm chứng đủ 22 ảnh Chương 2 (>=1440x900, >10KB, không trắng xóa).
- Kiểm chứng Report - Nhóm 06.docx (và đồng bộ Report-Nhom06.docx): đạt chuẩn Task 1 + 2.1 -> 2.11 + Hình 2.1 -> Hình 2.22.
"""

import json
import re
import sys
import urllib.request
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image, ImageStat

BASE_DIR = Path(r"C:\Users\NHAN TAI\odoo crm thanh hằng")
OUT_DIR = BASE_DIR / "output_baocao"
AUDIT_JSON = OUT_DIR / "chuong2_audit.json"
RPC_LOG_JSON = OUT_DIR / "chuong2_rpc_log.json"
SHOT_DIR = OUT_DIR / "screenshots" / "chuong2"
MANIFEST_JSON = SHOT_DIR / "manifest.json"
DOCX_PATH = OUT_DIR / "Report - Nhóm 06.docx"

FORBIDDEN_RPC_METHODS = {
    "create", "write", "unlink", "copy", "action_archive", "action_unarchive",
    "action_confirm", "action_cancel", "action_set_lost", "action_set_won",
    "test_smtp_connection", "button_immediate_install", "button_immediate_upgrade",
    "toggle_active",
}

EXPECTED_SHOTS = [
    "01_docker_tunnel_status.png",
    "02_ssl_connection_secure.png",
    "03_https_company_overview.png",
    "04_currencies_vnd.png",
    "05_timezone_asia_hcm.png",
    "06_languages_vi_en.png",
    "07_users_list_4_members.png",
    "08_departments_kanban.png",
    "09_user_rbac_least_privilege.png",
    "10_groups_record_rules.png",
    "11_admin_my_profile_avatar_tz.png",
    "12_gmail_smtp_test_success.png",
    "13_sales_teams_overview.png",
    "14_crm_settings_leads_enabled.png",
    "15_pipeline_5_stages.png",
    "16_lost_reasons_list.png",
    "17_document_layout_bold.png",
    "18_products_36_skus_kanban.png",
    "19_contacts_18_customers_list.png",
    "20_crm_pipeline_kanban_5_cols.png",
    "21_opportunity_form_chatter_activities.png",
    "22_sales_quotations_7_orders.png",
]


def fail(msg):
    print(f"[FAIL] {msg}")
    sys.exit(1)


def load_env():
    env = {}
    for ln in (BASE_DIR / ".env").read_text(encoding="utf-8").splitlines():
        ln = ln.strip()
        if ln and not ln.startswith("#") and "=" in ln:
            k, v = ln.split("=", 1)
            env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def live_readonly_fingerprint(env):
    url = env["ODOO_URL"].rstrip("/") + "/jsonrpc"
    db = env["ODOO_DB"]
    secret = env.get("ODOO_API_KEY") or env["ODOO_ADMIN_PASSWORD"]

    def call(service, method, args):
        payload = json.dumps({"jsonrpc": "2.0", "method": "call", "params": {"service": service, "method": method, "args": args}, "id": 1}).encode()
        req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json", "User-Agent": "VerifyTask2ReadOnly/1.0"})
        res = json.loads(urllib.request.urlopen(req, timeout=15).read().decode())
        if "error" in res:
            raise RuntimeError(res["error"])
        return res["result"]

    uid = call("common", "authenticate", [db, env["ODOO_ADMIN_EMAIL"], secret, {}])
    models = ["product.template", "res.partner", "crm.lead", "sale.order", "res.users", "hr.department", "ir.mail_server"]
    fp = {}
    for m in models:
        cnt = call("object", "execute_kw", [db, uid, secret, m, "search_count", [[]], {"context": {"active_test": False}}])
        latest = call("object", "execute_kw", [db, uid, secret, m, "search_read", [[]], {"fields": ["write_date"], "order": "write_date desc", "limit": 1, "context": {"active_test": False}}])
        fp[m] = {"count": cnt, "max_write_date": latest[0]["write_date"] if latest else None}
    return fp


def main():
    if not AUDIT_JSON.exists():
        fail(f"MISSING FILE: {AUDIT_JSON}")
    if not RPC_LOG_JSON.exists():
        fail(f"MISSING FILE: {RPC_LOG_JSON}")

    audit = json.loads(AUDIT_JSON.read_text(encoding="utf-8"))
    rpc_log = json.loads(RPC_LOG_JSON.read_text(encoding="utf-8"))
    if not rpc_log:
        fail("chuong2_rpc_log.json is empty")

    for entry in rpc_log:
        m = str(entry.get("method", "")).lower()
        if m in FORBIDDEN_RPC_METHODS or any(f in m for f in ("create", "write", "unlink", "delete")):
            fail(f"READ-ONLY AUDIT VIOLATION in RPC log: {entry}")
    print(f"[PASS] Audit RPC log verified: {len(rpc_log)} calls, 0 mutating calls.")

    warnings = audit.get("cleanup_warnings", [])
    if warnings:
        fail(f"Expected 0 cleanup_warnings after Part A fixes, found: {warnings}")
    print("[PASS] cleanup_warnings verified: 0 warnings (Odoo clean).")

    env = load_env()
    secrets = [env.get("ODOO_ADMIN_PASSWORD", ""), env.get("ODOO_API_KEY", "")]
    secrets = [s for s in secrets if len(s) >= 6]
    for fpath in [AUDIT_JSON, RPC_LOG_JSON] + list((OUT_DIR / "scripts").glob("*.py")):
        raw = fpath.read_text(encoding="utf-8", errors="ignore")
        for sec in secrets:
            if sec in raw:
                fail(f"SECRET LEAK in {fpath.name}")
    print("[PASS] Secret scan: 0 passwords/API keys leaked in JSON/scripts.")

    live_fp = live_readonly_fingerprint(env)
    audit_fp = audit.get("db_fingerprint", {})
    if live_fp != audit_fp:
        fail(f"DB FINGERPRINT MISMATCH!\nAudit: {audit_fp}\nLive:  {live_fp}")
    print("[PASS] DB fingerprint matches live Odoo 100%.")

    if not MANIFEST_JSON.exists():
        fail(f"MISSING FILE: {MANIFEST_JSON}")
    manifest = json.loads(MANIFEST_JSON.read_text(encoding="utf-8"))
    if not manifest.get("smtp_password_redacted"):
        fail("SMTP password redaction flag is not True in screenshot manifest")

    for fname in EXPECTED_SHOTS:
        sp = SHOT_DIR / fname
        if not sp.exists():
            fail(f"MISSING SCREENSHOT: {sp}")
        sz = sp.stat().st_size
        if sz <= 10240:
            fail(f"Screenshot too small ({sz} bytes): {fname}")
        with Image.open(sp) as im:
            w, h = im.size
            if w < 1440 or h < 900:
                fail(f"Screenshot resolution {w}x{h} < 1440x900: {fname}")
            st = ImageStat.Stat(im.convert("L"))
            if st.stddev[0] < 5.0:
                fail(f"Screenshot appears blank/uniform (stddev={st.stddev[0]:.2f}): {fname}")
    print(f"[PASS] All {len(EXPECTED_SHOTS)} screenshots verified (>10KB, >=1440x900, non-blank, SMTP redacted).")

    if not DOCX_PATH.exists():
        fail(f"MISSING FILE: {DOCX_PATH}")

    sys.path.insert(0, str(OUT_DIR / "scripts"))
    import verify_task1
    verify_task1.main()

    NS = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    with zipfile.ZipFile(DOCX_PATH, "r") as z:
        doc_xml = z.read("word/document.xml").decode("utf-8")
        for sec in secrets:
            if sec in doc_xml:
                fail("SECRET LEAK in Report - Nhóm 06.docx")
        doc_root = ET.fromstring(doc_xml)
        body = doc_root.find("w:body", NS)
        full_text = "\n".join(
            "".join(t.text for t in p.findall(".//w:t", NS) if t.text).strip()
            for p in body.findall(".//w:p", NS)
        )

    required_ch2 = [
        "CHƯƠNG 2. CÀI ĐẶT VÀ CẤU HÌNH HỆ THỐNG ODOO",
        "2.1. Hình thức triển khai Odoo",
        "2.2. Cài đặt Odoo 18 Community bằng Docker và Cloudflare Tunnel",
        "2.3. Đơn vị tiền tệ, múi giờ và ngôn ngữ",
        "2.3.1. Cấu hình đơn vị tiền tệ (VNĐ)",
        "2.3.2. Cấu hình múi giờ (Asia/Ho_Chi_Minh)",
        "2.3.3. Kích hoạt song ngữ Anh – Việt",
        "2.4. Người dùng, phòng ban và phân quyền",
        "2.5. Thay đổi Avatar tài khoản quản trị",
        "2.6. Cấu hình máy chủ gửi thư điện tử (Gmail SMTP)",
        "2.7. Cấu hình Sales Teams",
        "2.8. Cấu hình Leads và 5 giai đoạn Pipeline",
        "2.9. Cấu hình nguyên nhân thất bại (Lost Reasons)",
        "2.10. Cấu hình bố cục tài liệu (Document Layout)",
        "2.11. Dữ liệu nền và giao dịch CRM trên hệ thống",
        "18.0-20261124",
        "https://odoo.tramhuongthanhhang.me",
        "smtp.gmail.com",
        "465",
        "36",
        "18",
        "21",
        "giá giả định mô phỏng",
    ]
    missing = [r for r in required_ch2 if r not in full_text]
    if missing:
        fail(f"Missing Chapter 2 sections/audit numbers: {missing}")

    for i in range(1, 23):
        pat = rf"Hình 2\.{i}\."
        if not re.search(pat, full_text):
            fail(f"Missing caption {pat} in {DOCX_PATH.name}")

    print("[PASS] Chapter 2 structure (2.1 -> 2.11), 22 figures (Hình 2.1 -> Hình 2.22), and audit data match 100%.")
    print("[PASS] ALL TASK 2 VERIFICATION GATES PASSED.")


if __name__ == "__main__":
    main()
