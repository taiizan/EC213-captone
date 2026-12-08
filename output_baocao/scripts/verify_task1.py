# -*- coding: utf-8 -*-
"""
Bộ kiểm thử nghiệm thu độc lập cho TASK 1 (Verification Gate & Zero-Leak Check)
trên file output_baocao/Report-Nhom06.docx.
"""

import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

BASE_DIR = Path(r"C:\Users\NHAN TAI\odoo crm thanh hằng")
DOCX_PATH = BASE_DIR / "output_baocao" / "Report - Nhóm 06.docx"

NS = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
R_ID = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"

FORBIDDEN_TERMS = [
    "IELTS",
    "Nhóm 3",
    "Nhom3",
    "Nhom 3",
    "NHÓM: 3",
    "Hoàng Phương Nhật Nam",
    "Chu Thị Cẩm Tú",
    "Lê Minh Đức",
    "Nguyễn Đức Duy",
    "signatureofyouth",
    "Manufacturing",
    "EC213.Q12",
    "Outlook",
    "Entra",
    "Exchange Online",
    "BOM",
    "MRP",
    "gia công",
    "xâu chuỗi",
    "đặt cọc",
    "học viên",
    "tuyển sinh",
    "khóa học",
]

BROCHURE_COLORS = ["5C3A21", "C59B43", "FAF6F2", "4D1612"]


def fail(msg):
    print(f"[FAIL] {msg}")
    sys.exit(1)


