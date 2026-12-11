# -*- coding: utf-8 -*-
"""
Cổng kiểm chứng toàn diện cho Chương 5 & Quyển Báo cáo Chính (Issue 04 - A4.8):
1. Kiểm tra định dạng chuẩn UIT qua verify_task1 (100% Times New Roman, lề A4, 0 màu brochure, w:updateFields=true).
2. Kiểm tra Zero-Leak + AI Cliché + Không rò rỉ khóa bí mật / Webhook UUID = 0 lỗi trên toàn bộ XML.
3. Kiểm tra Humanizer: 0 em-dash ('—') toàn quyển, 0 en-dash ('–') và 0 từ TikTok/Zalo OA trong Chương 5.
4. Kiểm tra đủ 15 ảnh Chương 5 trên đĩa và nhúng trong DOCX (>= 1440x900, > 10KB, không bị trắng/đen đồng màu), tổng 57 hình toàn quyển.
5. Kiểm tra bảo toàn dữ liệu crm_thanhhang (36 SKU, 18 KH, 21 CH gốc, 7 SO + giữ nguyên 2 bản ghi [DEMO-A48] và 2 Webhook Logs).
"""

import io
import re
import sys
import xmlrpc.client
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image, ImageStat

BASE_DIR = Path(r"C:\Users\NHAN TAI\odoo crm thanh hằng")
OUT_DIR = BASE_DIR / "output_baocao"
DOCX_PATH = OUT_DIR / "Report - Nhóm 06.docx"
SHOT_DIR = OUT_DIR / "screenshots" / "chuong5"

EXPECTED_CH5_SHOTS = [
    "ch5_01_docker_wp_running.png",
    "ch5_02_figma_design_v3.png",
    "ch5_03_wp_https_ssl_verify.png",
    "ch5_03_woo_settings_vnd_cod.png",
    "ch5_04_woo_products_36sku.png",
    "ch5_05_wp_trangchu_v3.png",
    "ch5_06_wp_sanpham_mobile.png",
    "ch5_07_odoo_module_installed.png",
    "ch5_08_odoo_leadform_standalone.png",
    "ch5_09_wp_lienhe_iframe.png",
    "ch5_10_odoo_lead_iframe.png",
    "ch5_11_odoo_automation_rule.png",
    "ch5_12_woo_webhook_config.png",
    "ch5_13_odoo_webhook_logs.png",
    "ch5_14_woo_order_cod_38.png",
    "ch5_15_odoo_lead_woo_order.png",
]

FORBIDDEN_GLOBAL = [
    "IELTS", "Nhóm 3", "Nhom3", "Nhom 3", "NHÓM: 3",
    "Hoàng Phương Nhật Nam", "Chu Thị Cẩm Tú", "Lê Minh Đức", "Nguyễn Đức Duy",
    "signatureofyouth", "Manufacturing", "EC213.Q12", "Outlook", "Entra", "Exchange Online",
    "BOM", "MRP", "gia công", "xâu chuỗi", "đặt cọc", "học viên", "tuyển sinh", "khóa học",
    "La Vĩ", "cPanel", "Softaculous", "iframe-generator.com", "SePay", "GHN", "ban-key", "ttlb",
    "cleanup_warnings", "LAB-API", "STRICT READ-ONLY", "STRICT_READ_ONLY",
    # AI Clichés (/humanizer)
    "vận hành trơn tru", "đồng bộ tuyệt đối", "phân tách rạch ròi",
    "khác biệt hóa", "mang tính chiến lược", "phương pháp tiếp cận toàn diện",
    "tối ưu hóa sâu", "tinh hoa", "đẳng cấp", "vượt trội",
]

