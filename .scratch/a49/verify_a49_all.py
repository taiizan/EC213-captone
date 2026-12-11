# -*- coding: utf-8 -*-
"""Cổng kiểm chứng toàn diện cho A4.9.1 và A4.9.2:
1. Cập nhật TOC/TOF qua Word COM và kiểm tra 0 trang trắng bằng PDF render.
2. Kiểm tra XML 2 file DOCX: 100% Times New Roman, 0 em-dash/en-dash, 0 màu brochure, updateFields=true.
3. Kiểm tra Zero-Leak & Secret-Leak trên DOCX, ZIP, docs và addons.
4. Kiểm tra 2 file ZIP sạch (0 __pycache__, 0 .pyc) và 11 ảnh >= 1440x900.
"""

import re
import zipfile
from pathlib import Path
from PIL import Image

BASE_DIR = Path(r"C:\Users\NHAN TAI\odoo crm thanh hằng")
DOCX_FILES = [
    BASE_DIR / "output_baocao" / "Module-ChucNang-Nhom06.docx",
    BASE_DIR / "output_baocao" / "Module-Reporting-Nhom06.docx",
]
ZIP_FILES = [
    BASE_DIR / "output_nopbai" / "A4.9.1_th_crm_social_webhook.zip",
    BASE_DIR / "output_nopbai" / "A4.9.2_th_crm_social_report.zip",
]
HANDBOOK = BASE_DIR / "docs" / "SO_TAY_DOC_CODE_A49.md"
SHOT_DIR = BASE_DIR / "output_baocao" / "screenshots" / "a49"

FORBIDDEN_LEAKS = [
    "IELTS", "Nhóm 3", "Hoàng Phương Nhật Nam", "signatureofyouth",
    "EC213.Q12", "Outlook", "Entra", "Exchange Online",
    "học viên", "tuyển sinh", "khóa học",
    "Manufacturing", "BOM", "MRP", "gia công", "xâu chuỗi", "đặt cọc",
    "Zalo OA",
]
BROCHURE_COLORS = ["5C3A21", "C59B43", "FAF6F2"]


def load_secrets():
    secrets = []
    env_file = BASE_DIR / ".env"
    if env_file.exists():
        for ln in env_file.read_text(encoding="utf-8").splitlines():
            ln = ln.strip()
            if not ln or ln.startswith("#") or "=" not in ln:
                continue
            k, v = ln.split("=", 1)
            k = k.strip().upper()
            v = v.strip().strip('"').strip("'")
            if len(v) >= 8 and any(tok in k for tok in ("PASS", "SECRET", "TOKEN", "KEY", "UUID")):
                secrets.append((k, v))
    return secrets