def main():
    if not DOCX_PATH.exists():
        fail(f"MISSING FILE: {DOCX_PATH}")

    with zipfile.ZipFile(DOCX_PATH, "r") as z:
        names = z.namelist()
        dir_entries = [n for n in names if n.endswith("/")]
        if dir_entries:
            fail(f"Found empty directory entries in ZIP: {dir_entries}")

        # 1. Zero-Leak Check & Brochure Color Check trên toàn bộ XML trong DOCX
        all_xml_text_chunks = []
        for fn in names:
            if fn.endswith(".xml") or fn.endswith(".rels"):
                raw = z.read(fn).decode("utf-8", errors="ignore")
                if fn.startswith("word/") and fn.endswith(".xml"):
                    for col in BROCHURE_COLORS:
                        if col.lower() in raw.lower():
                            fail(f"Detected forbidden brochure color #{col} in {fn}")
                texts = re.findall(r"<w:t[^>]*>(.*?)</w:t>", raw)
                plain = " ".join(texts)
                all_xml_text_chunks.append((fn, plain, raw))

        for fn, plain, raw in all_xml_text_chunks:
            target = plain if fn.startswith("word/") else raw
            for term in FORBIDDEN_TERMS:
                if re.search(re.escape(term), target, flags=re.IGNORECASE):
                    fail(f"ZERO-LEAK VIOLATION: Found {term!r} in {fn}")

        print("[PASS] Zero-Leak Check: 0 forbidden keywords across all XML parts.")
        print("[PASS] Academic clean theme: 0 brochure colors (#5C3A21/#C59B43/#FAF6F2).")

        # 2. Kiểm tra settings.xml có w:updateFields w:val="true"
        settings_xml = z.read("word/settings.xml").decode("utf-8")
        if not re.search(r"<w:updateFields\s+w:val=\"(true|1)\"", settings_xml):
            fail("word/settings.xml missing <w:updateFields w:val=\"true\"/>")
        print("[PASS] word/settings.xml has w:updateFields w:val=\"true\".")

        # 3. Kiểm tra styles.xml: 100% Times New Roman, kích thước & spacing chuẩn
        styles_root = ET.fromstring(z.read("word/styles.xml"))
        bad_fonts = []
        style_map = {}
        for st in styles_root.findall("w:style", NS):
            sid = st.attrib.get(W + "styleId", "")
            style_map[sid] = st
            rPr = st.find("w:rPr", NS)
            if rPr is not None:
                rFonts = rPr.find("w:rFonts", NS)
                if rFonts is not None:
                    for attr in ("ascii", "hAnsi", "eastAsia", "cs"):
                        v = rFonts.attrib.get(W + attr)
                        if v and v not in ("Times New Roman", "Courier New"):
                            bad_fonts.append((sid, attr, v))
                    for th in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme", "cstheme"):
                        if (W + th) in rFonts.attrib and sid in ("Normal", "Heading1", "Heading2", "Heading3", "Heading4", "Caption", "TOC1", "TOC2", "TOC3", "TableofFigures", "Footer"):
                            bad_fonts.append((sid, th, rFonts.attrib[W + th]))
        if bad_fonts:
            fail(f"Non-Times New Roman font attributes in styles.xml: {bad_fonts[:10]}")

        for h_sid in ("Heading1", "Heading2", "Heading3", "Heading4"):
            st = style_map.get(h_sid)
            if st is None:
                fail(f"Missing style {h_sid}")
            pPr = st.find("w:pPr", NS)
            if pPr is not None and pPr.find("w:numPr", NS) is not None:
                fail(f"Style {h_sid} still contains inherited <w:numPr> from template!")

        default_sz_el = styles_root.find("w:docDefaults/w:rPrDefault/w:rPr/w:sz", NS)
        default_sz = default_sz_el.attrib.get(W + "val") if default_sz_el is not None else None

        def effective_sz(sid):
            cur = sid
            visited = set()
            while cur and cur not in visited:
                visited.add(cur)
                st = style_map.get(cur)
                if st is None:
                    break
                sz_el = st.find("w:rPr/w:sz", NS)
                if sz_el is not None:
                    return sz_el.attrib.get(W + "val")
                based = st.find("w:basedOn", NS)
                cur = based.attrib.get(W + "val") if based is not None else None
            return default_sz

        norm_sz = effective_sz("Normal")
        h1_sz = effective_sz("Heading1")
        h2_sz = effective_sz("Heading2")
        h3_sz = effective_sz("Heading3")
        h4_sz = effective_sz("Heading4")
        cap_sz = effective_sz("Caption")
        assert norm_sz == "26", f"Normal sz={norm_sz}, expected 26 (13pt)"
        assert h1_sz in ("30", "32"), f"Heading1 sz={h1_sz}, expected 30-32 (15-16pt)"
        assert h2_sz == "28", f"Heading2 sz={h2_sz}, expected 28 (14pt)"
        assert h3_sz == "26", f"Heading3 sz={h3_sz}, expected 26 (13pt)"
        assert h4_sz == "26", f"Heading4 sz={h4_sz}, expected 26 (13pt)"
        assert cap_sz == "24", f"Caption sz={cap_sz}, expected 24 (12pt)"
        print("[PASS] Styles verified: 100% Times New Roman, Normal=13pt, H1=16pt, H2=14pt, H3=13pt, Caption=12pt.")

        # 4. Kiểm tra document.xml: Section Break, lề A4, Footer đánh số trang, TOC, Hình, Nội dung
        doc_root = ET.fromstring(z.read("word/document.xml"))
        rels_root = ET.fromstring(z.read("word/_rels/document.xml.rels"))
        rel_targets = {el.attrib["Id"]: el.attrib["Target"] for el in rels_root}

        sect_prs = doc_root.findall(".//w:sectPr", NS)
        if len(sect_prs) != 2:
            fail(f"Expected exactly 2 sections (Front matter + Main body), found {len(sect_prs)}")

        for idx, sp in enumerate(sect_prs):
            pgSz = sp.find("w:pgSz", NS)
            pgMar = sp.find("w:pgMar", NS)
            if pgSz.attrib.get(W + "w") != "11906" or pgSz.attrib.get(W + "h") != "16838":
                fail(f"Section {idx+1} page size not A4: {pgSz.attrib}")
            if (
                pgMar.attrib.get(W + "left") != "1701"
                or pgMar.attrib.get(W + "right") != "1134"
                or pgMar.attrib.get(W + "top") != "1417"
                or pgMar.attrib.get(W + "bottom") != "1417"
            ):
                fail(f"Section {idx+1} margins mismatch (expected 3.0/2.0/2.5/2.5cm): {pgMar.attrib}")

        # Section 1 must have no footer text/PAGE
        s1_ftrs = sect_prs[0].findall("w:footerReference", NS)
        for fr in s1_ftrs:
            target = "word/" + rel_targets[fr.attrib[R_ID]].lstrip("/")
            fxml = z.read(target).decode("utf-8")
            if "PAGE" in fxml or re.search(r"<w:t[^>]*>\s*\S+", fxml):
                fail(f"Section 1 footer {target} is not empty!")

        # Section 2 must have no pgBorders, no titlePg, pgNumType start=1, and centered PAGE footer
        s2 = sect_prs[1]
        if s2.find("w:pgBorders", NS) is not None:
            fail("Section 2 still has <w:pgBorders> leaked from Section 1!")
        if s2.find("w:titlePg", NS) is not None:
            fail("Section 2 has <w:titlePg/> which hides page 1 number!")
        pg_num = s2.find("w:pgNumType", NS)
        if pg_num is None or pg_num.attrib.get(W + "start") != "1":
            fail("Section 2 missing <w:pgNumType w:start=\"1\"/>!")

        s2_ftr_refs = [fr for fr in s2.findall("w:footerReference", NS) if fr.attrib.get(W + "type") == "default"]
        if not s2_ftr_refs:
            fail("Section 2 missing default footerReference!")
        s2_ftr_target = "word/" + rel_targets[s2_ftr_refs[0].attrib[R_ID]].lstrip("/")
        s2_ftr_xml = z.read(s2_ftr_target).decode("utf-8")
        if "PAGE" not in s2_ftr_xml:
            fail(f"Section 2 footer ({s2_ftr_target}) missing PAGE field!")
        print("[PASS] 2 Sections verified: A4 (3.0/2.0/2.5/2.5 cm), Section 1 no page numbers, Section 2 starts at 1.")

        # 5. Kiểm tra nội dung, TOC fields, Captions, 5 phân hệ Odoo, ghi chú giá giả định, và trang trắng
        body = doc_root.find("w:body", NS)
        all_instrs = [" ".join(it.itertext()).strip() for it in body.findall(".//w:instrText", NS)]
        if not any('TOC \\o "1-4"' in ins for ins in all_instrs):
            fail("Missing Word TOC field (TOC \\o \"1-4\" \\h \\z \\u)")
        if not any('TOC \\h \\z \\c "Hình"' in ins for ins in all_instrs):
            fail("Missing Word Table of Figures field (TOC \\h \\z \\c \"Hình\")")
        if not any("SEQ Hình" in ins for ins in all_instrs):
            fail("Missing SEQ Hình field in figure captions")

        full_doc_text = "\n".join(
            "".join(t.text for t in p.findall(".//w:t", NS) if t.text).strip()
            for p in body.findall(".//w:p", NS)
        )
        required_snippets = [
            "ĐẠI HỌC QUỐC GIA TP. HỒ CHÍ MINH",
            "TRƯỜNG ĐẠI HỌC CÔNG NGHỆ THÔNG TIN",
            "KHOA HỆ THỐNG THÔNG TIN",
            "TRIỂN KHAI HỆ THỐNG CRM CHO",
            "CƠ SỞ KINH DOANH TRẦM HƯƠNG THANH HẰNG",
            "ThS. Văn Đức Sơn Hà",
            "EC213.R12",
            "La Vi Nhân Tài",
            "24521546",
            "Nguyễn Chí Hiếu",
            "24520499",
            "Chu Huỳnh Khánh An",
            "24520038",
            "Ngụy Trọng Phúc",
            "24521383",
            "LỜI MỞ ĐẦU",
            "NHẬN XÉT CỦA GIẢNG VIÊN",
            "MỤC LỤC",
            "DANH MỤC HÌNH ẢNH",
            "CHƯƠNG 1. TỔNG QUAN ĐỀ TÀI",
            "1.1. Lý do chọn đề tài",
            "1.2. Mục tiêu",
            "1.3. Các công cụ",
            "1.4. Giới thiệu công cụ",
            "1.4.1. Odoo là gì?",
            "1.4.2. Ưu điểm của Odoo",
            "1.4.3. Nhược điểm của Odoo",
            "Odoo CRM",
            "Odoo Sales",
            "Odoo Invoicing",
            "Odoo Contacts",
            "Odoo Employees",
            "giả định mô phỏng",
        ]
        missing = [s for s in required_snippets if s not in full_doc_text]
        if missing:
            fail(f"Missing required sections/content: {missing}")

        # Kiểm tra trang trắng nếu Word đã render lastRenderedPageBreak
        lrpbs = body.findall(".//w:lastRenderedPageBreak", NS)
        if lrpbs:
            page = 1
            pages = {1: []}
            for el in body:
                tag = el.tag.split("}")[-1]
                if tag == "p":
                    for sub in el.iter():
                        if sub.tag.split("}")[-1] == "lastRenderedPageBreak":
                            page += 1
                            pages.setdefault(page, [])
                    txt = "".join(t.text for t in el.findall(".//w:t", NS) if t.text).strip()
                    has_pic = len(el.findall(".//{http://schemas.openxmlformats.org/drawingml/2006/main}blip")) > 0
                    if txt or has_pic:
                        pages[page].append(txt[:80] if txt else "[IMAGE]")
                elif tag == "tbl":
                    for tr in el.findall("w:tr", NS):
                        if tr.find(".//w:lastRenderedPageBreak", NS) is not None:
                            page += 1
                            pages.setdefault(page, [])
                    pages[page].append("[TABLE]")
            empty_pages = [pg for pg, items in pages.items() if not items]
            if empty_pages:
                fail(f"Detected blank rendered pages: {empty_pages}")
            print(f"[PASS] Word rendered {len(pages)} total pages with 0 blank pages.")
            for pg in sorted(pages):
                print(f"       Page {pg}: {pages[pg][0]}")

        print("[PASS] ALL TASK 1 VERIFICATION GATES PASSED.")


if __name__ == "__main__":
    main()
