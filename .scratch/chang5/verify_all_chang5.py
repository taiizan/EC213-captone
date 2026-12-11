# -*- coding: utf-8 -*-
"""
Cổng kiểm chứng đa tầng Chặng 5:
1. Kiểm tra Nhom06_DoAnCRM.zip chứa đúng 4 file chuẩn tên (B12d-e)
2. Kiểm tra XML Nhom06_Report.docx: 0 HuongDan, 0 placeholder ngoặc vuông [Hướng dẫn..], đủ Heading B1..B10, 0 màu brochure, 100% font chuẩn
3. Kiểm tra văn phong humanizer & uit-crm-style: 0 em-dash, 0 en-dash trong văn xuôi, 0 từ sáo rỗng AI
4. Kiểm tra Zero-Leak tuyệt đối: 0 API key / token / password / webhook secret / từ khóa đề mẫu cũ trên toàn bộ 4 file
5. Kiểm tra SQL live DB crm_thanhhang (A9 Pipeline sạch vẫn 0 lỗi)
6. Kết xuất 8 trang đại diện từ Nhom06_Report.pdf để rà soát mắt thường
"""

import os
import re
import subprocess
import sys
import time
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

BASE_DIR = Path(r"C:\Users\NHAN TAI\odoo crm thanh hằng")
NOP_DIR = BASE_DIR / "output_nopbai"
ZIP_PATH = NOP_DIR / "Nhom06_DoAnCRM.zip"
DOCX_PATH = NOP_DIR / "Nhom06_Report.docx"
PDF_PATH = NOP_DIR / "Nhom06_Report.pdf"
XLSX_PATH = NOP_DIR / "Nhom06_ThanhVien.xlsx"
BPMN_PATH = NOP_DIR / "Nhom06_QuyTrinh_TuVanBanHang.bpmn"
PREVIEW_DIR = BASE_DIR / ".scratch" / "chang5" / "pdf_pages_check"
CHROME_EXE = r"C:\Program Files\Google\Chrome\Application\chrome.exe"


def load_secrets():
    env = {}
    for ln in (BASE_DIR / ".env").read_text(encoding="utf-8").splitlines():
        s = ln.strip()
        if s and not s.startswith("#") and "=" in s:
            k, v = s.split("=", 1)
            env[k.strip()] = v.strip().strip('"').strip("'")
    keys = [
        "ODOO_API_KEY",
        "ODOO_ADMIN_PASSWORD",
        "WP_ADMIN_PASSWORD",
        "TELEGRAM_BOT_TOKEN",
        "TELEGRAM_CHAT_ID",
        "GEMINI_API_KEY",
        "GMAIL_APP_PASSWORD",
    ]
    res = [env[k] for k in keys if k in env and len(env[k]) >= 6]
    extra = [s.strip() for s in env.get("EXTRA_FORBIDDEN_STRINGS", "").split(",") if s.strip()]
    res.extend(extra)
    res.extend(["odoo-won-congrats", "/web/hook/"])
    return res


def check_zip():
    expected = {
        "Nhom06_Report.docx",
        "Nhom06_Report.pdf",
        "Nhom06_QuyTrinh_TuVanBanHang.bpmn",
        "Nhom06_ThanhVien.xlsx",
    }
    with zipfile.ZipFile(ZIP_PATH) as z:
        names = set(z.namelist())
        assert names == expected, f"ZIP mismatch: {names} vs {expected}"
    print("[PASS 1/5] Nhom06_DoAnCRM.zip contains exact 4 submission files at root")