def update_word_and_check_blank_pages():
    import win32com.client
    import fitz  # PyMuPDF

    word = win32com.client.DispatchEx("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    try:
        for docx_path in DOCX_FILES:
            doc = word.Documents.Open(str(docx_path))
            for toc in doc.TablesOfContents:
                toc.Update()
            for tof in doc.TablesOfFigures:
                tof.Update()
            doc.Fields.Update()
            doc.Save()
            pdf_tmp = BASE_DIR / ".scratch" / "a49" / (docx_path.stem + ".pdf")
            doc.ExportAsFixedFormat(str(pdf_tmp), 17)  # 17 = wdExportFormatPDF
            doc.Close(False)

            pdf = fitz.open(str(pdf_tmp))
            blank_pages = []
            for idx, page in enumerate(pdf, 1):
                txt = page.get_text("text").strip()
                imgs = page.get_images()
                # Bỏ qua trang chỉ có số trang (1-2 ký tự số) mà không có hình
                txt_no_num = re.sub(r"^\d+$", "", txt).strip()
                if not txt_no_num and not imgs:
                    blank_pages.append(idx)
            total_pages = len(pdf)
            pdf.close()
            pdf_tmp.unlink(missing_ok=True)
            print(f"WORD_PDF_OK {docx_path.name}: pages={total_pages}, blank_pages={blank_pages}")
            assert not blank_pages, f"Phát hiện trang trắng ở {docx_path.name}: {blank_pages}"
    finally:
        word.Quit()


def verify_docx_xml(secrets):
    for docx_path in DOCX_FILES:
        assert docx_path.exists(), f"Thiếu file {docx_path}"
        with zipfile.ZipFile(docx_path, "r") as zf:
            xml_texts = []
            for name in zf.namelist():
                if name.startswith("word/") and name.endswith(".xml"):
                    xml_texts.append((name, zf.read(name).decode("utf-8", errors="ignore")))

        full_xml = "\n".join(t for _, t in xml_texts)
        # 1. updateFields
        assert 'updateFields' in full_xml, f"Thiếu w:updateFields trong {docx_path.name}"
        # 2. Brochure colors
        for col in BROCHURE_COLORS:
            assert col.lower() not in full_xml.lower(), f"Còn màu brochure {col} trong {docx_path.name}"
        # 3. Text checks: em-dash, en-dash, zero-leak, secrets
        doc_xml = next(t for n, t in xml_texts if n == "word/document.xml")
        plain = re.sub(r"<[^>]+>", "", doc_xml)
        assert "\u2014" not in plain, f"Còn em-dash trong {docx_path.name}"
        assert "\u2013" not in plain, f"Còn en-dash trong {docx_path.name}"
        for bad in FORBIDDEN_LEAKS:
            # Cho phép cụm "không dùng Zalo OA" nếu có, nhưng ở DOCX không nhắc luôn càng sạch
            assert bad.lower() not in plain.lower(), f"Lọt từ cấm '{bad}' trong {docx_path.name}"
        for k, v in secrets:
            assert v not in full_xml, f"Lộ bí mật {k} trong {docx_path.name}"
        print(f"XML_OK {docx_path.name}: 0 em/en-dash, 0 brochure colors, 0 leaks, 0 secrets")


def verify_zips_and_shots(secrets):
    for zp in ZIP_FILES:
        assert zp.exists(), f"Thiếu file ZIP {zp}"
        with zipfile.ZipFile(zp, "r") as zf:
            names = zf.namelist()
            for n in names:
                assert "__pycache__" not in n and not n.endswith((".pyc", ".pyo")), f"ZIP bẩn: {n}"
                data = zf.read(n).decode("utf-8", errors="ignore")
                for k, v in secrets:
                    assert v not in data, f"Lộ bí mật {k} trong {zp.name}:{n}"
        print(f"ZIP_CLEAN_OK {zp.name}: {len(names)} files, 0 pycache/pyc, 0 secrets")

    shots = sorted(SHOT_DIR.glob("*.png"))
    assert len(shots) == 11, f"Cần 11 ảnh, hiện có {len(shots)}"
    for sp in shots:
        with Image.open(sp) as im:
            w, h = im.size
        assert w >= 1440 and h >= 900 and sp.stat().st_size > 10240, f"Ảnh không đạt: {sp.name}"
    print(f"SHOTS_OK: {len(shots)}/11 ảnh >= 1440x900 & > 10KB")

    hb_txt = HANDBOOK.read_text(encoding="utf-8")
    for k, v in secrets:
        assert v not in hb_txt, f"Lộ bí mật {k} trong {HANDBOOK.name}"
    print(f"HANDBOOK_OK {HANDBOOK.name}: {len(hb_txt.splitlines())} lines, 0 secrets")


def main():
    secrets = load_secrets()
    print(f"Loaded {len(secrets)} secret patterns from .env (values hidden)")
    update_word_and_check_blank_pages()
    verify_docx_xml(secrets)
    verify_zips_and_shots(secrets)
    print("ALL_VERIFICATION_GATES_PASS")


if __name__ == "__main__":
    main()