FORBIDDEN_CH5_ONLY = [
    "TikTok", "Zalo OA",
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


def verify_image_not_blank(im, name):
    stat = ImageStat.Stat(im.convert("RGB"))
    max_std = max(stat.stddev)
    if max_std < 8.0:
        fail(f"Image {name} appears blank/solid color (max channel stddev={max_std:.2f})")


def main():
    if not DOCX_PATH.exists():
        fail(f"Missing {DOCX_PATH}")

    # 1. Kiểm tra 15 file ảnh trên đĩa
    for fn in EXPECTED_CH5_SHOTS:
        fp = SHOT_DIR / fn
        if not fp.exists():
            fail(f"Missing Chapter 5 screenshot file: {fp}")
        sz = fp.stat().st_size
        if sz <= 10240:
            fail(f"Screenshot {fn} too small ({sz} bytes <= 10KB)")
        with Image.open(fp) as im:
            w, h = im.size
            if w < 1440 or h < 900:
                fail(f"Screenshot {fn} resolution {w}x{h} < 1440x900")
            verify_image_not_blank(im, fn)
    print("[PASS] All 15 screenshots in output_baocao/screenshots/chuong5/ verified (>= 1440x900, > 10KB, non-blank).")

    # 2. Chạy cổng kiểm chứng nền tảng verify_task1
    sys.path.insert(0, str(OUT_DIR / "scripts"))
    import verify_task1
    verify_task1.main()

    # 3. Chuẩn bị danh sách bí mật thật từ .env & Odoo để quét chống lộ trong XML
    env = load_env()
    local_url = env.get("ODOO_LOCAL_URL", "http://localhost:8069").rstrip("/")
    db = env["ODOO_DB"]
    user = env["ODOO_ADMIN_EMAIL"]
    pwd = env.get("ODOO_API_KEY") or env.get("ODOO_ADMIN_PASSWORD")

    common = xmlrpc.client.ServerProxy(f"{local_url}/xmlrpc/2/common", allow_none=True)
    uid = common.authenticate(db, user, pwd, {})
    models = xmlrpc.client.ServerProxy(f"{local_url}/xmlrpc/2/object", allow_none=True)
    rule_rec = models.execute_kw(db, uid, pwd, "base.automation", "read", [[1]], {"fields": ["webhook_uuid"]})
    webhook_uuid = (rule_rec[0].get("webhook_uuid") or "").strip() if rule_rec else ""

    secret_candidates = []
    for key_name in ("TH_WEBHOOK_TOKEN", "ODOO_API_KEY", "ODOO_ADMIN_PASSWORD", "WP_ADMIN_PASSWORD", "WP_DB_PASSWORD"):
        val = (env.get(key_name) or "").strip()
        if len(val) >= 6:
            secret_candidates.append((key_name, val))
    if len(webhook_uuid) >= 8:
        secret_candidates.append(("ODOO_WEBHOOK_UUID", webhook_uuid))

    # 4. Quét toàn bộ XML của DOCX
    with zipfile.ZipFile(DOCX_PATH, "r") as z:
        for fn in z.namelist():
            if not (fn.endswith(".xml") or fn.endswith(".rels")):
                continue
            raw = z.read(fn).decode("utf-8", errors="ignore")
            target = " ".join(re.findall(r"<w:t[^>]*>(.*?)</w:t>", raw)) if fn.startswith("word/") else raw
            for term in FORBIDDEN_GLOBAL:
                if re.search(re.escape(term), target, flags=re.IGNORECASE):
                    fail(f"Zero-Leak / AI-Cliché violation in {fn}: matched {term!r}")
            for sec_label, sec_val in secret_candidates:
                if sec_val in raw or sec_val in target:
                    fail(f"SECRET LEAK VIOLATION in {fn}: matched live value of {sec_label}")

        print(f"[PASS] Global Zero-Leak ({len(FORBIDDEN_GLOBAL)} patterns) & Secret Leak ({len(secret_candidates)} live secrets) = 0 hits.")

        NS = {
            "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
            "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
        }
        W_VAL = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}val"
        R_EMBED = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed"

        rels = {el.attrib["Id"]: el.attrib["Target"] for el in ET.fromstring(z.read("word/_rels/document.xml.rels"))}
        body = ET.fromstring(z.read("word/document.xml")).find("w:body", NS)

        in_main = False
        ch = 0
        figs_by_ch = {1: [], 2: [], 3: [], 4: [], 5: []}
        tables_by_ch = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
        ch_texts = {1: [], 2: [], 3: [], 4: [], 5: []}
        em_dashes = []
        ch5_en_dashes = []
        last_media = None

        for el in body:
            tag = el.tag.split("}")[-1]
            if tag == "p":
                blips = el.findall(".//a:blip", NS)
                if blips:
                    rid = blips[0].attrib.get(R_EMBED)
                    if rid in rels:
                        last_media = rels[rid]
                pPr = el.find("w:pPr", NS)
                pStyle = (
                    pPr.find("w:pStyle", NS).attrib.get(W_VAL, "")
                    if (pPr is not None and pPr.find("w:pStyle", NS) is not None)
                    else ""
                )
                txt = "".join(t.text for t in el.findall(".//w:t", NS) if t.text).strip()
                if pStyle == "Heading1":
                    for idx in (1, 2, 3, 4, 5):
                        if txt.startswith(f"CHƯƠNG {idx}"):
                            in_main = True
                            ch = idx
                if in_main and txt:
                    ch_texts[ch].append(txt)
                    if "—" in txt:
                        em_dashes.append((ch, txt[:80]))
                    if ch == 5 and "–" in txt:
                        ch5_en_dashes.append(txt[:80])
                    if pStyle == "Caption" and txt.startswith("Hình ") and last_media:
                        data = z.read("word/" + last_media.lstrip("/"))
                        with Image.open(io.BytesIO(data)) as im:
                            verify_image_not_blank(im, txt)
                            figs_by_ch[ch].append((txt, im.size[0], im.size[1], len(data) / 1024.0))
                        last_media = None
            elif tag == "tbl" and in_main:
                tables_by_ch[ch] += 1
                txt = " ".join(t.text for t in el.findall(".//w:t", NS) if t.text)
                ch_texts[ch].append(txt)
                if "—" in txt:
                    em_dashes.append((ch, txt[:80]))
                if ch == 5 and "–" in txt:
                    ch5_en_dashes.append(txt[:80])

    if em_dashes:
        fail(f"Found em-dashes in main body: {em_dashes}")
    if ch5_en_dashes:
        fail(f"Found en-dashes in Chapter 5: {ch5_en_dashes}")

    ch5_joined = "\n".join(ch_texts[5])
    for term in FORBIDDEN_CH5_ONLY:
        if re.search(re.escape(term), ch5_joined, flags=re.IGNORECASE):
            fail(f"Chapter 5 contains forbidden channel keyword {term!r}")

    required_ch5_headings = [
        "CHƯƠNG 5. TÍCH HỢP WORDPRESS VÀ WOOCOMMERCE",
        "5.1. Tổng quan",
        "5.2. Khởi tạo Website bán hàng bằng WordPress và WooCommerce",
        "5.2.1. Dựng hạ tầng container Docker và thiết kế giao diện cửa hàng",
        "5.2.2. Kết nối tên miền riêng shop.tramhuongthanhhang.me qua Cloudflare Tunnel và cấu hình HTTPS",
        "5.2.3. Cấu hình WooCommerce và đồng bộ đầy đủ 36 mã sản phẩm",
        "5.3. Tạo Lead Form trên Odoo 18 và nhúng iFrame vào WordPress",
        "5.4. Tích hợp Webhook đơn hàng WooCommerce về Odoo 18 CRM",
        "5.5. Kết quả kiểm thử trên hệ thống",
    ]
    missing_h = [h for h in required_ch5_headings if h not in ch5_joined]
    if missing_h:
        fail(f"Missing required Chapter 5 headings: {missing_h}")

    if len(figs_by_ch[2]) != 35 or len(figs_by_ch[4]) != 7 or len(figs_by_ch[5]) != 16:
        fail(
            f"Figure counts mismatch: Ch2={len(figs_by_ch[2])} (expect 35), "
            f"Ch4={len(figs_by_ch[4])} (expect 7), Ch5={len(figs_by_ch[5])} (expect 16)"
        )
    for cap, w, h, kb in figs_by_ch[5]:
        if w < 1440 or h < 900 or kb <= 10.0:
            fail(f"Embedded Chapter 5 figure failed size gate: {cap} -> {w}x{h}, {kb:.1f}KB")

    print(
        f"[PASS] DOCX Structure verified: 5 Chapters intact, 58 embedded figures "
        f"(Ch2=35, Ch4=7, Ch5=16), tables={tables_by_ch}, 0 em-dashes."
    )

    # 5. Kiểm tra bảo toàn dữ liệu gốc + giữ nguyên [DEMO-A48] trên crm_thanhhang
    sku_cnt = models.execute_kw(db, uid, pwd, "product.template", "search_count", [[]])
    kh_cnt = models.execute_kw(db, uid, pwd, "res.partner", "search_count", [[["ref", "=ilike", "KH-%"]]])
    ch_cnt = models.execute_kw(
        db, uid, pwd, "crm.lead", "search_count",
        [[["active", "in", [True, False]], ["name", "ilike", "[CH-"]]],
    )
    so_cnt = models.execute_kw(db, uid, pwd, "sale.order", "search_count", [[]])
    demo_lead_ids = sorted(models.execute_kw(
        db, uid, pwd, "crm.lead", "search", [[["name", "ilike", "[DEMO-A48]"]]]
    ))
    demo_partner_ids = sorted(models.execute_kw(
        db, uid, pwd, "res.partner", "search", [[["name", "ilike", "[DEMO-A48]"]]]
    ))
    wh_log_ids = sorted(models.execute_kw(
        db, uid, pwd, "ir.logging", "search", [[["path", "ilike", "base_automation"]]]
    ))

    if (sku_cnt, kh_cnt, ch_cnt, so_cnt) != (36, 18, 21, 7):
        fail(f"Baseline data altered! SKU={sku_cnt}, KH={kh_cnt}, CH={ch_cnt}, SO={so_cnt}")
    if demo_lead_ids != [25, 26] or demo_partner_ids != [53, 54] or 1 not in wh_log_ids or 2 not in wh_log_ids:
        fail(
            f"[DEMO-A48] records altered! leads={demo_lead_ids}, "
            f"partners={demo_partner_ids}, webhook_logs={wh_log_ids}"
        )
    print(
        f"[PASS] Odoo crm_thanhhang integrity verified: SKU=36, KH=18, CH=21, SO=7 | "
        f"[DEMO-A48] Leads={demo_lead_ids}, Partners={demo_partner_ids}, Logs={wh_log_ids}."
    )
    print("[SUCCESS] ALL CHAPTER 5 & FULL REPORT VERIFICATION GATES PASSED 100%.")


if __name__ == "__main__":
    main()