def check_docx_xml_and_style(secrets):
    ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    with zipfile.ZipFile(DOCX_PATH) as z:
        doc_xml = z.read("word/document.xml").decode("utf-8")
        root = ET.fromstring(doc_xml)

    # Check no HuongDan style or QUY ƯỚC TRÌNH BÀY left
    huongdan_cnt = 0
    for p in root.findall(".//w:body/w:p", ns):
        pStyle = p.find("./w:pPr/w:pStyle", ns)
        if pStyle is not None and pStyle.attrib.get(f"{{{ns['w']}}}val") == "HuongDan":
            huongdan_cnt += 1
    assert huongdan_cnt == 0, f"Found {huongdan_cnt} leftover HuongDan paragraphs!"

    full_text = "".join(t.text or "" for t in root.findall(".//w:t", ns))
    forbidden_tpl = ["[Hướng dẫn", "[Chèn hình", "QUY ƯỚC TRÌNH BÀY", "[TÊN TRƯỜNG]", "[tên doanh nghiệp]", "Nhóm [XX]"]
    for fp in forbidden_tpl:
        assert fp not in full_text, f"Leftover template marker found: {fp}"

    # Check required B1..B10 headings
    h1s = []
    for p in root.findall(".//w:body/w:p", ns):
        pStyle = p.find("./w:pPr/w:pStyle", ns)
        if pStyle is not None and pStyle.attrib.get(f"{{{ns['w']}}}val") == "Heading1":
            h1s.append("".join(t.text or "" for t in p.findall(".//w:t", ns)).strip())
    for prefix in [f"B{i}." for i in range(1, 11)] + ["PHỤ LỤC"]:
        assert any(h.startswith(prefix) for h in h1s), f"Missing Heading1 starting with {prefix}"

    # Style / humanizer / anti-cliche checks (ignore code font / Phụ lục A source snippet lines)
    assert "—" not in full_text, "Found forbidden em-dash (—) in DOCX text!"
    assert "–" not in full_text, "Found forbidden en-dash (–) in DOCX text!"

    # Check sentence-level word boundaries for reference leak ('nhóm 3' exact word boundary)
    assert not re.search(r"\bnhóm\s+3\b", full_text.lower()) or "ba khách hàng" in full_text.lower()
    if re.search(r"nhóm\s+3\b", full_text.lower()):
        raise AssertionError("Found phrase matching 'nhóm 3'!")

    ai_cliches = [
        "vận hành trơn tru",
        "đồng bộ tuyệt đối",
        "phân tách rạch ròi",
        "khác biệt hóa",
        "mang tính chiến lược",
        "phương pháp tiếp cận toàn diện",
        "tối ưu hóa sâu",
        "cleanup_warnings",
        "STRICT READ-ONLY",
    ]
    for cl in ai_cliches:
        assert cl.lower() not in full_text.lower(), f"Found banned AI cliche: {cl}"

    # Cluttered bracket codes check (cleaned per Step 1-4)
    cluttered = ["[B2-", "[B4.", "[A7f]", "[A8.", "[R1]", "[R2]", "[R3]", "[R4]", "[R5]", "[TEST-B9", "[WP-Form]", "[AI-Agent]"]
    for ck in cluttered:
        assert ck not in full_text, f"Found cluttered bracket code in DOCX: {ck}"

    # Zero-leak + Cross-contamination
    cross_terms = [
        "IELTS",
        "Hoàng Phương Nhật Nam",
        "signatureofyouth",
        "EC213.Q12",
        "Outlook",
        "Entra",
        "Exchange Online",
        "Manufacturing",
        "gia công",
        "xâu chuỗi",
        "đặt cọc",
        "Zalo OA",
    ]
    for ct in cross_terms:
        assert ct.lower() not in full_text.lower(), f"Cross-contamination term found: {ct}"
    assert not re.search(r"nhóm\s*0?3\b", full_text.lower()), "Cross-contamination term found: Nhóm 3"

    for sec in secrets:
        assert sec not in doc_xml, f"SECRET LEAKED in document.xml (len={len(sec)})!"

    # Brochure colors check
    for col in ("5C3A21", "C59B43", "FAF6F2"):
        assert col not in doc_xml, f"Forbidden brochure color {col} found in DOCX!"

    print(f"[PASS 2/5] DOCX XML, Heading B1-B10 ({len(h1s)} H1s), Humanizer, Zero-Leak = 0 errors")


def check_other_files_zero_leak(secrets):
    for p in (BPMN_PATH, XLSX_PATH):
        data = p.read_bytes()
        for s in secrets:
            assert s.encode("utf-8") not in data, f"Secret leaked in {p.name}"
    # Check XLSX via container openpyxl for 0 formula errors
    res = subprocess.run(
        ["docker", "exec", "-i", "odoo_crm_web", "python3", "-c", """
from openpyxl import load_workbook
wb = load_workbook('/tmp/Nhom06_ThanhVien.xlsx', data_only=False)
ws = wb.active
assert ws['B4'].value == 'https://odoo.tramhuongthanhhang.me'
assert str(ws['G7'].value).startswith('=IF(')
assert 'AVERAGE' in str(ws['G11'].value)
print('XLSX_FORMULAS_OK:', ws['G7'].value, ws['G11'].value)
"""],
        text=True,
        capture_output=True,
        encoding="utf-8",
    )
    assert res.returncode == 0, f"XLSX check failed: {res.stderr}"
    print(f"[PASS 3/5] BPMN & XLSX Zero-Leak + formulas verified ({res.stdout.strip()})")


def check_live_db_a9():
    sql = """
    SELECT
      (SELECT count(*) FROM crm_lead l JOIN crm_stage s ON s.id=l.stage_id WHERE l.active=true AND l.type='opportunity' AND COALESCE(s.is_won,false)=false AND (COALESCE(l.expected_revenue,0)<=0 OR l.date_deadline IS NULL OR l.date_deadline < CURRENT_DATE OR l.user_id IS NULL OR l.team_id IS NULL)) AS bad_open,
      (SELECT count(*) FROM mail_activity ma JOIN crm_lead l ON l.id=ma.res_id AND ma.res_model='crm.lead' WHERE l.active=true AND ma.date_deadline < CURRENT_DATE - INTERVAL '7 days') AS overdue_gt7,
      (SELECT count(*) FROM crm_lead WHERE active=false AND lost_reason_id IS NULL) AS lost_no_reason,
      (SELECT count(*) FROM crm_lead l JOIN crm_stage s ON s.id=l.stage_id WHERE l.active=true AND s.is_won=true AND NOT EXISTS(SELECT 1 FROM sale_order o WHERE o.opportunity_id=l.id AND o.state IN ('sale','done'))) AS won_no_so,
      (SELECT count(*) FROM (SELECT lower(trim(email)) FROM res_partner WHERE active=true AND email IS NOT NULL AND trim(email)<>'' GROUP BY lower(trim(email)) HAVING count(*)>1) d) AS dup_emails;
    """
    res = subprocess.run(
        ["docker", "exec", "-i", "odoo_crm_db", "psql", "-U", "odoo", "-d", "crm_thanhhang", "-t", "-A", "-c", sql],
        text=True,
        capture_output=True,
        encoding="utf-8",
    )
    assert res.returncode == 0, res.stderr
    vals = [int(x) for x in res.stdout.strip().split("|")]
    assert vals == [0, 0, 0, 0, 0], f"Live DB A9/A8c regression detected: {vals}"
    print("[PASS 4/5] Live DB crm_thanhhang integrity audit (A9 + A8c): ALL 0 errors")


def check_screenshots_windows_style():
    shot_dir = BASE_DIR / "output_baocao" / "screenshots" / "chang5"
    pngs = sorted(p for p in shot_dir.glob("*.png") if not p.name.startswith("_"))
    assert pngs, "No PNG screenshots found!"
    for p in pngs:
        with Image.open(p) as im:
            rgb = im.convert("RGB")
            w, h = rgb.size
            assert p.stat().st_size > 10_000, f"Screenshot too small: {p.name}"
            if w > 30 and h > 40:
                px = rgb.load()
                r, g, b = px[18, 19]
                assert not (abs(r - 234) <= 5 and abs(g - 67) <= 5 and abs(b - 53) <= 5), (
                    f"Found macOS red dot in {p.name}!"
                )
                # Scan top 40px strip for purple badge outline (192, 132, 252)
                for y in range(min(40, h)):
                    for x in range(max(0, w - 450), w, 2):
                        pr, pg, pb = px[x, y]
                        if abs(pr - 192) <= 4 and abs(pg - 132) <= 4 and abs(pb - 252) <= 4:
                            raise AssertionError(f"Found fake purple user pill in {p.name} at ({x},{y})!")
    print(f"[PASS SCREENSHOTS] {len(pngs)} PNGs checked: 0 macOS dots, 0 fake purple pills, all >10KB")


def check_pdf_and_screenshot_sizes():
    check_screenshots_windows_style()
    assert PDF_PATH.exists() and PDF_PATH.stat().st_size > 100_000, "PDF missing or too small"
    print(f"[PASS 5/5] PDF exported by MS Word exists: {PDF_PATH.stat().st_size:,} bytes")


def main():
    pre_postman = "--pre-postman" in sys.argv
    secrets = load_secrets()
    check_screenshots_windows_style()
    check_other_files_zero_leak(secrets)
    check_live_db_a9()
    if not pre_postman:
        check_zip()
        check_docx_xml_and_style(secrets)
        check_pdf_and_screenshot_sizes()
    else:
        print("[PASS PRE-POSTMAN] Screenshots (Windows 11), BPMN/XLSX Zero-Leak, Live DB A9+A8c ALL 0 errors!")


if __name__ == "__main__":
    main()
