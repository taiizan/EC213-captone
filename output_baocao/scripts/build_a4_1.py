# -*- coding: utf-8 -*-
"""
Script tạo báo cáo Chương 1 (Tiêu chí A4.1): Case Study Doanh nghiệp theo góc nhìn CRM
cho Cơ sở kinh doanh Trầm Hương Thanh Hằng (Nhóm 06 - Lớp EC213.R12 - UIT).

Kế thừa trực tiếp cấu trúc trang, lề, khung bìa và bộ style từ Template-5(1).docx,
kết hợp bảng màu nhận diện thương hiệu Trầm Hương Thanh Hằng (#5C3A21, #C59B43, #FAF6F2).
"""

import io
import os
import re
import zipfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

# ==============================================================================
# 1. CẤU HÌNH ĐƯỜNG DẪN & BẢNG MÀU THƯƠNG HIỆU
# ==============================================================================
BASE_DIR = Path(r"C:\Users\NHAN TAI\odoo crm thanh hằng")
TEMPLATE_PATH = BASE_DIR / "context_va_yeu_cau" / "Template-5(1).docx"
OUTPUT_DOCX = BASE_DIR / "output_baocao" / "Chuong_A4_1_CaseStudy_CRM.docx"

# Bảng màu nhận diện Trầm Hương Thanh Hằng
HEX_PRIMARY = "5C3A21"      # Nâu gỗ trầm đậm
HEX_ACCENT = "C59B43"       # Vàng đồng / Hổ phách
HEX_BG_WARM = "FAF6F2"      # Kem ngà / Trắng ấm
HEX_SUB_DARK = "4D1612"     # Nâu đỏ đô
HEX_TEXT = "2B211E"         # Nâu đen than
HEX_BORDER = "D9CBBF"       # Viền bảng dịu
HEX_WHITE = "FFFFFF"

RGB_PRIMARY = RGBColor(0x5C, 0x3A, 0x21)
RGB_ACCENT = RGBColor(0xC5, 0x9B, 0x43)
RGB_SUB_DARK = RGBColor(0x4D, 0x16, 0x12)
RGB_TEXT = RGBColor(0x2B, 0x21, 0x1E)
RGB_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
RGB_MUTED = RGBColor(0x6B, 0x5B, 0x53)

# Chiều rộng vùng in chuẩn (A4 11906 - lề trái 1701 - lề phải 1134 = 9071 dxa = 16.0 cm)
CONTENT_WIDTH_DXA = 9071
FONT_NAME = "Times New Roman"

# Đường dẫn font Times New Roman phục vụ vẽ sơ đồ 300 DPI bằng Pillow
FONT_REG_PATH = r"C:\Windows\Fonts\times.ttf"
FONT_BOLD_PATH = r"C:\Windows\Fonts\timesbd.ttf"
FONT_ITAL_PATH = r"C:\Windows\Fonts\timesi.ttf"


# ==============================================================================
# 2. CÁC HÀM TIỆN ÍCH XML & STYLE CHUẨN WORD (PYTHON-DOCX)
# ==============================================================================
def set_run_font_tnr(rPr, size_half_pt=None, bold=None, italic=None, color_hex=None):
    """Ép font Times New Roman cho cả 4 khe chữ và xóa theme font kế thừa từ template."""
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    for attr in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme", "cstheme"):
        if qn(f"w:{attr}") in rFonts.attrib:
            del rFonts.attrib[qn(f"w:{attr}")]
    for attr in ("ascii", "hAnsi", "eastAsia", "cs"):
        rFonts.set(qn(f"w:{attr}"), FONT_NAME)

    if bold is not None:
        for tag in ("w:b", "w:bCs"):
            el = rPr.find(qn(tag))
            if bold and el is None:
                rPr.append(OxmlElement(tag))
            elif not bold and el is not None:
                rPr.remove(el)
    if italic is not None:
        for tag in ("w:i", "w:iCs"):
            el = rPr.find(qn(tag))
            if italic and el is None:
                rPr.append(OxmlElement(tag))
            elif not italic and el is not None:
                rPr.remove(el)
    if color_hex is not None:
        c = rPr.find(qn("w:color"))
        if c is None:
            c = OxmlElement("w:color")
            rPr.append(c)
        for attr in ("themeColor", "themeShade", "themeTint"):
            if qn(f"w:{attr}") in c.attrib:
                del c.attrib[qn(f"w:{attr}")]
        c.set(qn("w:val"), color_hex)
    if size_half_pt is not None:
        for tag in ("w:sz", "w:szCs"):
            sz = rPr.find(qn(tag))
            if sz is None:
                sz = OxmlElement(tag)
                rPr.append(sz)
            sz.set(qn("w:val"), str(size_half_pt))


def format_run(run, size_pt=12, bold=False, italic=False, color=RGB_TEXT):
    """Định dạng run văn bản với font Times New Roman tường minh."""
    run.font.name = FONT_NAME
    run.font.size = Pt(size_pt)
    run.bold = bold
    run.italic = italic
    if color is not None:
        run.font.color.rgb = color
    rPr = run._r.get_or_add_rPr()
    hex_str = str(color) if color is not None else None
    set_run_font_tnr(rPr, size_half_pt=int(size_pt * 2), bold=bold, italic=italic, color_hex=hex_str)
    return run


def set_paragraph_bottom_border(paragraph, color_hex=HEX_ACCENT, sz="12", space="4"):
    """Kẻ đường viền dưới cho tiêu đề chương/mục hoặc phân cách."""
    pPr = paragraph._p.get_or_add_pPr()
    pBdr = pPr.find(qn("w:pBdr"))
    if pBdr is None:
        pBdr = OxmlElement("w:pBdr")
        pPr.append(pBdr)
    bottom = pBdr.find(qn("w:bottom"))
    if bottom is None:
        bottom = OxmlElement("w:bottom")
        pBdr.append(bottom)
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), str(sz))
    bottom.set(qn("w:space"), str(space))
    bottom.set(qn("w:color"), color_hex)


def set_paragraph_top_border(paragraph, color_hex=HEX_ACCENT, sz="6", space="4"):
    """Kẻ đường viền trên cho Footer."""
    pPr = paragraph._p.get_or_add_pPr()
    pBdr = pPr.find(qn("w:pBdr"))
    if pBdr is None:
        pBdr = OxmlElement("w:pBdr")
        pPr.append(pBdr)
    top = pBdr.find(qn("w:top"))
    if top is None:
        top = OxmlElement("w:top")
        pBdr.append(top)
    top.set(qn("w:val"), "single")
    top.set(qn("w:sz"), str(sz))
    top.set(qn("w:space"), str(space))
    top.set(qn("w:color"), color_hex)


def configure_template_base(doc):
    """Làm sạch body mẫu, chuẩn hóa khổ A4, lề, khung trang bìa và sửa các style từ Template-5(1).docx."""
    body = doc._body._body
    sectPr = body.find(qn("w:sectPr"))
    for child in list(body):
        if child is not sectPr:
            body.remove(child)

    # 1. Chuẩn hóa sectPr theo Template-5(1).docx + khung viền nâu trầm trang bìa
    pgSz = sectPr.find(qn("w:pgSz"))
    pgSz.set(qn("w:w"), "11906")
    pgSz.set(qn("w:h"), "16838")

    pgMar = sectPr.find(qn("w:pgMar"))
    pgMar.set(qn("w:top"), "1134")      # 2.0 cm
    pgMar.set(qn("w:bottom"), "1134")   # 2.0 cm
    pgMar.set(qn("w:left"), "1701")     # 3.0 cm
    pgMar.set(qn("w:right"), "1134")    # 2.0 cm
    pgMar.set(qn("w:header"), "680")
    pgMar.set(qn("w:footer"), "567")
    pgMar.set(qn("w:gutter"), "0")

    pgBorders = sectPr.find(qn("w:pgBorders"))
    if pgBorders is not None:
        pgBorders.set(qn("w:display"), "firstPage")
        pgBorders.set(qn("w:offsetFrom"), "page")
        for side in ("top", "left", "bottom", "right"):
            el = pgBorders.find(qn(f"w:{side}"))
            if el is not None:
                el.set(qn("w:color"), HEX_PRIMARY)
                el.set(qn("w:sz"), "18")
                el.set(qn("w:space"), "24")

    if sectPr.find(qn("w:titlePg")) is None:
        sectPr.append(OxmlElement("w:titlePg"))

    # 2. Chuẩn hóa docDefaults và các style trong styles.xml
    styles_el = doc.styles._element
    doc_defaults = styles_el.find(qn("w:docDefaults"))
    if doc_defaults is not None:
        rPrDef = doc_defaults.find(qn("w:rPrDefault"))
        if rPrDef is not None and rPrDef.find(qn("w:rPr")) is not None:
            set_run_font_tnr(rPrDef.find(qn("w:rPr")), size_half_pt=24, color_hex=HEX_TEXT)

    # Xóa numPr bị dính lỗi ở Heading 3 trong Template-5(1).docx và chuẩn hóa H1/H2/H3/Normal/Caption
    style_specs = {
        "Normal": {"sz": 24, "bold": False, "italic": False, "color": HEX_TEXT, "before": 0, "after": 120, "line": 288},
        "Heading1": {"sz": 28, "bold": True, "italic": False, "color": HEX_PRIMARY, "before": 240, "after": 140, "line": 276, "outline": "0"},
        "Heading2": {"sz": 26, "bold": True, "italic": False, "color": HEX_PRIMARY, "before": 200, "after": 100, "line": 276, "outline": "1"},
        "Heading3": {"sz": 25, "bold": True, "italic": True, "color": HEX_SUB_DARK, "before": 160, "after": 70, "line": 276, "outline": "2"},
        "Caption": {"sz": 22, "bold": False, "italic": True, "color": HEX_TEXT, "before": 80, "after": 120, "line": 264},
        "Header": {"sz": 20, "bold": False, "italic": False, "color": HEX_PRIMARY, "before": 0, "after": 0, "line": 240},
        "Footer": {"sz": 20, "bold": False, "italic": False, "color": HEX_PRIMARY, "before": 0, "after": 0, "line": 240},
        "TOC1": {"sz": 23, "bold": True, "italic": False, "color": HEX_PRIMARY, "before": 30, "after": 25, "line": 240},
        "TOC2": {"sz": 22, "bold": False, "italic": False, "color": HEX_TEXT, "before": 15, "after": 20, "line": 240},
        "TOC3": {"sz": 21, "bold": False, "italic": False, "color": HEX_TEXT, "before": 10, "after": 15, "line": 240},
    }

    for st in styles_el.findall(qn("w:style")):
        sid = st.attrib.get(qn("w:styleId"))
        if sid in style_specs:
            sp = style_specs[sid]
            pPr = st.find(qn("w:pPr"))
            if pPr is None:
                pPr = OxmlElement("w:pPr")
                st.append(pPr)
            # Xóa numPr gây thụt đầu dòng/đánh số hỏng ở Heading3
            numPr = pPr.find(qn("w:numPr"))
            if numPr is not None:
                pPr.remove(numPr)

            spacing = pPr.find(qn("w:spacing"))
            if spacing is None:
                spacing = OxmlElement("w:spacing")
                pPr.append(spacing)
            spacing.set(qn("w:before"), str(sp["before"]))
            spacing.set(qn("w:after"), str(sp["after"]))
            spacing.set(qn("w:line"), str(sp["line"]))
            spacing.set(qn("w:lineRule"), "auto")

            if sid in ("Heading1", "Heading2", "Heading3"):
                for tag in ("w:keepNext", "w:keepLines"):
                    if pPr.find(qn(tag)) is None:
                        pPr.append(OxmlElement(tag))
                out = pPr.find(qn("w:outlineLvl"))
                if out is None:
                    out = OxmlElement("w:outlineLvl")
                    pPr.append(out)
                out.set(qn("w:val"), sp["outline"])

            if sid in ("TOC1", "TOC2", "TOC3"):
                tabs = pPr.find(qn("w:tabs"))
                if tabs is not None:
                    for tb in tabs.findall(qn("w:tab")):
                        if tb.attrib.get(qn("w:val")) == "right":
                            tb.set(qn("w:pos"), str(CONTENT_WIDTH_DXA))

            rPr = st.find(qn("w:rPr"))
            if rPr is None:
                rPr = OxmlElement("w:rPr")
                st.append(rPr)
            set_run_font_tnr(
                rPr,
                size_half_pt=sp["sz"],
                bold=sp["bold"],
                italic=sp["italic"],
                color_hex=sp["color"],
            )

    # 3. Tạo numbering bullet sạch riêng trong numbering.xml
    bullet_num_id = create_clean_bullet_numbering(doc)
    return bullet_num_id


def create_clean_bullet_numbering(doc):
    """Thêm abstractNum và num bullet chuẩn dấu tròn (Times New Roman) vào numbering.xml."""
    num_part = doc.part.numbering_part
    num_root = num_part.numbering_definitions._numbering
    existing_abs = [int(el.attrib.get(qn("w:abstractNumId"))) for el in num_root.findall(qn("w:abstractNum"))]
    existing_nums = [int(el.attrib.get(qn("w:numId"))) for el in num_root.findall(qn("w:num"))]
    new_abs_id = max(existing_abs, default=0) + 1
    new_num_id = max(existing_nums, default=0) + 1

    abs_xml = f"""
    <w:abstractNum {nsdecls("w")} w:abstractNumId="{new_abs_id}">
      <w:multiLevelType w:val="singleLevel"/>
      <w:lvl w:ilvl="0">
        <w:start w:val="1"/>
        <w:numFmt w:val="bullet"/>
        <w:lvlText w:val="•"/>
        <w:lvlJc w:val="left"/>
        <w:pPr>
          <w:ind w:left="540" w:hanging="260"/>
        </w:pPr>
        <w:rPr>
          <w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="Times New Roman" w:cs="Times New Roman"/>
          <w:color w:val="{HEX_PRIMARY}"/>
        </w:rPr>
      </w:lvl>
    </w:abstractNum>
    """
    num_xml = f"""
    <w:num {nsdecls("w")} w:numId="{new_num_id}">
      <w:abstractNumId w:val="{new_abs_id}"/>
    </w:num>
    """
    # Đặt tất cả abstractNum trước tất cả num theo đúng thứ tự schema OOXML
    first_num = num_root.find(qn("w:num"))
    if first_num is not None:
        first_num.addprevious(parse_xml(abs_xml))
    else:
        num_root.append(parse_xml(abs_xml))
    num_root.append(parse_xml(num_xml))
    return new_num_id


def setup_header_footer(doc):
    """Thiết lập Header & Footer tiếng Việt chuẩn từ Trang 2 trở đi."""
    section = doc.sections[0]
    section.different_first_page_header_footer = True

    # --- HEADER (Trang 2+) ---
    hdr = section.header
    hdr_el = hdr._element
    for ch in list(hdr_el):
        hdr_el.remove(ch)
    hp = hdr.add_paragraph()
    hp.style = doc.styles["Header"]
    hp.paragraph_format.space_before = Pt(0)
    hp.paragraph_format.space_after = Pt(2)
    hp.paragraph_format.tab_stops.add_tab_stop(Pt(CONTENT_WIDTH_DXA / 20.0), WD_ALIGN_PARAGRAPH.RIGHT)
    set_paragraph_bottom_border(hp, color_hex=HEX_ACCENT, sz="6", space="4")

    r_left = hp.add_run("EC213.R12 – QUẢN TRỊ QUAN HỆ KHÁCH HÀNG VÀ NHÀ CUNG CẤP")
    format_run(r_left, size_pt=9.5, bold=True, color=RGB_PRIMARY)
    r_tab = hp.add_run("\t")
    format_run(r_tab, size_pt=9.5, color=RGB_PRIMARY)
    r_right = hp.add_run("Nhóm 06 – Trầm Hương Thanh Hằng")
    format_run(r_right, size_pt=9.5, italic=True, color=RGB_PRIMARY)

    # --- FOOTER (Trang 2+) ---
    ftr = section.footer
    ftr_el = ftr._element
    for ch in list(ftr_el):
        ftr_el.remove(ch)
    fp = ftr.add_paragraph()
    fp.style = doc.styles["Footer"]
    fp.paragraph_format.space_before = Pt(2)
    fp.paragraph_format.space_after = Pt(0)
    fp.paragraph_format.tab_stops.add_tab_stop(Pt(CONTENT_WIDTH_DXA / 20.0), WD_ALIGN_PARAGRAPH.RIGHT)
    set_paragraph_top_border(fp, color_hex=HEX_ACCENT, sz="6", space="4")

    rf_left = fp.add_run("Tiêu chí A4.1 – Case Study Doanh nghiệp (Odoo 18 Community)")
    format_run(rf_left, size_pt=9.5, italic=True, color=RGB_PRIMARY)
    rf_tab = fp.add_run("\t")
    format_run(rf_tab, size_pt=9.5, color=RGB_PRIMARY)
    rf_lbl = fp.add_run("Trang ")
    format_run(rf_lbl, size_pt=10, bold=True, color=RGB_PRIMARY)

    # Trường PAGE chuẩn OOXML
    for fld_type in ("begin", "instr", "separate", "val", "end"):
        r = fp.add_run()
        format_run(r, size_pt=10, bold=True, color=RGB_PRIMARY)
        if fld_type == "begin":
            fc = OxmlElement("w:fldChar")
            fc.set(qn("w:fldCharType"), "begin")
            r._r.append(fc)
        elif fld_type == "instr":
            it = OxmlElement("w:instrText")
            it.set(qn("xml:space"), "preserve")
            it.text = " PAGE \\* MERGEFORMAT "
            r._r.append(it)
        elif fld_type == "separate":
            fc = OxmlElement("w:fldChar")
            fc.set(qn("w:fldCharType"), "separate")
            r._r.append(fc)
        elif fld_type == "val":
            r.text = "2"
        elif fld_type == "end":
            fc = OxmlElement("w:fldChar")
            fc.set(qn("w:fldCharType"), "end")
            r._r.append(fc)


def add_field_toc(doc):
    """Chèn trường TOC động chuẩn Word để Word COM tự điền mục lục và số trang."""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(6)
    for part in ("begin", "instr", "separate", "placeholder", "end"):
        r = p.add_run()
        format_run(r, size_pt=11.5, color=RGB_TEXT)
        if part == "begin":
            fc = OxmlElement("w:fldChar")
            fc.set(qn("w:fldCharType"), "begin")
            fc.set(qn("w:dirty"), "true")
            r._r.append(fc)
        elif part == "instr":
            it = OxmlElement("w:instrText")
            it.set(qn("xml:space"), "preserve")
            it.text = ' TOC \\o "1-3" \\h \\z \\u '
            r._r.append(it)
        elif part == "separate":
            fc = OxmlElement("w:fldChar")
            fc.set(qn("w:fldCharType"), "separate")
            r._r.append(fc)
        elif part == "placeholder":
            r.text = "[Mục lục sẽ được tự động cập nhật số trang khi mở trong Microsoft Word]"
            format_run(r, size_pt=11, italic=True, color=RGB_MUTED)
        elif part == "end":
            fc = OxmlElement("w:fldChar")
            fc.set(qn("w:fldCharType"), "end")
            r._r.append(fc)
    return p


# ==============================================================================
# 3. CÁC HÀM TẠO KHỐI NỘI DUNG (HEADING, ĐOẠN VĂN, BULLET, CALLOUT, BẢNG, HÌNH)
# ==============================================================================
def add_h1(doc, text):
    p = doc.add_paragraph(style="Heading 1")
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.keep_together = True
    set_paragraph_bottom_border(p, color_hex=HEX_ACCENT, sz="12", space="4")
    r = p.add_run(text)
    format_run(r, size_pt=14, bold=True, color=RGB_PRIMARY)
    return p


def add_h2(doc, text):
    p = doc.add_paragraph(style="Heading 2")
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.keep_together = True
    set_paragraph_bottom_border(p, color_hex=HEX_ACCENT, sz="6", space="2")
    r = p.add_run(text)
    format_run(r, size_pt=13, bold=True, color=RGB_PRIMARY)
    return p


def add_h3(doc, text):
    p = doc.add_paragraph(style="Heading 3")
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.keep_together = True
    r = p.add_run(text)
    format_run(r, size_pt=12.5, bold=True, italic=True, color=RGB_SUB_DARK)
    return p


def add_body_p(doc, parts, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=6, first_line_indent=0):
    """Tạo đoạn văn nội dung hỗ trợ trộn chuỗi thường và tuple (text, bold, italic, color)."""
    p = doc.add_paragraph(style="Normal")
    p.paragraph_format.alignment = align
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.2
    if first_line_indent:
        p.paragraph_format.first_line_indent = Cm(first_line_indent)
    if isinstance(parts, str):
        parts = [(parts, False, False, RGB_TEXT)]
    for item in parts:
        if isinstance(item, str):
            r = p.add_run(item)
            format_run(r, size_pt=12, color=RGB_TEXT)
        else:
            txt = item[0]
            b = item[1] if len(item) > 1 else False
            it = item[2] if len(item) > 2 else False
            col = item[3] if len(item) > 3 else RGB_TEXT
            r = p.add_run(txt)
            format_run(r, size_pt=12, bold=b, italic=it, color=col)
    return p


def add_bullet(doc, num_id, parts, space_after=4):
    """Tạo gạch đầu dòng dùng numbering.xml sạch (không chèn ký tự bullet thủ công)."""
    p = doc.add_paragraph(style="Normal")
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.2
    pPr = p._p.get_or_add_pPr()
    numPr = OxmlElement("w:numPr")
    ilvl = OxmlElement("w:ilvl")
    ilvl.set(qn("w:val"), "0")
    nid = OxmlElement("w:numId")
    nid.set(qn("w:val"), str(num_id))
    numPr.append(ilvl)
    numPr.append(nid)
    pPr.append(numPr)

    if isinstance(parts, str):
        parts = [(parts, False, False, RGB_TEXT)]
    for item in parts:
        if isinstance(item, str):
            r = p.add_run(item)
            format_run(r, size_pt=12, color=RGB_TEXT)
        else:
            txt = item[0]
            b = item[1] if len(item) > 1 else False
            it = item[2] if len(item) > 2 else False
            col = item[3] if len(item) > 3 else RGB_TEXT
            r = p.add_run(txt)
            format_run(r, size_pt=12, bold=b, italic=it, color=col)
    return p


def set_cell_shading(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = tcPr.find(qn("w:shd"))
    if shd is not None:
        tcPr.remove(shd)
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill_hex)
    tcPr.append(shd)


def set_cell_margins(cell, top=95, bottom=95, left=120, right=120):
    tcPr = cell._tc.get_or_add_tcPr()
    mar = tcPr.find(qn("w:tcMar"))
    if mar is not None:
        tcPr.remove(mar)
    mar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        el = OxmlElement(f"w:{side}")
        el.set(qn("w:w"), str(val))
        el.set(qn("w:type"), "dxa")
        mar.append(el)
    tcPr.append(mar)


def set_cell_width_dxa(cell, width_dxa):
    tcPr = cell._tc.get_or_add_tcPr()
    tcW = tcPr.find(qn("w:tcW"))
    if tcW is None:
        tcW = OxmlElement("w:tcW")
        tcPr.append(tcW)
    tcW.set(qn("w:w"), str(width_dxa))
    tcW.set(qn("w:type"), "dxa")


def set_cell_borders(cell, borders_dict):
    tcPr = cell._tc.get_or_add_tcPr()
    tcB = tcPr.find(qn("w:tcBorders"))
    if tcB is not None:
        tcPr.remove(tcB)
    tcB = OxmlElement("w:tcBorders")
    for side, spec in borders_dict.items():
        el = OxmlElement(f"w:{side}")
        if spec is None:
            el.set(qn("w:val"), "none")
        else:
            val, sz, color = spec
            el.set(qn("w:val"), val)
            el.set(qn("w:sz"), str(sz))
            el.set(qn("w:space"), "0")
            el.set(qn("w:color"), color)
        tcB.append(el)
    tcPr.append(tcB)


def add_callout_box(doc, title, bullet_items, accent_hex=HEX_SUB_DARK, fill_hex=HEX_BG_WARM):
    """Tạo hộp Callout 1 ô rộng 9071 dxa với viền trái nhấn mạnh và nền kem #FAF6F2."""
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tblPr = tbl._tbl.tblPr
    tblLayout = OxmlElement("w:tblLayout")
    tblLayout.set(qn("w:type"), "fixed")
    tblPr.append(tblLayout)
    tblW = OxmlElement("w:tblW")
    tblW.set(qn("w:w"), str(CONTENT_WIDTH_DXA))
    tblW.set(qn("w:type"), "dxa")
    tblPr.append(tblW)

    tblGrid = tbl._tbl.tblGrid
    for ch in list(tblGrid):
        tblGrid.remove(ch)
    gc = OxmlElement("w:gridCol")
    gc.set(qn("w:w"), str(CONTENT_WIDTH_DXA))
    tblGrid.append(gc)

    tr = tbl.rows[0]
    trPr = tr._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:cantSplit"))

    cell = tr.cells[0]
    set_cell_width_dxa(cell, CONTENT_WIDTH_DXA)
    set_cell_shading(cell, fill_hex)
    set_cell_margins(cell, top=130, bottom=130, left=200, right=180)
    set_cell_borders(
        cell,
        {
            "top": ("single", "4", HEX_BORDER),
            "bottom": ("single", "4", HEX_BORDER),
            "right": ("single", "4", HEX_BORDER),
            "left": ("single", "24", accent_hex),
        },
    )

    p0 = cell.paragraphs[0]
    p0.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p0.paragraph_format.space_before = Pt(0)
    p0.paragraph_format.space_after = Pt(4)
    p0.paragraph_format.line_spacing = 1.15
    rt = p0.add_run(title)
    format_run(rt, size_pt=11.5, bold=True, color=RGB_SUB_DARK if accent_hex == HEX_SUB_DARK else RGB_PRIMARY)

    for idx, item in enumerate(bullet_items):
        p = cell.add_paragraph()
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(3 if idx < len(bullet_items) - 1 else 0)
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.left_indent = Cm(0.4)
        p.paragraph_format.first_line_indent = Cm(-0.25)
        if isinstance(item, tuple):
            lead, body_txt = item
            r0 = p.add_run("▸ ")
            format_run(r0, size_pt=10.5, bold=True, color=RGB_ACCENT)
            r1 = p.add_run(lead)
            format_run(r1, size_pt=10.5, bold=True, color=RGB_TEXT)
            r2 = p.add_run(body_txt)
            format_run(r2, size_pt=10.5, color=RGB_TEXT)
        else:
            r0 = p.add_run("▸ ")
            format_run(r0, size_pt=10.5, bold=True, color=RGB_ACCENT)
            r1 = p.add_run(item)
            format_run(r1, size_pt=10.5, color=RGB_TEXT)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)
    sp.paragraph_format.line_spacing = 1.0
    return tbl


def add_table_caption(doc, label, title):
    """Chú thích bảng đặt ngay phía trên bảng với keep_with_next=True."""
    p = doc.add_paragraph(style="Caption")
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r1 = p.add_run(f"{label}: ")
    format_run(r1, size_pt=11, bold=True, color=RGB_PRIMARY)
    r2 = p.add_run(title)
    format_run(r2, size_pt=11, italic=True, color=RGB_TEXT)
    return p


def add_styled_table(doc, headers, rows, col_widths_dxa, col_aligns=None, font_size=10.0, note_below=None):
    """Tạo bảng chuẩn Word cố định độ rộng 9071 dxa, lặp header, chống ngắt dòng, zebra striping."""
    assert sum(col_widths_dxa) == CONTENT_WIDTH_DXA, f"Sum widths {sum(col_widths_dxa)} != {CONTENT_WIDTH_DXA}"
    n_cols = len(headers)
    tbl = doc.add_table(rows=1 + len(rows), cols=n_cols)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER

    tblPr = tbl._tbl.tblPr
    tblLayout = OxmlElement("w:tblLayout")
    tblLayout.set(qn("w:type"), "fixed")
    tblPr.append(tblLayout)
    tblW = OxmlElement("w:tblW")
    tblW.set(qn("w:w"), str(CONTENT_WIDTH_DXA))
    tblW.set(qn("w:type"), "dxa")
    tblPr.append(tblW)

    tblGrid = tbl._tbl.tblGrid
    for ch in list(tblGrid):
        tblGrid.remove(ch)
    for w in col_widths_dxa:
        gc = OxmlElement("w:gridCol")
        gc.set(qn("w:w"), str(w))
        tblGrid.append(gc)

    # Header row
    hdr_tr = tbl.rows[0]
    hdr_trPr = hdr_tr._tr.get_or_add_trPr()
    hdr_trPr.append(OxmlElement("w:tblHeader"))
    hdr_trPr.append(OxmlElement("w:cantSplit"))

    for c_idx, h_text in enumerate(headers):
        cell = hdr_tr.cells[c_idx]
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_width_dxa(cell, col_widths_dxa[c_idx])
        set_cell_shading(cell, HEX_PRIMARY)
        set_cell_margins(cell, top=100, bottom=100, left=105, right=105)
        set_cell_borders(
            cell,
            {
                "top": ("single", "8", HEX_PRIMARY),
                "bottom": ("single", "12", HEX_ACCENT),
                "left": ("single", "4", HEX_PRIMARY) if c_idx == 0 else ("single", "4", "7A5236"),
                "right": ("single", "4", HEX_PRIMARY) if c_idx == n_cols - 1 else ("single", "4", "7A5236"),
            },
        )
        p = cell.paragraphs[0]
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.12
        r = p.add_run(h_text)
        format_run(r, size_pt=font_size, bold=True, color=RGB_WHITE)

    # Data rows
    for r_idx, row_data in enumerate(rows):
        tr = tbl.rows[r_idx + 1]
        trPr = tr._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))
        bg = HEX_WHITE if r_idx % 2 == 0 else HEX_BG_WARM
        is_last = (r_idx == len(rows) - 1)

        for c_idx, val in enumerate(row_data):
            cell = tr.cells[c_idx]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.TOP
            set_cell_width_dxa(cell, col_widths_dxa[c_idx])
            set_cell_shading(cell, bg)
            set_cell_margins(cell, top=85, bottom=85, left=105, right=105)
            set_cell_borders(
                cell,
                {
                    "top": ("single", "4", HEX_BORDER),
                    "bottom": ("single", "8", HEX_PRIMARY) if is_last else ("single", "4", HEX_BORDER),
                    "left": ("single", "4", HEX_BORDER),
                    "right": ("single", "4", HEX_BORDER),
                },
            )
            p = cell.paragraphs[0]
            align = col_aligns[c_idx] if col_aligns else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.alignment = align
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.15

            if isinstance(val, list):
                for item in val:
                    if isinstance(item, str):
                        r = p.add_run(item)
                        format_run(r, size_pt=font_size, color=RGB_TEXT)
                    else:
                        r = p.add_run(item[0])
                        b = item[1] if len(item) > 1 else False
                        it = item[2] if len(item) > 2 else False
                        col = item[3] if len(item) > 3 else RGB_TEXT
                        format_run(r, size_pt=font_size, bold=b, italic=it, color=col)
            else:
                r = p.add_run(str(val))
                is_first_col_bold = (c_idx == 0 and len(str(val)) < 48)
                format_run(r, size_pt=font_size, bold=is_first_col_bold, color=RGB_PRIMARY if is_first_col_bold else RGB_TEXT)

    if note_below:
        pn = doc.add_paragraph()
        pn.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
        pn.paragraph_format.space_before = Pt(3)
        pn.paragraph_format.space_after = Pt(6)
        pn.paragraph_format.line_spacing = 1.1
        r_lbl = pn.add_run("Ghi chú: ")
        format_run(r_lbl, size_pt=10, bold=True, italic=True, color=RGB_SUB_DARK)
        r_txt = pn.add_run(note_below)
        format_run(r_txt, size_pt=10, italic=True, color=RGB_MUTED)
    else:
        sp = doc.add_paragraph()
        sp.paragraph_format.space_before = Pt(0)
        sp.paragraph_format.space_after = Pt(4)
        sp.paragraph_format.line_spacing = 1.0
    return tbl


def add_figure_from_bytes(doc, img_bytes, width_cm, fig_label, fig_caption):
    """Chèn hình PNG 300 DPI căn giữa kèm caption dưới hình."""
    p_img = doc.add_paragraph()
    p_img.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(6)
    p_img.paragraph_format.space_after = Pt(3)
    p_img.paragraph_format.keep_with_next = True
    run_img = p_img.add_run()
    run_img.add_picture(io.BytesIO(img_bytes), width=Cm(width_cm))

    p_cap = doc.add_paragraph(style="Caption")
    p_cap.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(2)
    p_cap.paragraph_format.space_after = Pt(8)
    r1 = p_cap.add_run(f"{fig_label}: ")
    format_run(r1, size_pt=11, bold=True, color=RGB_PRIMARY)
    r2 = p_cap.add_run(fig_caption)
    format_run(r2, size_pt=11, italic=True, color=RGB_TEXT)
    return p_cap


# ==============================================================================
# 4. VẼ 3 SƠ ĐỒ NGHIỆP VỤ & KIẾN TRÚC BẰNG PILLOW (300 DPI, FONT TIMES NEW ROMAN)
# ==============================================================================
def _load_fonts():
    return {
        "title": ImageFont.truetype(FONT_BOLD_PATH, 38),
        "sub": ImageFont.truetype(FONT_ITAL_PATH, 24),
        "h": ImageFont.truetype(FONT_BOLD_PATH, 26),
        "b": ImageFont.truetype(FONT_REG_PATH, 22),
        "b_bold": ImageFont.truetype(FONT_BOLD_PATH, 22),
        "sm": ImageFont.truetype(FONT_REG_PATH, 19),
        "sm_bold": ImageFont.truetype(FONT_BOLD_PATH, 19),
    }


def _draw_wrapped(draw, text, xy, font, fill, max_w, line_gap=6, align="left"):
    words = text.split(" ")
    lines = []
    cur = ""
    for w in words:
        cand = w if not cur else f"{cur} {w}"
        bbox = draw.textbbox((0, 0), cand, font=font)
        if bbox[2] - bbox[0] <= max_w:
            cur = cand
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)

    x, y = xy
    for ln in lines:
        bbox = draw.textbbox((0, 0), ln, font=font)
        lw = bbox[2] - bbox[0]
        lh = bbox[3] - bbox[1]
        dx = x + (max_w - lw) // 2 if align == "center" else x
        draw.text((dx, y), ln, font=font, fill=fill)
        y += lh + line_gap
    return y


def _arrow_right(draw, x1, y1, x2, y2, color="#C59B43", width=5):
    draw.line([(x1, y1), (x2 - 14, y2)], fill=color, width=width)
    draw.polygon([(x2, y2), (x2 - 18, y2 - 10), (x2 - 18, y2 + 10)], fill=color)


def _arrow_down(draw, x, y1, y2, color="#C59B43", width=5):
    draw.line([(x, y1), (x, y2 - 14)], fill=color, width=width)
    draw.polygon([(x, y2), (x - 10, y2 - 18), (x + 10, y2 - 18)], fill=color)


def generate_fig_1_1_customer_journey():
    """Hình 1.1: Sơ đồ Hành trình khách hàng đa kênh và ánh xạ Pipeline 5 giai đoạn."""
    W, H = 2200, 1180
    img = Image.new("RGB", (W, H), "#FFFFFF")
    draw = ImageDraw.Draw(img)
    f = _load_fonts()

    # Khung tổng
    draw.rounded_rectangle([(20, 20), (W - 20, H - 20)], radius=18, fill="#FAF6F2", outline="#C59B43", width=4)
    _draw_wrapped(
        draw,
        "HÀNH TRÌNH KHÁCH HÀNG ĐA KÊNH & ÁNH XẠ PIPELINE 5 GIAI ĐOẠN TRÊN ODOO 18 CRM",
        (60, 44), f["title"], "#5C3A21", W - 120, align="center"
    )
    _draw_wrapped(
        draw,
        "Mô hình thương mại thuần túy Trầm Hương Thanh Hằng (Không bước thu tiền ứng trước — Báo giá mô phỏng cho mục tiêu đồ án)",
        (60, 96), f["sub"], "#4D1612", W - 120, align="center"
    )

    # Tầng 1: 3 Kênh tiếp cận đầu phễu
    channels = [
        ("Kênh 1: Facebook & Zalo OA", "Tin nhắn hỏi mẫu, xem ảnh thực tế, tìm hiểu mùi hương (UTM: Facebook Ads / Zalo OA)"),
        ("Kênh 2: Website (WordPress/Woo)", "Xem 7 nhóm sản phẩm hiển thị giá \"Liên hệ\", gửi Lead Form hoặc giỏ hàng (UTM: Website Form)"),
        ("Kênh 3: Cửa hàng 64 Cộng Hòa", "Khách vãng lai & khách VIP trải nghiệm hương trầm trực tiếp tại showroom Tân Bình"),
    ]
    cw = 640
    gap = 60
    start_x = (W - (3 * cw + 2 * gap)) // 2
    for i, (ctitle, cdesc) in enumerate(channels):
        cx = start_x + i * (cw + gap)
        draw.rounded_rectangle([(cx, 155), (cx + cw, 290)], radius=14, fill="#FFFFFF", outline="#5C3A21", width=3)
        draw.rounded_rectangle([(cx, 155), (cx + cw, 202)], radius=14, fill="#5C3A21")
        draw.rectangle([(cx, 185), (cx + cw, 202)], fill="#5C3A21")
        _draw_wrapped(draw, ctitle, (cx + 16, 165), f["b_bold"], "#FFFFFF", cw - 32, align="center")
        _draw_wrapped(draw, cdesc, (cx + 20, 214), f["sm"], "#2B211E", cw - 40, align="center")
        _arrow_down(draw, cx + cw // 2, 290, 355, color="#C59B43", width=5)

    # Thanh điều phối đầu mối tập trung
    draw.rounded_rectangle([(80, 355), (W - 80, 425)], radius=12, fill="#C59B43", outline="#5C3A21", width=3)
    _draw_wrapped(
        draw,
        "TRUNG TÂM TIẾP NHẬN & PHÂN LOẠI LEAD TẬP TRUNG (Bộ phận Marketing – Nguyễn Chí Hiếu | Webhook / Chấm điểm Lead)",
        (100, 374), f["h"], "#FFFFFF", W - 200, align="center"
    )
    _arrow_down(draw, W // 2, 425, 485, color="#5C3A21", width=6)

    # Tầng 2: 5 Giai đoạn Kanban Pipeline
    stages = [
        ("1. Mới tiếp nhận", "Tiếp nhận Lead từ Web/FB/Zalo/Cửa hàng; gắn thẻ phân khúc (Sỉ / VIP / Lẻ) & nguồn UTM.", "Marketing -> Chia Đội Sales"),
        ("2. Đang tư vấn", "Thẩm định nhu cầu hương vị, kích thước, mục đích biếu tặng; gợi ý SKU (SP-...) phù hợp.", "Đội Sỉ B2B / Đội Lẻ & VIP"),
        ("3. Đã gửi báo giá", "Lập Quotation chuẩn (đơn giá giả định mô phỏng), xuất PDF gửi qua Gmail SMTP.", "Odoo Sales + Gmail SMTP"),
        ("4. Thương lượng", "Đàm phán chiết khấu theo sản lượng (Sỉ) hoặc quà tặng đi kèm; ghi Log Note chi tiết.", "Hoạt động & Theo dõi SLA"),
        ("5. Chốt đơn (Won)", "Xác nhận Sales Order, xuất Hóa đơn & thanh toán chuẩn. Chuyển CSKH sau bán & Upsell.", "Kinh doanh -> CSKH (An/Phúc)"),
    ]
    sw = 382
    sgap = 28
    sx0 = (W - (5 * sw + 4 * sgap)) // 2
    for idx, (st_title, st_body, st_foot) in enumerate(stages):
        sx = sx0 + idx * (sw + sgap)
        sy = 485
        sh = 340
        fill_hdr = "#5C3A21" if idx < 4 else "#4D1612"
        draw.rounded_rectangle([(sx, sy), (sx + sw, sy + sh)], radius=14, fill="#FFFFFF", outline=fill_hdr, width=3)
        draw.rounded_rectangle([(sx, sy), (sx + sw, sy + 56)], radius=14, fill=fill_hdr)
        draw.rectangle([(sx, sy + 40), (sx + sw, sy + 56)], fill=fill_hdr)
        _draw_wrapped(draw, st_title, (sx + 10, sy + 14), f["b_bold"], "#FFFFFF", sw - 20, align="center")
        _draw_wrapped(draw, st_body, (sx + 18, sy + 76), f["sm"], "#2B211E", sw - 36, align="left")
        draw.line([(sx + 16, sy + 265), (sx + sw - 16, sy + 265)], fill="#D9CBBF", width=2)
        _draw_wrapped(draw, st_foot, (sx + 12, sy + 278), f["sm_bold"], "#5C3A21", sw - 24, align="center")
        if idx < 4:
            _arrow_right(draw, sx + sw + 2, sy + 165, sx + sw + sgap - 2, sy + 165, color="#C59B43", width=5)

    # Tầng 3: Rẽ nhánh Lost Reasons & Hậu mãi / CLV
    draw.rounded_rectangle([(80, 885), (1040, 1120)], radius=14, fill="#FFF8F6", outline="#4D1612", width=3)
    _draw_wrapped(draw, "NHÁNH RỚT ĐƠN – GHI NHẬN LOST REASONS (Tái kích hoạt sau 30–60 ngày)", (100, 905), f["h"], "#4D1612", 920)
    _draw_wrapped(
        draw,
        "• Giá cao / Vượt ngân sách  • Không đủ số lượng hàng sỉ / Thời gian giao lâu  • Khách chọn đối thủ\n=> Chuẩn hóa dữ liệu Lost Deals để Ngụy Trọng Phúc lập lịch chăm sóc tái kích hoạt.",
        (105, 962), f["b"], "#2B211E", 910
    )
    _arrow_down(draw, 560, 825, 885, color="#4D1612", width=5)

    draw.rounded_rectangle([(1120, 885), (W - 80, 1120)], radius=14, fill="#FFFFFF", outline="#5C3A21", width=3)
    _draw_wrapped(draw, "HẬU MÃI, CHĂM SÓC VIP & ĐO LƯỜNG ABC / CLV", (1140, 905), f["h"], "#5C3A21", W - 1240)
    _draw_wrapped(
        draw,
        "• Nhắc tái mua nhang trầm (30–45 ngày), bảo dưỡng chuỗi hạt định kỳ, Upsell combo quà biếu.\n• Ghi nhận chi phí hoạt động (ABC) từ Mail Activity & tính Giá trị vòng đời (CLV) theo 3 phân khúc.",
        (1145, 962), f["b"], "#2B211E", W - 1250
    )
    _arrow_down(draw, 1640, 825, 885, color="#5C3A21", width=5)

    buf = io.BytesIO()
    img.save(buf, format="PNG", dpi=(300, 300))
    return buf.getvalue()


def generate_fig_1_2_pain_points():
    """Hình 1.2: Sơ đồ đối chiếu 4 Nỗi đau cốt lõi và cơ chế giải quyết trên Odoo 18 CRM."""
    W, H = 2200, 1160
    img = Image.new("RGB", (W, H), "#FFFFFF")
    draw = ImageDraw.Draw(img)
    f = _load_fonts()

    draw.rounded_rectangle([(20, 20), (W - 20, H - 20)], radius=18, fill="#FAF6F2", outline="#C59B43", width=4)
    _draw_wrapped(
        draw,
        "MA TRẬN ĐỐI CHIẾU 4 \"NỖI ĐAU\" CỐT LÕI HIỆN TRẠNG & GIẢI PHÁP ODOO 18 CRM",
        (60, 44), f["title"], "#5C3A21", W - 120, align="center"
    )
    _draw_wrapped(
        draw,
        "Chuyển đổi từ quản lý thủ công rời rạc sang vận hành dữ liệu tập trung tại Trầm Hương Thanh Hằng",
        (60, 96), f["sub"], "#4D1612", W - 120, align="center"
    )

    # Tiêu đề 2 cột lớn
    draw.rounded_rectangle([(70, 155), (1010, 215)], radius=10, fill="#4D1612")
    _draw_wrapped(draw, "HIỆN TRẠNG VẬN HÀNH & 4 NỖI ĐAU CỐT LÕI", (80, 170), f["h"], "#FFFFFF", 920, align="center")

    draw.rounded_rectangle([(1190, 155), (W - 70, 215)], radius=10, fill="#5C3A21")
    _draw_wrapped(draw, "CƠ CHẾ GIẢI QUYẾT TRÊN ODOO 18 COMMUNITY", (1200, 170), f["h"], "#FFFFFF", W - 1280, align="center")

    pairs = [
        (
            "1. Rơi rớt & phân mảnh đầu mối đa kênh",
            "Tin nhắn từ Facebook, Zalo, Form Website và khách cửa hàng nằm rải rác trên thiết bị cá nhân; không phân biệt được nguồn UTM dẫn đến sót tư vấn và trùng lặp tiếp cận.",
            "Tập trung hóa Lead đa kênh + Chấm điểm & UTM",
            "Bật Leads & Pipeline, chuẩn hóa tham số UTM (FB Ads, Zalo OA, Website Form, Google Search), kết nối Webhook WordPress/WooCommerce & Module MXH (A4.9.1) phân bổ tự động về 2 Đội Sales."
        ),
        (
            "2. Giá \"Liên hệ\" gây đứt gãy lịch sử báo giá",
            "Do đặc thù trầm hương hiển thị giá \"Liên hệ\", nhân viên báo giá tự do qua chat mà không lưu phiên bản; khi khách sỉ hoặc VIP hỏi lại sau vài tuần thì mất dấu mức chiết khấu cũ.",
            "Chuẩn hóa Catalog 36 SKU & Báo giá PDF qua SMTP",
            "Quản lý tập trung 36 SKU (SP-...) với giá giả định mô phỏng phục vụ đồ án; tạo Quotation gắn liền thẻ Opportunity ([CH-...]), gửi PDF mẫu Bold qua Gmail SMTP và lưu toàn bộ Chatter Log Note."
        ),
        (
            "3. Không đo lường được lý do mất đơn (Lost Reasons)",
            "Các cơ hội không chốt bị bỏ quên trong tin nhắn cũ; quản lý không biết tỷ lệ chuyển đổi theo từng giai đoạn hay lý do thua đơn (giá cao, thiếu hàng sỉ hay chọn đối thủ).",
            "Pipeline 5 giai đoạn & 03 Lost Reasons đặc thù",
            "Theo dõi tỷ lệ chuyển đổi trên Kanban 5 cột, bắt buộc chọn Lost Reason chuẩn khi đánh dấu Lost và khai thác biểu đồ Pivot/Bar/Pie (A4.6) để tái kích hoạt Lost Deals đúng thời điểm."
        ),
        (
            "4. Chưa tính được chi phí ABC & giá trị vòng đời CLV",
            "Không ghi nhận thời lượng tư vấn, gửi mẫu, đóng gói và CSKH theo từng khách nên không biết chi phí phục vụ thực tế (ABC) và mức sinh lời dài hạn (CLV) giữa Sỉ, VIP và Lẻ.",
            "Ghi nhận Mail Activity & Module Báo cáo ABC / CLV",
            "Số hóa lịch hẹn chăm sóc (Activities) theo từng phân khúc KH-001..KH-018; tự động hóa công thức tính ABC & CLV theo 3 phân khúc qua Module Báo cáo (A4.5 & A4.9.2)."
        ),
    ]

    y = 240
    box_h = 205
    gap_y = 22
    for left_t, left_b, right_t, right_b in pairs:
        draw.rounded_rectangle([(70, y), (1010, y + box_h)], radius=12, fill="#FFFFFF", outline="#4D1612", width=3)
        _draw_wrapped(draw, left_t, (95, y + 16), f["h"], "#4D1612", 890)
        _draw_wrapped(draw, left_b, (95, y + 58), f["b"], "#2B211E", 890)

        _arrow_right(draw, 1025, y + box_h // 2, 1175, y + box_h // 2, color="#C59B43", width=7)

        draw.rounded_rectangle([(1190, y), (W - 70, y + box_h)], radius=12, fill="#FFFFFF", outline="#5C3A21", width=3)
        _draw_wrapped(draw, right_t, (1215, y + 16), f["h"], "#5C3A21", W - 1310)
        _draw_wrapped(draw, right_b, (1215, y + 58), f["b"], "#2B211E", W - 1310)
        y += box_h + gap_y

    buf = io.BytesIO()
    img.save(buf, format="PNG", dpi=(300, 300))
    return buf.getvalue()


def generate_fig_1_3_architecture():
    """Hình 1.3: Kiến trúc tách môi trường Docker Odoo 18 Community & tích hợp mở rộng."""
    W, H = 2200, 1220
    img = Image.new("RGB", (W, H), "#FFFFFF")
    draw = ImageDraw.Draw(img)
    f = _load_fonts()

    draw.rounded_rectangle([(20, 20), (W - 20, H - 20)], radius=18, fill="#FAF6F2", outline="#C59B43", width=4)
    _draw_wrapped(
        draw,
        "KIẾN TRÚC TÁCH MÔI TRƯỜNG ODOO 18 COMMUNITY (LGPL-3 / DOCKER) & TÍCH HỢP MỞ RỘNG",
        (60, 44), f["title"], "#5C3A21", W - 120, align="center"
    )
    _draw_wrapped(
        draw,
        "Chiến lược \"Chung 1 Case Study & Master Data – Tách 2 Môi Trường Odoo\" phục vụ API/Webhook, WordPress & Custom Addons",
        (60, 96), f["sub"], "#4D1612", W - 120, align="center"
    )

    # Khối trái: Môi trường ERP (giữ nguyên cho môn ERP)
    draw.rounded_rectangle([(60, 165), (670, 560)], radius=14, fill="#FFFFFF", outline="#8C7B70", width=3)
    draw.rounded_rectangle([(60, 165), (670, 225)], radius=14, fill="#8C7B70")
    draw.rectangle([(60, 205), (670, 225)], fill="#8C7B70")
    _draw_wrapped(draw, "MÔI TRƯỜNG ERP (ODOO EDU SAAS)", (75, 180), f["h"], "#FFFFFF", 580, align="center")
    _draw_wrapped(
        draw,
        "• Phiên bản: Odoo Enterprise Edu (SaaS).\n• Mục đích: Bảo vệ đồ án ERP (P00040, S01143, POS, Kho & Kế toán).\n• Giới hạn: Không cho phép mount ./addons Python tùy chỉnh hay mở port DB.\n• Vai trò với CRM: Nguồn Master Data gốc (36 SKU, 11 danh mục TH - ..., 6 ĐVT, KH-001..KH-006).",
        (85, 245), f["b"], "#2B211E", 560
    )

    # Mũi tên đồng bộ Excel Master Data sang phải
    _arrow_right(draw, 675, 360, 795, 360, color="#C59B43", width=6)
    _draw_wrapped(draw, "Xuất/Nhập\nMaster Data\n(36 SKU)", (670, 275), f["sm_bold"], "#5C3A21", 130, align="center")

    # Khối phải lớn: Môi trường CRM chính thức (Docker + Cloudflare Tunnel)
    draw.rounded_rectangle([(800, 165), (W - 60, 885)], radius=16, fill="#FFFFFF", outline="#5C3A21", width=4)
    draw.rounded_rectangle([(800, 165), (W - 60, 230)], radius=16, fill="#5C3A21")
    draw.rectangle([(800, 210), (W - 60, 230)], fill="#5C3A21")
    _draw_wrapped(
        draw,
        "MÔI TRƯỜNG CRM CHÍNH THỨC: ODOO 18 COMMUNITY (GNU LGPL-3) – DOCKER COMPOSE",
        (820, 182), f["h"], "#FFFFFF", W - 900, align="center"
    )

    # Tầng Cloudflare Tunnel
    draw.rounded_rectangle([(840, 255), (W - 100, 330)], radius=10, fill="#FAF6F2", outline="#C59B43", width=3)
    _draw_wrapped(
        draw,
        "Cloudflare Named Tunnel HTTPS (proxy_mode = True)  |  https://odoo.tramhuongthanhhang.me  ->  localhost:8069",
        (860, 278), f["b_bold"], "#5C3A21", W - 980, align="center"
    )

    # 3 Hộp bên trong Odoo Container
    in_boxes = [
        ("5 Phân hệ Cốt lõi (Standard)", "CRM (Leads & Pipeline 5 cột), Sales, Invoicing, Contacts, Employees.\nCSDL: crm_thanhhang (18 KH, 21 CH-...)."),
        ("Module A4.9.1 (./addons)", "Chức năng CRM mở rộng: Lưu lịch sử tương tác MXH, chấm điểm Lead & Controller Webhook WP/Woo."),
        ("Module A4.9.2 (./addons)", "Báo cáo quản trị: Tính tự động Chi phí hoạt động (ABC) & Giá trị vòng đời (CLV) theo 3 phân khúc."),
    ]
    bw = 395
    bgap = 27
    bx0 = 840
    for idx, (bt, bb) in enumerate(in_boxes):
        bx = bx0 + idx * (bw + bgap)
        draw.rounded_rectangle([(bx, 360), (bx + bw, 575)], radius=12, fill="#FAF6F2", outline="#5C3A21", width=2)
        _draw_wrapped(draw, bt, (bx + 15, 376), f["b_bold"], "#4D1612", bw - 30, align="center")
        _draw_wrapped(draw, bb, (bx + 18, 422), f["sm"], "#2B211E", bw - 36)

    # Tầng DB & SMTP
    draw.rounded_rectangle([(840, 610), (1460, 735)], radius=12, fill="#FFFFFF", outline="#5C3A21", width=2)
    _draw_wrapped(draw, "Container: postgres:16 (odoo_crm_db)", (860, 626), f["b_bold"], "#5C3A21", 580)
    _draw_wrapped(draw, "Lưu trữ bền vững volume odoo-db-data; toàn quyền truy vấn kiểm định & sao lưu.", (860, 666), f["sm"], "#2B211E", 580)

    draw.rounded_rectangle([(1490, 610), (W - 100, 735)], radius=12, fill="#FFFFFF", outline="#5C3A21", width=2)
    _draw_wrapped(draw, "Cổng Giao tiếp & Email (SMTP / JSON-RPC)", (1510, 626), f["b_bold"], "#5C3A21", W - 1630)
    _draw_wrapped(draw, "Gmail SMTP gửi báo giá PDF (App Password); Endpoint /jsonrpc & /xmlrpc xác thực API Key.", (1510, 666), f["sm"], "#2B211E", W - 1630)

    # Ghi chú quyền LGPL-3
    draw.rounded_rectangle([(840, 765), (W - 100, 855)], radius=10, fill="#FFF8EC", outline="#C59B43", width=2)
    _draw_wrapped(
        draw,
        "Lợi thế giấy phép GNU LGPL-3: Miễn phí bản quyền vĩnh viễn; cho phép phát triển module Python độc lập trong ./addons kế thừa ORM chuẩn (crm.lead, res.partner, sale.order) mà không làm biến đổi mã nguồn lõi.",
        (860, 782), f["sm_bold"], "#4D1612", W - 980
    )

    # Khối dưới trái & dưới phải: Các hệ thống ngoại vi kết nối vào Odoo CRM
    ext_boxes = [
        ("WordPress + WooCommerce (A4.8)", "Trưng bày mẫu trầm (giá \"Liên hệ\"); Lead Form WP & Webhook WooCommerce tự đẩy Lead/Đơn về Odoo qua HTTPS."),
        ("Postman / Python JSON-RPC (A4.7)", "Thực hành tích hợp API theo phân quyền 4 User (crm.lead, product.template, res.partner, sale.order)."),
        ("4 Nhân sự & 3 Phòng ban (RBAC)", "Ban Quản lý (Tài) – Marketing (Hiếu) – Kinh doanh & CSKH (An, Phúc) truy cập đa thiết bị qua HTTPS."),
    ]
    ew = 655
    egap = 55
    ex0 = 60
    for idx, (et, eb) in enumerate(ext_boxes):
        ex = ex0 + idx * (ew + egap)
        draw.rounded_rectangle([(ex, 955), (ex + ew, 1140)], radius=12, fill="#FFFFFF", outline="#C59B43", width=3)
        _draw_wrapped(draw, et, (ex + 18, 972), f["b_bold"], "#5C3A21", ew - 36, align="center")
        _draw_wrapped(draw, eb, (ex + 20, 1016), f["sm"], "#2B211E", ew - 40, align="center")
        _arrow_down(draw, ex + ew // 2, 955, 895, color="#5C3A21", width=5)

    buf = io.BytesIO()
    img.save(buf, format="PNG", dpi=(300, 300))
    return buf.getvalue()


# ==============================================================================
# 5. XÂY DỰNG TRANG BÌA, MỤC LỤC & TOÀN BỘ NỘI DUNG CHƯƠNG A4.1
# ==============================================================================
def extract_uit_logo():
    with zipfile.ZipFile(TEMPLATE_PATH, "r") as z:
        return z.read("word/media/image1.jpeg")


def build_cover_page(doc):
    """Trang bìa chuẩn UIT (khớp Template-5(1).docx) với bảng màu Trầm Hương Thanh Hằng."""
    def center_line(text, size_pt=14, bold=True, italic=False, color=RGB_TEXT, before=0, after=3, line=1.15):
        p = doc.add_paragraph()
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(before)
        p.paragraph_format.space_after = Pt(after)
        p.paragraph_format.line_spacing = line
        r = p.add_run(text)
        format_run(r, size_pt=size_pt, bold=bold, italic=italic, color=color)
        return p

    center_line("ĐẠI HỌC QUỐC GIA THÀNH PHỐ HỒ CHÍ MINH", size_pt=13.5, bold=True, color=RGB_PRIMARY, after=2)
    center_line("TRƯỜNG ĐẠI HỌC CÔNG NGHỆ THÔNG TIN", size_pt=14, bold=True, color=RGB_PRIMARY, after=2)
    center_line("KHOA HỆ THỐNG THÔNG TIN", size_pt=13.5, bold=True, color=RGB_SUB_DARK, after=6)

    # Thanh kẻ ngắn trang trí dưới tên khoa
    p_hr = doc.add_paragraph()
    p_hr.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_hr.paragraph_format.space_before = Pt(0)
    p_hr.paragraph_format.space_after = Pt(12)
    r_hr = p_hr.add_run("────────────────────────")
    format_run(r_hr, size_pt=12, bold=True, color=RGB_ACCENT)

    # Logo UIT từ Template-5(1).docx
    logo_bytes = extract_uit_logo()
    p_logo = doc.add_paragraph()
    p_logo.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_logo.paragraph_format.space_before = Pt(4)
    p_logo.paragraph_format.space_after = Pt(14)
    p_logo.add_run().add_picture(io.BytesIO(logo_bytes), width=Cm(3.4))

    center_line("BÁO CÁO ĐỒ ÁN MÔN HỌC", size_pt=13, bold=True, color=RGB_SUB_DARK, after=4)
    center_line("QUẢN TRỊ QUAN HỆ KHÁCH HÀNG VÀ NHÀ CUNG CẤP", size_pt=16, bold=True, color=RGB_PRIMARY, after=4)
    center_line("LỚP: EC213.R12  –  NHÓM 06", size_pt=13, bold=True, color=RGB_ACCENT, after=14)

    # Hộp tên đề tài & tiêu chí A4.1
    tbl_title = doc.add_table(rows=1, cols=1)
    tbl_title.alignment = WD_TABLE_ALIGNMENT.CENTER
    tblPr = tbl_title._tbl.tblPr
    tblLayout = OxmlElement("w:tblLayout")
    tblLayout.set(qn("w:type"), "fixed")
    tblPr.append(tblLayout)
    tblW = OxmlElement("w:tblW")
    tblW.set(qn("w:w"), str(CONTENT_WIDTH_DXA))
    tblW.set(qn("w:type"), "dxa")
    tblPr.append(tblW)
    tblGrid = tbl_title._tbl.tblGrid
    for ch in list(tblGrid):
        tblGrid.remove(ch)
    gc = OxmlElement("w:gridCol")
    gc.set(qn("w:w"), str(CONTENT_WIDTH_DXA))
    tblGrid.append(gc)

    c_title = tbl_title.rows[0].cells[0]
    set_cell_width_dxa(c_title, CONTENT_WIDTH_DXA)
    set_cell_shading(c_title, HEX_BG_WARM)
    set_cell_margins(c_title, top=160, bottom=160, left=200, right=200)
    set_cell_borders(
        c_title,
        {
            "top": ("single", "18", HEX_ACCENT),
            "bottom": ("single", "18", HEX_ACCENT),
            "left": ("single", "6", HEX_PRIMARY),
            "right": ("single", "6", HEX_PRIMARY),
        },
    )
    pt1 = c_title.paragraphs[0]
    pt1.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pt1.paragraph_format.space_before = Pt(0)
    pt1.paragraph_format.space_after = Pt(8)
    pt1.paragraph_format.line_spacing = 1.25
    rt1 = pt1.add_run(
        "TRIỂN KHAI HỆ THỐNG QUẢN TRỊ QUAN HỆ KHÁCH HÀNG (CRM)\n"
        "TRÊN NỀN TẢNG ODOO 18 COMMUNITY CHO TRẦM HƯƠNG THANH HẰNG"
    )
    format_run(rt1, size_pt=14, bold=True, color=RGB_PRIMARY)

    pt2 = c_title.add_paragraph()
    pt2.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pt2.paragraph_format.space_before = Pt(0)
    pt2.paragraph_format.space_after = Pt(0)
    pt2.paragraph_format.line_spacing = 1.2
    rt2 = pt2.add_run("CHƯƠNG 1 (TIÊU CHÍ A4.1): CASE STUDY DOANH NGHIỆP THEO GÓC NHÌN CRM")
    format_run(rt2, size_pt=12.5, bold=True, color=RGB_SUB_DARK)

    # Khoảng cách trước khối GVHD & danh sách nhóm
    center_line("Giảng viên hướng dẫn: ThS. Văn Đức Sơn Hà", size_pt=13, bold=True, color=RGB_TEXT, before=16, after=8)

    # Bảng thành viên Nhóm 06 trên trang bìa
    p_lbl = doc.add_paragraph()
    p_lbl.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_lbl.paragraph_format.space_before = Pt(2)
    p_lbl.paragraph_format.space_after = Pt(6)
    r_lbl = p_lbl.add_run("Danh sách thành viên thực hiện – Nhóm 06:")
    format_run(r_lbl, size_pt=12, bold=True, italic=True, color=RGB_PRIMARY)

    cov_w = [750, 2600, 1450, 4271]
    cov_tbl = doc.add_table(rows=5, cols=4)
    cov_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    c_tblPr = cov_tbl._tbl.tblPr
    cl = OxmlElement("w:tblLayout")
    cl.set(qn("w:type"), "fixed")
    c_tblPr.append(cl)
    cw_el = OxmlElement("w:tblW")
    cw_el.set(qn("w:w"), str(CONTENT_WIDTH_DXA))
    cw_el.set(qn("w:type"), "dxa")
    c_tblPr.append(cw_el)
    cg = cov_tbl._tbl.tblGrid
    for ch in list(cg):
        cg.remove(ch)
    for w in cov_w:
        gcol = OxmlElement("w:gridCol")
        gcol.set(qn("w:w"), str(w))
        cg.append(gcol)

    cov_headers = ["STT", "Họ và tên sinh viên", "MSSV", "Vai trò & Phòng ban vận hành Odoo CRM"]
    cov_rows = [
        ["1", "La Vi Nhân Tài (Nhóm trưởng)", "24521546", "Ban Quản lý & Hệ thống (Administrator, Hạ tầng, A4.8)"],
        ["2", "Nguyễn Chí Hiếu", "24520499", "Bộ phận Marketing & Tiếp nhận Lead (UTM, BPMN, A4.9.1)"],
        ["3", "Chu Huỳnh Khánh An", "24520038", "Bộ phận Kinh doanh & CSKH (Chăm sóc VIP, A4.1, A4.6)"],
        ["4", "Ngụy Trọng Phúc", "24521383", "Bộ phận Kinh doanh & CSKH (Báo giá, ABC/CLV, A4.9.2)"],
    ]
    for ci, ht in enumerate(cov_headers):
        cell = cov_tbl.rows[0].cells[ci]
        set_cell_width_dxa(cell, cov_w[ci])
        set_cell_shading(cell, HEX_PRIMARY)
        set_cell_margins(cell, top=70, bottom=70, left=80, right=80)
        set_cell_borders(cell, {
            "top": ("single", "6", HEX_PRIMARY),
            "bottom": ("single", "8", HEX_ACCENT),
            "left": ("single", "4", HEX_PRIMARY),
            "right": ("single", "4", HEX_PRIMARY),
        })
        p = cell.paragraphs[0]
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        format_run(p.add_run(ht), size_pt=10.5, bold=True, color=RGB_WHITE)

    for ri, rdata in enumerate(cov_rows):
        bg = HEX_WHITE if ri % 2 == 0 else HEX_BG_WARM
        for ci, val in enumerate(rdata):
            cell = cov_tbl.rows[ri + 1].cells[ci]
            set_cell_width_dxa(cell, cov_w[ci])
            set_cell_shading(cell, bg)
            set_cell_margins(cell, top=60, bottom=60, left=80, right=80)
            set_cell_borders(cell, {
                "top": ("single", "4", HEX_BORDER),
                "bottom": ("single", "6", HEX_PRIMARY) if ri == 3 else ("single", "4", HEX_BORDER),
                "left": ("single", "4", HEX_BORDER),
                "right": ("single", "4", HEX_BORDER),
            })
            p = cell.paragraphs[0]
            p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER if ci in (0, 2) else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            format_run(p.add_run(val), size_pt=10.5, bold=(ci == 1), color=RGB_TEXT)

    center_line("TP. Hồ Chí Minh, tháng 12 năm 2026", size_pt=12.5, bold=True, italic=True, color=RGB_PRIMARY, before=22, after=0)
    doc.add_page_break()


def build_toc_and_lists_page(doc):
    """Trang 2: Mục lục động và Danh mục Bảng biểu – Hình vẽ."""
    p_toc = doc.add_paragraph()
    p_toc.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_toc.paragraph_format.space_before = Pt(0)
    p_toc.paragraph_format.space_after = Pt(6)
    set_paragraph_bottom_border(p_toc, color_hex=HEX_ACCENT, sz="12", space="3")
    format_run(p_toc.add_run("MỤC LỤC"), size_pt=14, bold=True, color=RGB_PRIMARY)

    add_field_toc(doc)

    # Danh mục Bảng biểu
    p_lt = doc.add_paragraph()
    p_lt.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_lt.paragraph_format.space_before = Pt(8)
    p_lt.paragraph_format.space_after = Pt(3)
    set_paragraph_bottom_border(p_lt, color_hex=HEX_ACCENT, sz="6", space="2")
    format_run(p_lt.add_run("DANH MỤC BẢNG BIỂU"), size_pt=12.5, bold=True, color=RGB_PRIMARY)

    tables_list = [
        ("Bảng 1.1:", "Hồ sơ tổng quan Cơ sở kinh doanh Trầm Hương Thanh Hằng và hạ tầng CRM"),
        ("Bảng 1.2:", "Danh mục 7 nhóm sản phẩm thương mại, ánh xạ danh mục Odoo, SKU và khung giá giả định mô phỏng"),
        ("Bảng 1.3:", "Đặc thù vận hành, hành vi khách hàng và tham số UTM trên 3 kênh phân phối"),
        ("Bảng 1.4:", "Cơ cấu 3 phòng ban, định biên 4 nhân sự vận hành và ma trận phân quyền RBAC trên Odoo 18"),
        ("Bảng 1.5:", "So sánh đa chiều 3 phân khúc khách hàng mục tiêu của Trầm Hương Thanh Hằng"),
        ("Bảng 1.6:", "Đặc tả 5 chặng Hành trình khách hàng (Customer Journey) và điểm nghẽn hiện trạng"),
        ("Bảng 1.7:", "So sánh kiến trúc giữa Môi trường ERP (Odoo Edu) và Môi trường CRM độc lập (Odoo 18 Community)"),
        ("Bảng 1.8:", "Ma trận xác định phạm vi triển khai: Trong phạm vi (In-scope) và Ngoài phạm vi (Out-of-scope)"),
    ]
    for lbl, desc in tables_list:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(1.5)
        p.paragraph_format.line_spacing = 1.1
        p.paragraph_format.left_indent = Cm(0.35)
        format_run(p.add_run(f"{lbl} "), size_pt=10.5, bold=True, color=RGB_PRIMARY)
        format_run(p.add_run(desc), size_pt=10.5, color=RGB_TEXT)

    # Danh mục Hình vẽ
    p_lf = doc.add_paragraph()
    p_lf.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_lf.paragraph_format.space_before = Pt(8)
    p_lf.paragraph_format.space_after = Pt(3)
    set_paragraph_bottom_border(p_lf, color_hex=HEX_ACCENT, sz="6", space="2")
    format_run(p_lf.add_run("DANH MỤC HÌNH VẼ & SƠ ĐỒ"), size_pt=12.5, bold=True, color=RGB_PRIMARY)

    figs_list = [
        ("Hình 1.1:", "Sơ đồ Hành trình khách hàng đa kênh và ánh xạ Pipeline 5 giai đoạn trên Odoo 18 CRM"),
        ("Hình 1.2:", "Ma trận đối chiếu 4 \"Nỗi đau\" cốt lõi hiện trạng và cơ chế giải quyết trên Odoo 18 CRM"),
        ("Hình 1.3:", "Kiến trúc tách môi trường Odoo 18 Community (LGPL-3 / Docker) và tích hợp mở rộng"),
    ]
    for lbl, desc in figs_list:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(1.5)
        p.paragraph_format.line_spacing = 1.1
        p.paragraph_format.left_indent = Cm(0.35)
        format_run(p.add_run(f"{lbl} "), size_pt=10.5, bold=True, color=RGB_PRIMARY)
        format_run(p.add_run(desc), size_pt=10.5, color=RGB_TEXT)

    doc.add_page_break()


def build_chapter_a4_1(doc, bullet_num_id):
    """Soạn thảo đầy đủ nội dung Chương 1 (Tiêu chí A4.1) sâu sắc, học thuật và bám sát dữ liệu thực tế."""

    add_h1(doc, "CHƯƠNG 1. CASE STUDY DOANH NGHIỆP THEO GÓC NHÌN CRM: CƠ SỞ KINH DOANH TRẦM HƯƠNG THANH HẰNG")

    add_body_p(doc, [
        "Trong bối cảnh thị trường vật phẩm phong thủy, hương liệu tự nhiên và quà tặng thủ công mỹ nghệ cao cấp tại Việt Nam ngày càng cạnh tranh về niềm tin xuất xứ và chất lượng dịch vụ, việc chuyển dịch từ phương thức ghi chép đơn hàng rời rạc sang mô hình Quản trị Quan hệ Khách hàng (Customer Relationship Management – CRM) dựa trên dữ liệu trở thành yêu cầu sống còn đối với các doanh nghiệp thương mại chuyên biệt. Chương 1 trình bày toàn diện hồ sơ Case Study của ",
        ("Cơ sở kinh doanh Trầm Hương Thanh Hằng", True, False, RGB_PRIMARY),
        " dưới lăng kính CRM: từ mô hình thương mại thuần túy 7 nhóm sản phẩm trầm hương và gỗ quý, cấu trúc phân phối đa kênh, cơ cấu nhân sự vận hành, phân tích sâu 3 phân khúc khách hàng mục tiêu, giải phẫu hành trình khách hàng cùng 4 \"nỗi đau\" quản trị cốt lõi, đến việc xác lập mục tiêu, phạm vi và cơ sở kiến trúc lựa chọn nền tảng mã nguồn mở ",
        ("Odoo 18 Community (giấy phép GNU LGPL-3)", True, False, RGB_PRIMARY),
        "."
    ])

    add_callout_box(
        doc,
        "TUYÊN BỐ NGUYÊN TẮC PHẠM VI & TÍNH TRUNG THỰC DỮ LIỆU CỦA BÁO CÁO (TIÊU CHÍ A4.1)",
        [
            ("1. Mô hình thương mại thuần túy: ",
             "Trầm Hương Thanh Hằng hoạt động hoàn toàn theo phương thức nhập sản phẩm hoàn thiện từ nhà cung cấp và phân phối bán buôn/bán lẻ đa kênh đối với 7 nhóm sản phẩm trầm hương và gỗ quý. Đồ án giữ nguyên ranh giới thương mại và tuyệt đối không mở rộng sang hoạt động chế biến hay biến đổi nguyên vật liệu."),
            ("2. Quy trình bán hàng thanh toán chuẩn: ",
             "Luồng chuyển đổi nghiệp vụ đi thẳng từ Tiếp nhận đầu mối (Lead/Opportunity) → Tư vấn thẩm định → Báo giá (Quotation) → Xác nhận Đơn bán hàng (Sales Order) → Xuất Hóa đơn và Thanh toán chuẩn, không cấu hình bất kỳ nghiệp vụ thu khoản tạm ứng trước của khách hàng."),
            ("3. Giá giả định mô phỏng phục vụ đồ án: ",
             "Do trang web trưng bày thực tế của Trầm Hương Thanh Hằng áp dụng cơ chế hiển thị giá \"Liên hệ\" nhằm bảo toàn biên lợi nhuận sỉ và tư vấn theo chất lượng phôi trầm thực tế, mọi đơn giá bán (list_price), giá vốn, giá trị đơn hàng kỳ vọng và chi phí chăm sóc được trình bày trong báo cáo cũng như nhập trên hệ thống Odoo crm_thanhhang đều là giá giả định mô phỏng phục vụ đồ án."),
        ],
        accent_hex=HEX_SUB_DARK,
        fill_hex=HEX_BG_WARM,
    )

    # --------------------------------------------------------------------------
    # 1.1. TỔNG QUAN VỀ CƠ SỞ KINH DOANH TRẦM HƯƠNG THANH HẰNG
    # --------------------------------------------------------------------------
    add_h2(doc, "1.1. Tổng quan về Cơ sở kinh doanh Trầm Hương Thanh Hằng")

    add_h3(doc, "1.1.1. Hồ sơ doanh nghiệp, định vị thương hiệu và mô hình kinh doanh thương mại thuần túy")
    add_body_p(doc, [
        ("Cơ sở kinh doanh Trầm Hương Thanh Hằng", True, False, RGB_PRIMARY),
        " đặt trụ sở và cửa hàng trưng bày chính tại ",
        ("số 64 Cộng Hòa, Phường 4, Quận Tân Bình, Thành phố Hồ Chí Minh", True, False, RGB_TEXT),
        ". Doanh nghiệp chuyên kinh doanh thương mại các dòng sản phẩm trầm hương thiên nhiên, nhang sạch, vật phẩm phong thủy gỗ quý (tử đàn, gỗ sưa) và phụ kiện thưởng trầm. Xét theo đặc trưng ngành hàng, sản phẩm trầm hương thuộc nhóm hàng hóa có ",
        ("giá trị niềm tin cao (high-trust goods)", False, True, RGB_TEXT),
        ": người mua không chỉ đánh giá qua hình ảnh trực tuyến mà còn đòi hỏi thông tin minh bạch về mùi hương, độ tuổi trầm, nguồn gốc xuất xứ, kích thước hạt hoặc sự tương hợp phong thủy trước khi ra quyết định chi trả."
    ])
    add_body_p(doc, [
        "Về mặt tổ chức chuỗi cung ứng, Trầm Hương Thanh Hằng vận hành theo ",
        ("mô hình thương mại thuần túy (Pure Trading / Merchandising)", True, False, RGB_PRIMARY),
        ": doanh nghiệp làm việc trực tiếp với các nhà cung cấp và đối tác phân phối nguồn hàng uy tín để nhập các thành phẩm đã hoàn thiện quy cách đóng gói, sau đó thực hiện kiểm định chất lượng đầu vào, định vị thương hiệu, tư vấn chuyên sâu và phân phối ra thị trường qua mạng lưới đa kênh. Mô hình này giúp cơ sở tập trung toàn bộ nguồn lực vào hai năng lực cốt lõi là ",
        ("quản trị trải nghiệm tư vấn khách hàng", True, False, RGB_TEXT),
        " và ",
        ("tối ưu hiệu suất chuyển đổi đa kênh", True, False, RGB_TEXT),
        "."
    ])

    add_table_caption(doc, "Bảng 1.1", "Hồ sơ tổng quan Cơ sở kinh doanh Trầm Hương Thanh Hằng và hạ tầng CRM")
    add_styled_table(
        doc,
        headers=["Hạng mục thông tin", "Thông số chuẩn hóa của Case Study & Hệ thống triển khai"],
        rows=[
            ["Tên doanh nghiệp Case Study", "Cơ sở kinh doanh Trầm Hương Thanh Hằng"],
            ["Địa chỉ cửa hàng (Showroom)", "64 Cộng Hòa, Phường 4, Quận Tân Bình, TP. Hồ Chí Minh (SĐT: 0824656747)"],
            ["Loại hình & Mô hình kinh doanh", "Thương mại thuần túy – nhập thành phẩm hoàn thiện từ nhà cung cấp và phân phối đa kênh (Showroom, Website, Facebook/Zalo)"],
            ["Quy mô danh mục chuẩn hóa", "7 nhóm sản phẩm đặc thù, ánh xạ thành 11 danh mục (TH - ...), 36 mã SKU (SP-...) và 6 đơn vị tính (Hộp, Chuỗi, Cái, Món, Tượng, Gói)"],
            ["Cơ cấu vận hành CRM", "3 phòng ban chức năng, 4 nhân sự trực tiếp vận hành, 2 đội kinh doanh chuyên biệt (Sỉ B2B & Khách lẻ/VIP)"],
            ["Nền tảng CRM triển khai", "Odoo 18 Community (18.0-20261124, GNU LGPL-3) – Docker Compose + PostgreSQL 16 + Cloudflare Named Tunnel"],
            ["Tên miền truy cập & CSDL", "https://odoo.tramhuongthanhhang.me (HTTPS công khai) | Cơ sở dữ liệu: crm_thanhhang | Tiền tệ: VNĐ (₫)"],
            ["Nhận diện thương hiệu thống nhất", "Nâu gỗ trầm đậm (#5C3A21), Vàng đồng (#C59B43), Nền kem ngà (#FAF6F2), Nâu đỏ đô (#4D1612)"],
        ],
        col_widths_dxa=[2950, 6121],
        font_size=10.0,
    )

    add_h3(doc, "1.1.2. Hệ sinh thái 7 nhóm sản phẩm trầm hương và gỗ quý đặc thù")
    add_body_p(doc, [
        "Kế thừa trọn vẹn bộ dữ liệu nền (Master Data) đã chuẩn hóa từ giai đoạn phân tích hệ thống, danh mục hàng hóa thương mại của Trầm Hương Thanh Hằng được tổ chức thành ",
        ("7 nhóm sản phẩm chiến lược", True, False, RGB_PRIMARY),
        " với tổng cộng ",
        ("36 mã hàng (SKU)", True, False, RGB_TEXT),
        " phân bổ vào 11 phân loại danh mục trên Odoo (tiền tố ",
        ("TH - ...", False, True, RGB_TEXT),
        ") và 6 đơn vị tính chuẩn. Trong góc nhìn CRM, 7 nhóm sản phẩm này không đứng tách rời mà đóng các vai trò khác nhau trong phễu thu hút (acquisition), mở rộng giá trị giỏ hàng (cross-sell) và giữ chân dài hạn (retention):"
    ])

    add_table_caption(doc, "Bảng 1.2", "Danh mục 7 nhóm sản phẩm thương mại, ánh xạ danh mục Odoo, SKU và khung giá giả định mô phỏng")
    add_styled_table(
        doc,
        headers=[
            "STT & Nhóm sản phẩm",
            "Danh mục Odoo (11 nhóm TH - ...)",
            "SL & Mã SKU tiêu biểu (ĐVT)",
            "Khung giá giả định mô phỏng (VNĐ)",
            "Đặc tính tư vấn & Vai trò trong phễu CRM"
        ],
        rows=[
            [
                "1. Nhang trầm",
                "TH - Nhang - Trầm;\nTH - Nhang - Đàn hương",
                "5 SKU (Hộp):\nSP-NT-001..004, SP-ND-001",
                "105.000 – 135.000 ₫ / hộp\n(Nhang tháp 30–40 viên, nhang cây, nhang vòng)",
                "Sản phẩm tiêu hao lặp lại nhanh (chu kỳ 30–45 ngày); đóng vai trò mồi phễu (entry product) cho khách lẻ và hàng quay vòng đều cho đại lý sỉ."
            ],
            [
                "2. Chuỗi hạt trầm",
                "TH - Chuỗi - Trầm",
                "7 SKU (Chuỗi):\nSP-CH-001, 004, 009..013",
                "750.000 – 7.900.000 ₫ / chuỗi\n(Tốc Indo/Malay, 108 hạt, bọc vàng 18K)",
                "Sản phẩm chủ lực biên lợi nhuận cao; đòi hỏi tư vấn kỹ kích thước ly hạt (8–12 mm), bản mệnh và hình ảnh/video vân trầm thật."
            ],
            [
                "3. Cây cảnh trầm",
                "TH - Cây cảnh - Cảnh gỗ trầm",
                "3 SKU (Món):\nSP-CC-001..003",
                "3.500.000 – 6.500.000 ₫ / món\n(Cảnh gỗ trầm để bàn 20–38 cm)",
                "Vật phẩm trưng bày phòng khách, bàn giám đốc và quà tân gia/khai trương cao cấp; trọng tâm bán thêm (Upsell) cho nhóm Khách lẻ VIP."
            ],
            [
                "4. Lư xông trầm (điện, gốm, hợp kim)",
                "TH - Lư xông - Điện;\nTH - Lư xông - Gốm;\nTH - Lư xông - Hợp kim",
                "12 SKU (Cái):\nSP-LX-001..012",
                "240.000 – 690.000 ₫ / cái\n(Lư táo gốm men, lư điện chỉnh nhiệt, lư xe hơi)",
                "Nhóm phụ kiện bán chéo (Cross-sell) lý tưởng đi kèm Nhang nụ và Trầm hút thuốc; phù hợp đóng gói combo quà tặng doanh nghiệp B2B."
            ],
            [
                "5. Trầm hút thuốc",
                "TH - Trầm hút thuốc",
                "2 SKU (Gói, Hộp):\nSP-HT-001, SP-HT-002",
                "160.000 ₫ / gói 20 g;\nhộp 50 thanh sánh trầm",
                "Nhóm hàng ngách chuyên biệt cho nam giới và khách sành trầm; mức độ trung thành cao nếu đúng gu hương dịu, dễ kích hoạt mua lại qua Zalo OA."
            ],
            [
                "6. Tượng Phật trầm",
                "TH - Tượng - Gỗ trầm",
                "1 SKU (Tượng):\nSP-TP-001",
                "4.500.000 ₫ / tượng\n(Tượng Phật gỗ trầm 15 cm)",
                "Vật phẩm tâm linh giá trị lớn, tính độc bản cao; quá trình tư vấn dài ngày, cần lưu vết Log Note kỹ về nhu cầu thờ tự hoặc biếu tặng của khách VIP."
            ],
            [
                "7. Tử đàn và Gỗ sưa",
                "TH - Chuỗi - Gỗ tử đàn;\nTH - Chuỗi - Gỗ sưa",
                "6 SKU (Chuỗi):\nSP-CH-002, 003, 005..008",
                "890.000 ₫ / chuỗi tiêu chuẩn\n(Vòng 10–18 mm, vòng cổ 108 hạt)",
                "Mở rộng lựa chọn phong thủy gỗ quý ngoài trầm hương, giúp đội tư vấn giữ chân khách có ngân sách trung – cao hoặc tìm quà tặng đa dạng."
            ],
        ],
        col_widths_dxa=[1400, 1550, 1550, 1850, 2721],
        col_aligns=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.JUSTIFY],
        font_size=9.5,
        note_below="Do website thực tế hiển thị giá \"Liên hệ\", các mức đơn giá trong Bảng 1.2 (trích xuất từ 12 SKU chủ lực đã định giá trên CSDL crm_thanhhang) là giá giả định mô phỏng phục vụ đồ án.",
    )

    add_h3(doc, "1.1.3. Hệ thống kênh tiếp cận và phân phối đa kênh (Multi-channel Touchpoints)")
    add_body_p(doc, [
        "Hiện tại, Trầm Hương Thanh Hằng tương tác và chốt đơn với khách hàng đồng thời trên ",
        ("ba nhóm kênh phân phối chính", True, False, RGB_PRIMARY),
        ", tạo thành mạng lưới tiếp xúc đa điểm chạm nhưng cũng đặt ra bài toán đồng bộ hóa thông tin rất lớn nếu thiếu hệ thống CRM trung tâm:"
    ])

    add_table_caption(doc, "Bảng 1.3", "Đặc thù vận hành, hành vi khách hàng và tham số UTM trên 3 kênh phân phối")
    add_styled_table(
        doc,
        headers=["Kênh phân phối", "Hình thức tiếp xúc & Hành vi khách hàng", "Nguồn UTM ánh xạ trên Odoo", "Thách thức quản trị trước khi có CRM"],
        rows=[
            [
                "1. Cửa hàng trực tiếp (Showroom 64 Cộng Hòa)",
                "Khách lẻ VIP, khách tìm quà biếu và chủ đại lý đến trực tiếp thử mùi hương, soi vân gỗ và trao đổi chính sách hợp tác sỉ.",
                "Direct / Showroom (Gắn thẻ nguồn tại quầy)",
                "Thông tin khách ghé xem mẫu nhưng chưa mua ngay thường chỉ ghi sổ tay hoặc nhớ miệng, không có lịch nhắc gọi lại sau 3–5 ngày."
            ],
            [
                "2. Website trưng bày & Đặt hàng (WordPress / WooCommerce)",
                "Khách tìm kiếm qua Google (SEO/Search) xem thông số sản phẩm hiển thị giá \"Liên hệ\", gửi Form yêu cầu báo giá hoặc đặt giỏ hàng mẫu.",
                "Website Form, Google Search",
                "Email báo giá từ Form dễ trôi trong hộp thư chung; thiếu cầu nối Webhook tự động tạo Lead/Đơn hàng về phần mềm quản lý nội bộ."
            ],
            [
                "3. Mạng xã hội & Nhắn tin (Facebook Fanpage/Ads, Zalo OA, TikTok)",
                "Khách lẻ phổ thông và khách sỉ mới nhắn tin hỏi giá nhanh, xin ảnh thực tế vòng trầm/lư xông và đặt lịch giao hàng.",
                "Facebook Ads, Facebook, Zalo OA, TikTok / Zalo, Email Marketing",
                "Tin nhắn phân tán giữa điện thoại nhân viên và Fanpage; dễ sót khách vào giờ cao điểm hoặc dịp Lễ/Tết và không thống kê được hiệu quả từng kênh quảng cáo."
            ],
        ],
        col_widths_dxa=[1800, 2650, 1750, 2871],
        col_aligns=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.JUSTIFY, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.JUSTIFY],
        font_size=9.5,
    )

    add_h3(doc, "1.1.4. Cơ cấu tổ chức 3 phòng ban chức năng và 4 nhân sự vận hành CRM")
    add_body_p(doc, [
        "Để chuẩn hóa luồng xử lý đầu mối đa kênh và phân tách rạch ròi trách nhiệm theo nguyên tắc kiểm soát truy cập dựa trên vai trò (",
        ("RBAC – Role-Based Access Control", True, False, RGB_PRIMARY),
        "), cơ cấu vận hành CRM của Trầm Hương Thanh Hằng được thiết lập gồm ",
        ("3 phòng ban chức năng", True, False, RGB_TEXT),
        ", ",
        ("4 nhân sự chuyên trách", True, False, RGB_TEXT),
        " và ",
        ("2 đội kinh doanh", True, False, RGB_TEXT),
        " (",
        ("Đội Kinh Doanh Sỉ & B2B", False, True, RGB_TEXT),
        " và ",
        ("Đội Tư Vấn Khách Lẻ & VIP", False, True, RGB_TEXT),
        "). Toàn bộ tài khoản được cấp phát gắn với địa chỉ email UIT chính thức của các thành viên Nhóm 06 trên hệ thống ",
        ("crm_thanhhang", False, True, RGB_TEXT),
        ":"
    ])

    add_table_caption(doc, "Bảng 1.4", "Cơ cấu 3 phòng ban, định biên 4 nhân sự vận hành và ma trận phân quyền RBAC trên Odoo 18")
    add_styled_table(
        doc,
        headers=["Phòng ban chức năng", "Nhân sự phụ trách (Email & UID Odoo)", "Phân quyền RBAC trên Odoo 18", "Trách nhiệm nghiệp vụ CRM chính"],
        rows=[
            [
                "1. Ban Quản lý & Hệ thống",
                "La Vi Nhân Tài\n(24521546@gm.uit.edu.vn – uid=2)",
                "Toàn quyền Administrator (CRM, Sales, Invoicing, Contacts, Employees, Settings)",
                "Quản trị hạ tầng Docker/Cloudflare Tunnel, phân quyền RBAC, cấu hình Gmail SMTP, thiết lập JSON-RPC/Webhook (A4.7–A4.8) và giám sát tổng thể."
            ],
            [
                "2. Bộ phận Marketing & Tiếp nhận Lead",
                "Nguyễn Chí Hiếu\n(24520499@gm.uit.edu.vn – uid=8)",
                "CRM: User (All Documents); Contacts: User (Ẩn Sales, Invoicing, Settings)",
                "Tiếp nhận và làm sạch đầu mối từ Web/FB/Zalo, gắn nguồn UTM, chấm điểm Lead đầu phễu, điều phối về đúng Đội Sales và phối hợp tư vấn B2B."
            ],
            [
                "3. Bộ phận Kinh doanh & CSKH (Chăm sóc VIP & Báo cáo)",
                "Chu Huỳnh Khánh An\n(24520038@gm.uit.edu.vn – uid=6)",
                "CRM: Administrator; Sales: Administrator; Invoicing: Billing",
                "Phụ trách Đội Tư Vấn Khách Lẻ & VIP, chăm sóc hậu mãi, tư vấn bán thêm/bán chéo (Upsell/Cross-sell), quản trị Log Note và phân tích Báo cáo quản trị (A4.6)."
            ],
            [
                "3. Bộ phận Kinh doanh & CSKH (Kinh doanh & Hậu mãi)",
                "Ngụy Trọng Phúc\n(24521383@gm.uit.edu.vn – uid=7)",
                "CRM: User (All Documents); Sales: User (Own/All Documents); Contacts: User",
                "Lập báo giá (Quotation), đàm phán chốt đơn, xử lý khiếu nại/bảo hành, tái kích hoạt cơ hội thất bại (Lost Deals) và tính toán ABC/CLV (A4.5, A4.9.2)."
            ],
        ],
        col_widths_dxa=[1800, 2250, 2100, 2921],
        col_aligns=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.JUSTIFY],
        font_size=9.5,
    )

    # --------------------------------------------------------------------------
    # 1.2. PHÂN TÍCH PHÂN KHÚC KHÁCH HÀNG MỤC TIÊU
    # --------------------------------------------------------------------------
    add_h2(doc, "1.2. Phân tích phân khúc khách hàng mục tiêu")

    add_h3(doc, "1.2.1. Cơ sở phân khúc khách hàng và cấu trúc dữ liệu đối tác trên Odoo")
    add_body_p(doc, [
        "Trong mô hình thương mại trầm hương và gỗ quý, nhu cầu tiêu dùng có độ phân hóa rất lớn giữa mục đích mua để kinh doanh/làm quà tặng doanh nghiệp số lượng lớn với mục đích sưu tầm cá nhân hay thắp hương hằng ngày. Do đó, Trầm Hương Thanh Hằng áp dụng phương pháp ",
        ("phân khúc kết hợp giữa giá trị đơn hàng, hành vi mua lặp lại và mức độ phức tạp của yêu cầu tư vấn (Value- & Behavior-based Segmentation)", True, False, RGB_PRIMARY),
        "."
    ])
    add_body_p(doc, [
        "Trên phân hệ Contacts (",
        ("res.partner", False, True, RGB_TEXT),
        ") của cơ sở dữ liệu ",
        ("crm_thanhhang", False, True, RGB_TEXT),
        ", tập 18 hồ sơ khách hàng chuẩn hóa từ mã ",
        ("KH-001 đến KH-018", True, False, RGB_TEXT),
        " được phân nhóm minh bạch bằng hệ thống thẻ phân hạng (",
        ("Category Tags", False, True, RGB_TEXT),
        ") gồm 3 phân khúc mục tiêu: ",
        ("Khách sỉ / Đại lý (B2B)", True, False, RGB_PRIMARY),
        " (7 hồ sơ đại diện như Công ty TNHH Quà Tặng An Khang, Hệ thống Spa Thiền Việt, Cửa hàng Phong Thủy Minh Tâm, Công ty CP TM Á Đông, Trà Đạo Quán Tĩnh Tâm, Nguyễn Minh Anh, Phạm Hoàng Nam), ",
        ("Khách lẻ VIP", True, False, RGB_PRIMARY),
        " (5 hồ sơ như Trần Quốc Huy, Đặng Gia Bảo, Võ Minh Khang, Trần Thị Thu Hà, Lý Gia Hưng) và ",
        ("Khách lẻ phổ thông", True, False, RGB_PRIMARY),
        " (6 hồ sơ như Lê Ngọc Mai, Võ Thanh Thảo, Nguyễn Ngọc Thảo Vy, Phan Quốc Dũng, Đỗ Hoàng Yến, Bùi Tấn Phát)."
    ])

    add_h3(doc, "1.2.2. Ma trận so sánh đa chiều 3 phân khúc khách hàng mục tiêu")
    add_body_p(doc, [
        "Bảng 1.5 tổng hợp chi tiết đặc trưng của 3 phân khúc khách hàng theo 8 chiều nghiệp vụ trọng yếu, làm cơ sở cho việc định tuyến Pipeline, thiết lập chính sách báo giá và hạch toán chi phí chăm sóc (ABC) / giá trị vòng đời (CLV) ở các bước tiếp theo."
    ])

    add_table_caption(doc, "Bảng 1.5", "So sánh đa chiều 3 phân khúc khách hàng mục tiêu của Trầm Hương Thanh Hằng")
    add_styled_table(
        doc,
        headers=[
            "Tiêu chí phân tích",
            "Phân khúc 1: Khách sỉ / Đại lý (B2B)",
            "Phân khúc 2: Khách lẻ VIP",
            "Phân khúc 3: Khách lẻ phổ thông"
        ],
        rows=[
            [
                "Hồ sơ đại diện (CSDL crm_thanhhang)",
                "7 đối tác (KH-001, KH-004, KH-007..010, KH-017): Cửa hàng phong thủy, Spa thiền, Quán trà đạo, Công ty quà tặng doanh nghiệp.",
                "5 cá nhân/VIP (KH-002, KH-006, KH-011..013): Doanh nhân, người sành trầm, khách mua biếu tặng đối tác cấp cao.",
                "6 cá nhân (KH-003, KH-005, KH-014..016, KH-018): Gia đình thắp hương, nhân viên văn phòng, người mới chơi trầm."
            ],
            [
                "Đặc điểm nhu cầu & Động cơ mua",
                "Nhập hàng kinh doanh lại hoặc làm set quà tặng số lượng lớn (Tết, sự kiện); đặt nặng sự ổn định nguồn hàng, chiết khấu và tiến độ giao.",
                "Tìm kiếm giá trị phong thủy, đẳng cấp thẩm mỹ và sự an tâm tuyệt đối về nguồn gốc trầm tự nhiên; ít nhạy cảm về giá nếu đúng phẩm chất.",
                "Phục vụ nhu cầu tâm linh hằng ngày, thư giãn không gian sống hoặc trải nghiệm ban đầu; ưu tiên mức giá hợp lý và sự tiện lợi."
            ],
            [
                "Nhóm sản phẩm chủ lực (SKU)",
                "Nhang trầm hộp số lượng lớn (SP-NT-001..004), Lư xông gốm/điện (SP-LX-001..005), Combo vòng gỗ sưa/trầm sỉ.",
                "Tượng Phật trầm (SP-TP-001), Cảnh gỗ trầm 20–38 cm (SP-CC-001..003), Vòng trầm bọc vàng 18K (SP-CH-010), Chuỗi 108 hạt.",
                "Nhang cây/nhang tháp (SP-NT-001, 002, 004), Lư xông gốm/xe hơi (SP-LX-001, 005), Trầm hút thuốc (SP-HT-001), Vòng phổ thông."
            ],
            [
                "Tần suất mua & Tính mùa vụ",
                "Định kỳ theo tháng/quý (3–6 đơn/năm); tăng đột biến vào quý IV âm lịch (Tết Nguyên Đán) và mùa lễ Vu Lan.",
                "2–4 lần/năm gắn với dịp lễ Tết, tân gia, sinh nhật đối tác hoặc bổ sung bộ sưu tập cá nhân.",
                "Nhang tiêu hao lặp lại mỗi 1–2 tháng/lần; vòng tay/lư xông mua theo nhu cầu phát sinh hoặc xu hướng mạng xã hội."
            ],
            [
                "Giá trị đơn hàng giả định mô phỏng (AOV)",
                "Cao: phổ biến 6.000.000 – 45.000.000 ₫ / đơn (VD: CH-008: 6,0 tr; CH-010: 17,85 tr; CH-014: 45,0 tr).",
                "Trung bình – Cao: phổ biến 3.500.000 – 12.500.000 ₫ / đơn (VD: CH-001: 7,9 tr; CH-005: 4,8 tr; CH-018: 4,5 tr).",
                "Thấp – Trung bình: phổ biến 480.000 – 2.000.000 ₫ / đơn (VD: CH-006: 850k; CH-011: 1,9 tr; CH-020: 630k)."
            ],
            [
                "Yêu cầu tư vấn & Đàm phán báo giá",
                "Phức tạp: cần gửi bảng báo giá PDF nhiều tầng chiết khấu, đối chiếu tồn kho đáp ứng số lượng lớn và chứng từ hóa đơn.",
                "Chuyên sâu 1-1: cần chuyên viên am hiểu vân gỗ, mùi trầm, gửi ảnh/video cận cảnh hoặc mời xem trực tiếp tại 64 Cộng Hòa.",
                "Nhanh gọn: hỏi thông tin công dụng, kích cỡ và chốt đơn nhanh qua tin nhắn Facebook/Zalo hoặc form Website."
            ],
            [
                "Chính sách hậu mãi, bảo dưỡng & Upsell",
                "Nhắc lịch tái nhập hàng định kỳ (CH-021), thông báo lô hàng mới về và giữ chính sách giá sỉ ổn định theo hạng đối tác.",
                "Bảo dưỡng/vệ sinh dây chuỗi định kỳ, tri ân dịp lễ, tư vấn bán thêm/bán chéo (Upsell Tượng Phật, Cảnh gỗ trầm – CH-018).",
                "Gửi tin nhắn nhắc mua lại nhang khi sắp hết (chu kỳ 30–45 ngày), gợi ý mua thêm lư xông đồng bộ với giá ưu đãi."
            ],
            [
                "Đội Sales & Thẻ Tag trên Odoo CRM",
                "Đội Kinh Doanh Sỉ & B2B | Tag: \"Khách sỉ / Đại lý\", \"Khách sỉ\".",
                "Đội Tư Vấn Khách Lẻ & VIP | Tag: \"Khách lẻ VIP\".",
                "Đội Tư Vấn Khách Lẻ & VIP | Tag: \"Khách lẻ\"."
            ],
        ],
        col_widths_dxa=[1650, 2500, 2500, 2421],
        col_aligns=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.JUSTIFY, WD_ALIGN_PARAGRAPH.JUSTIFY, WD_ALIGN_PARAGRAPH.JUSTIFY],
        font_size=9.5,
        note_below="Các giá trị đơn hàng (AOV) và doanh thu kỳ vọng trích từ các cơ hội [CH-001]–[CH-021] đều là giá giả định mô phỏng phục vụ đồ án.",
    )

    add_h3(doc, "1.2.3. Chiến lược khác biệt hóa dịch vụ và phân bổ nguồn lực chăm sóc")
    add_body_p(doc, [
        "Từ ma trận so sánh tại Bảng 1.5, bài toán chiến lược của Trầm Hương Thanh Hằng là ",
        ("không áp dụng một quy trình chăm sóc đồng loạt tốn kém như nhau cho mọi khách hàng", True, False, RGB_PRIMARY),
        ". Cụ thể: đối với phân khúc ",
        ("Khách lẻ phổ thông", True, False, RGB_TEXT),
        " có giá trị đơn hàng nhỏ, nhân sự cần tối ưu chi phí tư vấn thông qua bộ câu trả lời chuẩn, danh mục combo gợi ý sẵn và lịch nhắc mua lại nhang tự động; ngược lại, đối với ",
        ("Khách lẻ VIP", True, False, RGB_TEXT),
        " và ",
        ("Khách sỉ B2B", True, False, RGB_TEXT),
        ", doanh nghiệp chấp nhận đầu tư thời gian tư vấn chuyên sâu 1-1, chuẩn bị báo giá chi tiết và chăm sóc hậu mãi cá nhân hóa vì Giá trị vòng đời khách hàng (CLV) của hai nhóm này cao gấp nhiều lần chi phí hoạt động (ABC) bỏ ra."
    ])

    # --------------------------------------------------------------------------
    # 1.3. HÀNH TRÌNH KHÁCH HÀNG & BÀI TOÁN CRM THỰC TẾ
    # --------------------------------------------------------------------------
    add_h2(doc, "1.3. Hành trình khách hàng (Customer Journey) & Bài toán CRM thực tế")

    add_h3(doc, "1.3.1. Phân tích hành trình khách hàng đa điểm chạm và ánh xạ Pipeline 5 giai đoạn")
    add_body_p(doc, [
        "Hành trình chuyển đổi của một khách hàng tại Trầm Hương Thanh Hằng kéo dài từ thời điểm phát sinh nhu cầu tìm hiểu mùi trầm hoặc quà tặng trên mạng xã hội/công cụ tìm kiếm cho đến khi trở thành khách hàng quay lại nhiều lần. Trên hệ thống Odoo 18 CRM, hành trình này được ánh xạ chặt chẽ vào ",
        ("5 cột giai đoạn Kanban chuẩn hóa", True, False, RGB_PRIMARY),
        " gồm: ",
        ("(1) Mới tiếp nhận → (2) Đang tư vấn → (3) Đã gửi báo giá → (4) Thương lượng → (5) Chốt đơn", True, False, RGB_TEXT),
        ", kèm theo nhánh rẽ ",
        ("Thất bại (Lost)", True, False, RGB_SUB_DARK),
        " và luồng ",
        ("Chăm sóc hậu mãi / Tái kích hoạt", True, False, RGB_TEXT),
        ". Toàn bộ chuỗi tương tác này được trực quan hóa tại Hình 1.1 và đặc tả chi tiết trong Bảng 1.6."
    ])

    fig1_1_bytes = generate_fig_1_1_customer_journey()
    add_figure_from_bytes(
        doc, fig1_1_bytes, width_cm=15.6,
        fig_label="Hình 1.1",
        fig_caption="Sơ đồ Hành trình khách hàng đa kênh và ánh xạ Pipeline 5 giai đoạn trên Odoo 18 CRM"
    )

    add_table_caption(doc, "Bảng 1.6", "Đặc tả 5 chặng Hành trình khách hàng (Customer Journey) và điểm nghẽn hiện trạng")
    add_styled_table(
        doc,
        headers=[
            "Chặng hành trình (Giai đoạn Odoo)",
            "Điểm chạm & Tương tác chính",
            "Thao tác hiện trạng thủ công (Trước CRM)",
            "Điểm nghẽn chuyển đổi cần tháo gỡ"
        ],
        rows=[
            [
                "Chặng 1: Nhận biết & Tiếp cận\n(Mới tiếp nhận)",
                "Khách thấy bài viết/quảng cáo Facebook, tìm Google ra Website, nhắn Zalo OA hoặc ghé Showroom 64 Cộng Hòa.",
                "Nhân viên trực fanpage hoặc điện thoại cá nhân ghi nhận rời rạc; không gắn mã nguồn UTM hay phân loại Sỉ/VIP/Lẻ ngay từ đầu.",
                "Rơi rớt đầu mối giờ cao điểm; chậm phản hồi khiến khách rời sang đối thủ; không đo được kênh quảng cáo nào sinh lời."
            ],
            [
                "Chặng 2: Thẩm định & Khám phá nhu cầu\n(Đang tư vấn)",
                "Khách hỏi giá \"Liên hệ\", hỏi chất gỗ trầm/tử đàn, kích thước ly hạt, số lượng sỉ hoặc mục đích biếu tặng.",
                "Nhân viên gửi ảnh, báo mức giá ước lượng bằng tin nhắn chat; không có hồ sơ tập trung ghi nhận sở thích hay gu mùi hương.",
                "Khi chuyển ca hoặc chuyển từ Marketing sang Kinh doanh phải hỏi lại khách từ đầu, làm giảm trải nghiệm chuyên nghiệp."
            ],
            [
                "Chặng 3: Đề xuất giải pháp & Báo giá\n(Đã gửi báo giá)",
                "Khách yêu cầu báo giá chính thức bằng văn bản cho đơn sỉ (CH-012) hoặc combo quà tặng (CH-019).",
                "Tự soạn file Excel/PDF rời rạc trên máy cá nhân, gửi qua chat/email không gắn mã tham chiếu với cơ hội bán hàng.",
                "Khó tra cứu lịch sử các lần báo giá cũ, dễ nhầm lẫn chính sách chiết khấu giữa các lần hỏi hàng của cùng một đại lý."
            ],
            [
                "Chặng 4: Đàm phán & Chốt đơn\n(Thương lượng → Chốt đơn)",
                "Thống nhất số lượng, chiết khấu, thời gian giao hàng, xuất đơn bán hàng và thanh toán chuẩn (không qua bước thu tiền ứng trước).",
                "Chốt đơn qua tin nhắn miệng hoặc hóa đơn giấy; nếu khách im lặng hoặc từ chối mua thì không ghi nhận nguyên nhân cụ thể.",
                "Không có cảnh báo cơ hội quá hạn (Overdue Activities); mất dấu toàn bộ dữ liệu nguyên nhân rớt đơn để cải thiện nguồn hàng."
            ],
            [
                "Chặng 5: Hậu mãi, Upsell & Mua lại\n(Sau Chốt đơn / Lost)",
                "Sử dụng sản phẩm, hết nhang định kỳ (30–45 ngày), nhu cầu nâng cấp vật phẩm VIP hoặc tái kích hoạt khách cũ.",
                "Không có lịch nhắc hẹn chăm sóc tự động; chủ yếu chờ khách tự nhớ quay lại mua tiếp.",
                "Bỏ lỡ doanh thu mua lặp lại ổn định và không hạch toán được hiệu quả chi phí chăm sóc so với giá trị vòng đời (CLV)."
            ],
        ],
        col_widths_dxa=[1750, 2350, 2350, 2621],
        col_aligns=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.JUSTIFY, WD_ALIGN_PARAGRAPH.JUSTIFY, WD_ALIGN_PARAGRAPH.JUSTIFY],
        font_size=9.5,
    )

    add_h3(doc, "1.3.2. Phân tích sâu 4 \"Nỗi đau\" (Pain Points) cốt lõi trong quản trị quan hệ khách hàng")
    add_body_p(doc, [
        "Qua khảo sát thực tế quy trình vận hành trước khi số hóa và đối chiếu với 21 hồ sơ cơ hội mô phỏng (",
        ("[CH-001] đến [CH-021]", True, False, RGB_TEXT),
        "), nhóm nhận diện ",
        ("4 \"nỗi đau\" cốt lõi", True, False, RGB_SUB_DARK),
        " đang kìm hãm trực tiếp tốc độ tăng trưởng doanh thu và năng lực giữ chân khách hàng của Trầm Hương Thanh Hằng:"
    ])

    add_bullet(doc, bullet_num_id, [
        ("Nỗi đau 1 – Rơi rớt và phân mảnh đầu mối đa kênh (Facebook / Zalo / Website / Showroom): ", True, False, RGB_PRIMARY),
        "Khách hàng có thói quen nhắn tin đồng thời qua Fanpage Facebook, Zalo OA, điền Form trên Website hoặc gọi trực tiếp tới cửa hàng. Khi không có phễu tiếp nhận tập trung, tin nhắn ngoài giờ hành chính dễ bị trôi, nhân viên không biết đầu mối đó đến từ chiến dịch ",
        ("Facebook Ads, Google Search hay Website Form", False, True, RGB_TEXT),
        ", dẫn đến tình trạng bỏ sót Lead tiềm năng (như các cơ hội đầu phễu giá trị cao kiểu ",
        ("[CH-002]", False, True, RGB_TEXT),
        " hỏi mua 50 hộp nhang trầm hay ",
        ("[CH-001]", False, True, RGB_TEXT),
        " tư vấn vòng trầm bọc vàng 18K) và không đánh giá được ROI của từng kênh truyền thông."
    ])
    add_bullet(doc, bullet_num_id, [
        ("Nỗi đau 2 – Cơ chế hiển thị giá \"Liên hệ\" gây đứt gãy lịch sử tư vấn và quản lý báo giá: ", True, False, RGB_PRIMARY),
        "Do website thực tế để giá \"Liên hệ\" nhằm linh hoạt tư vấn theo chất lượng trầm và chính sách sỉ, toàn bộ quá trình báo giá trước đây diễn ra rời rạc trong hội thoại chat. Hậu quả là khi khách hàng VIP hoặc đại lý hỏi lại sau vài tuần (tương tự kịch bản ",
        ("[CH-012]", False, True, RGB_TEXT),
        " báo giá 15 vòng gỗ sưa & trầm hay ",
        ("[CH-021]", False, True, RGB_TEXT),
        " tái đặt hàng đại lý đợt 2), nhân viên kinh doanh mất nhiều thời gian lục tìm tin nhắn cũ để kiểm tra mức giá từng chào, thiếu mẫu báo giá PDF chuyên nghiệp gửi qua email chính thức và không thể quản lý các phiên bản báo giá (Quotation) gắn với từng cơ hội."
    ])
    add_bullet(doc, bullet_num_id, [
        ("Nỗi đau 3 – Không đo lường được lý do mất đơn (Lost Reasons) và tỷ lệ rớt phễu: ", True, False, RGB_PRIMARY),
        "Trước khi áp dụng CRM, những giao dịch không thành công chỉ đơn giản là kết thúc im lặng trong khung chat. Ban quản lý không có số liệu phân tích xem cửa hàng mất đơn chủ yếu vì ",
        ("Giá cao / Vượt ngân sách", False, True, RGB_TEXT),
        " (như tình huống đơn sỉ ",
        ("[CH-014]", False, True, RGB_TEXT),
        "), vì ",
        ("Không đủ số lượng hàng sỉ / Thời gian giao lâu", False, True, RGB_TEXT),
        " (như đơn gấp ",
        ("[CH-015]", False, True, RGB_TEXT),
        "), hay do ",
        ("Khách chọn đối thủ", False, True, RGB_TEXT),
        " (như ",
        ("[CH-016]", False, True, RGB_TEXT),
        "). Thiếu dữ liệu Lost Reasons khiến cơ sở không thể tối ưu tồn kho thương mại, không điều chỉnh được kịch bản xử lý từ chối và đánh mất cơ hội tái kích hoạt khách cũ (Win-back)."
    ])
    add_bullet(doc, bullet_num_id, [
        ("Nỗi đau 4 – Chưa tính được Chi phí chăm sóc theo hoạt động (ABC) và Giá trị vòng đời khách hàng (CLV): ", True, False, RGB_PRIMARY),
        "Mỗi phân khúc khách hàng tiêu tốn nguồn lực tư vấn, gửi ảnh/mẫu, đóng gói và hậu mãi rất khác nhau. Tuy nhiên, vì không ghi nhận có hệ thống lịch hẹn chăm sóc (",
        ("Mail Activities", False, True, RGB_TEXT),
        ") và thời lượng phục vụ trên từng cơ hội, cơ sở chưa thể phân bổ ",
        ("Chi phí theo hoạt động (Activity-Based Costing – ABC)", True, False, RGB_TEXT),
        " một cách khoa học để so sánh với ",
        ("Giá trị vòng đời khách hàng (Customer Lifetime Value – CLV)", True, False, RGB_TEXT),
        " của 3 nhóm Sỉ – Lẻ VIP – Lẻ phổ thông. Điều này khiến việc phân bổ ngân sách ưu đãi và thời gian nhân sự còn cảm tính."
    ])

    fig1_2_bytes = generate_fig_1_2_pain_points()
    add_figure_from_bytes(
        doc, fig1_2_bytes, width_cm=15.6,
        fig_label="Hình 1.2",
        fig_caption="Ma trận đối chiếu 4 \"Nỗi đau\" cốt lõi hiện trạng và cơ chế giải quyết trên Odoo 18 CRM"
    )

    # --------------------------------------------------------------------------
    # 1.4. MỤC TIÊU, PHẠM VI & LÝ DO LỰA CHỌN NỀN TẢNG ODOO 18 COMMUNITY (LGPL-3)
    # --------------------------------------------------------------------------
    add_h2(doc, "1.4. Mục tiêu, Phạm vi & Lý do lựa chọn nền tảng Odoo 18 Community (LGPL-3)")

    add_h3(doc, "1.4.1. Hệ thống mục tiêu triển khai CRM theo nguyên tắc SMART")
    add_body_p(doc, [
        "Để giải quyết triệt để 4 bài toán nêu trên và đáp ứng trọn vẹn các tiêu chí đánh giá của đồ án môn học EC213.R12, dự án xác lập ",
        ("4 mục tiêu trọng tâm", True, False, RGB_PRIMARY),
        ":"
    ])
    add_bullet(doc, bullet_num_id, [
        ("Mục tiêu 1 – Tập trung hóa 100% đầu mối đa kênh: ", True, False, RGB_PRIMARY),
        "Quy tụ toàn bộ đầu mối từ Cửa hàng, Form Website WordPress/WooCommerce, Facebook và Zalo về một phễu Pipeline duy nhất trên Odoo 18 CRM (gồm 18 khách hàng KH-001..KH-018 và 21 cơ hội CH-001..CH-021 trải đều 4 tháng 10/2026 – 01/2027), gắn đầy đủ tham số UTM và chấm điểm phân tuyến tự động."
    ])
    add_bullet(doc, bullet_num_id, [
        ("Mục tiêu 2 – Chuẩn hóa quy trình tư vấn, báo giá và lưu vết giao dịch: ", True, False, RGB_PRIMARY),
        "Số hóa danh mục 36 SKU với khung giá giả định mô phỏng, chuẩn hóa luồng báo giá PDF theo nhận diện Trầm Hương Thanh Hằng gửi trực tiếp qua Gmail SMTP và lưu vết ≥ 25 lịch hẹn Activities/Log Note liên phòng ban."
    ])
    add_bullet(doc, bullet_num_id, [
        ("Mục tiêu 3 – Làm chủ phân tích phễu bán hàng và nguyên nhân mất đơn: ", True, False, RGB_PRIMARY),
        "Khai thác hệ thống báo cáo đa chiều (Cột, Đường, Tròn, Pivot) theo Sales Team, Tháng, Nguồn kênh UTM, Giai đoạn và 03 nhóm Lost Reasons đặc thù để phục vụ ra quyết định điều hành và tái kích hoạt khách cũ."
    ])
    add_bullet(doc, bullet_num_id, [
        ("Mục tiêu 4 – Tự động hóa tính toán ABC/CLV và mở rộng tích hợp API/Module tùy chỉnh: ", True, False, RGB_PRIMARY),
        "Xây dựng thành công kết nối API JSON-RPC/XML-RPC, Webhook WordPress/WooCommerce và 02 module Python tùy chỉnh cài đặt trực tiếp vào Odoo nhằm hỗ trợ quản lý tương tác mạng xã hội và tự động hạch toán chi phí ABC – vòng đời CLV cho 3 phân khúc."
    ])

    add_h3(doc, "1.4.2. Lý do lựa chọn nền tảng Odoo 18 Community và bản quyền mã nguồn mở GNU LGPL-3")
    add_body_p(doc, [
        "Trong quá trình đánh giá ba mô hình triển khai phổ biến gồm ",
        ("Cloud CRM thương mại (SaaS đóng)", False, True, RGB_TEXT),
        ", ",
        ("On-premise độc quyền", False, True, RGB_TEXT),
        " và ",
        ("Open Source CRM tự chủ hạ tầng", True, False, RGB_PRIMARY),
        ", Trầm Hương Thanh Hằng lựa chọn ",
        ("Odoo 18 Community (phát hành dưới giấy phép GNU LGPL-3)", True, False, RGB_PRIMARY),
        " dựa trên 4 lợi thế kỹ thuật và tài chính quyết định:"
    ])
    add_bullet(doc, bullet_num_id, [
        ("Bản chất giấy phép GNU LGPL-3 (Copy-left yếu) tối ưu cho mở rộng: ", True, False, RGB_TEXT),
        "Khác với các phiên bản Odoo 8.0 trở về trước dùng AGPLv3 hay các hệ thống GPLv3 buộc mở toàn bộ mã nguồn phần mềm khi phân phối, giấy phép ",
        ("LGPL-3", True, False, RGB_PRIMARY),
        " cho phép doanh nghiệp sử dụng miễn phí, toàn quyền nghiên cứu cấu trúc lõi (models, views, security, data) và đặc biệt là cho phép lập trình các ",
        ("module mở rộng độc lập (Add-ons)", True, False, RGB_TEXT),
        " kế thừa ORM chuẩn của Odoo qua thư mục ",
        ("./addons", False, True, RGB_TEXT),
        " mà không cần can thiệp sửa đổi trực tiếp mã nguồn lõi."
    ])
    add_bullet(doc, bullet_num_id, [
        ("Chi phí bản quyền bằng 0 VNĐ và không lệ thuộc nhà cung cấp SaaS: ", True, False, RGB_TEXT),
        "So với gói Odoo Enterprise thu phí thuê bao theo từng người dùng hằng tháng, Odoo 18 Community đáp ứng đầy đủ các phân hệ cốt lõi cho doanh nghiệp thương mại vừa và nhỏ (",
        ("CRM, Sales, Invoicing, Contacts, Employees", False, True, RGB_TEXT),
        "), giúp tối ưu ngân sách vận hành dài hạn cho cơ sở."
    ])
    add_bullet(doc, bullet_num_id, [
        ("Toàn quyền làm chủ dữ liệu khách hàng trên PostgreSQL 16: ", True, False, RGB_TEXT),
        "Hồ sơ 18 khách hàng, lịch sử trao đổi tư vấn VIP và dữ liệu doanh thu nhạy cảm được lưu trữ hoàn toàn trên máy chủ PostgreSQL tự quản trị, dễ dàng sao lưu định kỳ và truy vấn kiểm định độc lập."
    ])
    add_bullet(doc, bullet_num_id, [
        ("Hệ sinh thái API mở (JSON-RPC / XML-RPC / HTTP Controller) linh hoạt: ", True, False, RGB_TEXT),
        "Odoo 18 hỗ trợ xác thực an toàn bằng ",
        ("Developer API Key", True, False, RGB_TEXT),
        " thay cho mật khẩu gốc khi giao tiếp từ Postman, Python hoặc Webhook bên thứ ba, tạo nền tảng vững chắc cho bài toán tích hợp đa kênh của cơ sở."
    ])

    add_h3(doc, "1.4.3. Kiến trúc tách môi trường Docker riêng cho CRM phục vụ API/Webhook, WordPress & Module tùy chỉnh")
    add_body_p(doc, [
        "Một quyết định kiến trúc mang tính nền tảng của Nhóm 06 là áp dụng chiến lược ",
        ("\"Chung 1 Case Study & Master Data – Tách 2 Môi Trường Odoo\"", True, False, RGB_PRIMARY),
        ". Trước đó, ở môn học ERP, nhóm đã vận hành hệ thống trên môi trường ",
        ("Odoo Online SaaS (Enterprise Edu)", False, True, RGB_TEXT),
        " với bộ chứng từ kế toán và kho vận đã chốt. Tuy nhiên, môi trường SaaS Education của Odoo ",
        ("khóa quyền truy cập máy chủ và không cho phép cài đặt module Python tùy chỉnh (Custom Add-ons)", True, False, RGB_SUB_DARK),
        ", đồng thời không thể mở cấu hình HTTP Controller Webhook phục vụ tích hợp sâu với WordPress/WooCommerce theo yêu cầu đồ án CRM (tiêu chí A4.7, A4.8, A4.9.1 và A4.9.2)."
    ])
    add_body_p(doc, [
        "Vì vậy, toàn bộ đồ án CRM được triển khai trên một ",
        ("môi trường Docker Compose độc lập", True, False, RGB_PRIMARY),
        " gồm container ",
        ("odoo:18.0 (odoo_crm_web)", False, True, RGB_TEXT),
        " kết nối trực tiếp tới ",
        ("postgres:16 (odoo_crm_db)", False, True, RGB_TEXT),
        ", ánh xạ thư mục mã nguồn ",
        ("./addons:/mnt/extra-addons", False, True, RGB_TEXT),
        " và xuất bản công khai ra Internet qua ",
        ("Cloudflare Named Tunnel HTTPS", True, False, RGB_TEXT),
        " tại tên miền ",
        ("https://odoo.tramhuongthanhhang.me", True, False, RGB_PRIMARY),
        " (đã bật ",
        ("proxy_mode = True", False, True, RGB_TEXT),
        "). Dữ liệu nền gồm 36 SKU (SP-...), 11 danh mục (TH - ...), 6 đơn vị tính và 6 khách hàng đầu tiên (KH-001..KH-006) được xuất sạch từ môi trường ERP sang CSDL ",
        ("crm_thanhhang", False, True, RGB_TEXT),
        " rồi mở rộng làm dày lên 18 khách hàng và 21 cơ hội CRM chuyên sâu."
    ])

    add_table_caption(doc, "Bảng 1.7", "So sánh kiến trúc giữa Môi trường ERP (Odoo Edu) và Môi trường CRM độc lập (Odoo 18 Community)")
    add_styled_table(
        doc,
        headers=["Tiêu chí so sánh", "Môi trường ERP (Odoo Edu – Enterprise SaaS)", "Môi trường CRM (Odoo 18 Community – Docker)"],
        rows=[
            [
                "Mục đích & Phạm vi sử dụng",
                "Giữ nguyên trạng phục vụ bảo vệ môn ERP (đã chốt chứng từ P00040, S01143, POS, Kế toán).",
                "Môi trường triển khai chính thức và duy nhất của toàn bộ đồ án CRM (A4.1 – A4.10)."
            ],
            [
                "Giấy phép & Hạ tầng vận hành",
                "Odoo Online SaaS (Enterprise Edu), đóng gói trên đám mây của hãng, không chạm được tệp hệ thống.",
                "Mã nguồn mở GNU LGPL-3, tự chủ hoàn toàn qua Docker Compose + PostgreSQL 16 + Cloudflare Named Tunnel HTTPS."
            ],
            [
                "Khả năng lập trình & Tích hợp",
                "Bị chặn cài đặt module Python tùy chỉnh và không thể mở endpoint Webhook tự viết.",
                "Mount trực tiếp ./addons để cài 02 module Python tự lập trình (A4.9.1 & A4.9.2), mở API JSON-RPC & Webhook WP/Woo (A4.7–A4.8)."
            ],
            [
                "Phân hệ cốt lõi & Dữ liệu",
                "7 phân hệ ERP; khởi tạo 36 SKU gốc, 11 danh mục TH - ..., 6 ĐVT và KH-001..KH-006.",
                "5 phân hệ CRM/Sales/Invoicing/Contacts/Employees; đồng bộ sạch 36 SKU gốc và mở rộng thành 18 KH, 21 cơ hội [CH-001]–[CH-021]."
            ],
        ],
        col_widths_dxa=[2200, 3300, 3571],
        col_aligns=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.JUSTIFY, WD_ALIGN_PARAGRAPH.JUSTIFY],
        font_size=9.5,
    )

    fig1_3_bytes = generate_fig_1_3_architecture()
    add_figure_from_bytes(
        doc, fig1_3_bytes, width_cm=15.6,
        fig_label="Hình 1.3",
        fig_caption="Kiến trúc tách môi trường Odoo 18 Community (LGPL-3 / Docker) và tích hợp mở rộng"
    )

    add_h3(doc, "1.4.4. Phân định ranh giới dự án: Trong phạm vi (In-scope) và Ngoài phạm vi (Out-of-scope)")
    add_body_p(doc, [
        "Nhằm đảm bảo sự tập trung tuyệt đối vào chiều sâu quản trị quan hệ khách hàng và tuân thủ nghiêm ngặt 3 ràng buộc phạm vi của đề tài, Bảng 1.8 xác định tường minh ranh giới giữa các hạng mục ",
        ("Trong phạm vi triển khai (In-scope)", True, False, RGB_PRIMARY),
        " và ",
        ("Ngoài phạm vi triển khai (Out-of-scope)", True, False, RGB_SUB_DARK),
        ":"
    ])

    add_table_caption(doc, "Bảng 1.8", "Ma trận xác định phạm vi triển khai: Trong phạm vi (In-scope) và Ngoài phạm vi (Out-of-scope)")
    add_styled_table(
        doc,
        headers=["Lĩnh vực nghiệp vụ / Kỹ thuật", "Trong phạm vi triển khai (In-scope)", "Ngoài phạm vi triển khai (Out-of-scope)"],
        rows=[
            [
                "1. Mô hình chuỗi giá trị hàng hóa",
                "Thương mại thuần túy: quản lý danh mục 36 SKU thành phẩm hoàn thiện thuộc 7 nhóm sản phẩm trầm hương & gỗ quý để tư vấn và bán hàng.",
                "Mọi nghiệp vụ chế tác, phối trộn nguyên liệu hoặc biến đổi vật tư thành thành phẩm tại xưởng (do cơ sở chỉ nhập và phân phối thành phẩm hoàn thiện)."
            ],
            [
                "2. Quản trị phễu & Tương tác khách hàng",
                "Quản lý Leads & Pipeline 5 cột Kanban, phân loại 3 phân khúc (Sỉ B2B, VIP, Lẻ), gắn thẻ UTM, 03 Lost Reasons đặc thù, Activities & Log Note.",
                "Các nghiệp vụ quản trị nhân sự tiền lương nâng cao (Payroll), quản lý ca kíp bán lẻ hay vận hành tổng đài phần cứng IP-PBX."
            ],
            [
                "3. Quy trình Báo giá, Bán hàng & Thanh toán",
                "Tạo Quotation từ Opportunity (với giá giả định mô phỏng), gửi PDF qua Gmail SMTP, xác nhận Sales Order và xuất Hóa đơn thanh toán chuẩn.",
                "Các hình thức thu khoản tạm ứng trước khi xác nhận đơn hàng, trả góp nhiều kỳ hoặc tích hợp cổng thanh toán trực tuyến ngân hàng thực tế."
            ],
            [
                "4. Phân tích chi phí & Báo cáo quản trị",
                "Phân tích Báo cáo chuẩn CRM/Sales (Pivot/Bar/Line/Pie) và tính toán Chi phí theo hoạt động (ABC) cùng Giá trị vòng đời khách hàng (CLV) theo 3 phân khúc.",
                "Hạch toán kế toán thuế, báo cáo tài chính tổng hợp hay tính giá vốn xuất kho (đã được thực hiện và chốt ở môi trường ERP riêng)."
            ],
            [
                "5. Tích hợp & Lập trình mở rộng",
                "Đẩy Lead Form WordPress & đơn hàng WooCommerce qua Webhook về Odoo; gọi API JSON-RPC/XML-RPC; lập trình 02 module Python tùy chỉnh (A4.9.1 & A4.9.2).",
                "Can thiệp sửa đổi trực tiếp mã nguồn lõi (core source code) của Odoo hoặc triển khai các module độc quyền thuộc giấy phép Odoo Enterprise trả phí."
            ],
            [
                "6. Dữ liệu giá & Chứng từ minh họa",
                "Sử dụng bộ đơn giá bán giả định mô phỏng cho 36 SKU (ghi chú rõ ràng trên toàn bộ báo cáo) để chạy đúng logic tính doanh thu, ABC và CLV.",
                "Sử dụng số liệu tài chính nội bộ nhạy cảm chưa công bố hoặc niêm yết giá thương mại thật lên website trưng bày đang để cơ chế \"Liên hệ\"."
            ],
        ],
        col_widths_dxa=[2000, 3550, 3521],
        col_aligns=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.JUSTIFY, WD_ALIGN_PARAGRAPH.JUSTIFY],
        font_size=9.5,
    )

    add_body_p(doc, [
        ("Tiểu kết Chương 1: ", True, False, RGB_PRIMARY),
        "Thông qua việc phân tích toàn diện hồ sơ doanh nghiệp ",
        ("Trầm Hương Thanh Hằng", True, False, RGB_TEXT),
        ", Chương 1 đã làm rõ tính tất yếu của việc số hóa hoạt động CRM đối với một cơ sở thương mại thuần túy kinh doanh 7 nhóm sản phẩm trầm hương và gỗ quý có giá trị niềm tin cao. Việc chuẩn hóa 3 phân khúc khách hàng mục tiêu (Khách sỉ B2B, Khách lẻ VIP, Khách lẻ phổ thông), nhận diện chính xác 4 nỗi đau trên hành trình đa điểm chạm và lựa chọn kiến trúc ",
        ("Odoo 18 Community (GNU LGPL-3) tách môi trường Docker độc lập", True, False, RGB_TEXT),
        " chính là nền tảng vững chắc để nhóm triển khai các bước tiếp theo: thiết lập cấu hình hệ thống & dữ liệu mẫu (A4.2), mô hình hóa quy trình BPMN liên phòng ban (A4.3), tính toán ABC/CLV (A4.5), phân tích báo cáo (A4.6), tích hợp API/Webhook WordPress–WooCommerce (A4.7–A4.8) và lập trình 02 module tùy chỉnh (A4.9)."
    ])


def strip_zip_dir_entries(docx_path):
    """Loại bỏ các entry thư mục rỗng (*/) khỏi file .docx để đảm bảo tương thích Word/Cloud."""
    tmp_path = str(docx_path) + ".tmp"
    with zipfile.ZipFile(docx_path, "r") as zin, zipfile.ZipFile(tmp_path, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            if item.filename.endswith("/"):
                continue
            zout.writestr(item, zin.read(item.filename))
    os.replace(tmp_path, docx_path)


def validate_no_forbidden_terms(docx_path):
    """Kiểm tra tự động bảo đảm 0% vi phạm từ khóa cấm và đầy đủ thông tin bắt buộc."""
    with zipfile.ZipFile(docx_path, "r") as z:
        doc_xml = z.read("word/document.xml").decode("utf-8")
        ftr_xml = z.read("word/footer1.xml").decode("utf-8")
    # Lấy plain text bằng regex đơn giản từ tag <w:t>
    all_text = " ".join(re.findall(r"<w:t[^>]*>(.*?)</w:t>", doc_xml))
    ftr_text = " ".join(re.findall(r"<w:t[^>]*>(.*?)</w:t>", ftr_xml))

    forbidden = ["Manufacturing", "BOM", "MRP", "gia công", "xâu chuỗi", "đặt cọc"]
    hits = [kw for kw in forbidden if re.search(rf"\b{re.escape(kw)}\b", all_text, flags=re.IGNORECASE)]
    if hits:
        raise AssertionError(f"PHÁT HIỆN TỪ KHÓA CẤM TRONG BÁO CÁO: {hits}")

    if "Page" in ftr_text or "Trang " not in ftr_text:
        raise AssertionError(f"Footer chưa đúng chuẩn tiếng Việt 'Trang X': {ftr_text!r}")

    required = [
        "Trầm Hương Thanh Hằng", "Nhóm 06", "EC213.R12", "Văn Đức Sơn Hà",
        "La Vi Nhân Tài", "Nguyễn Chí Hiếu", "Chu Huỳnh Khánh An", "Ngụy Trọng Phúc",
        "Odoo 18 Community", "LGPL-3", "giá giả định mô phỏng phục vụ đồ án",
    ]
    missing = [req for req in required if req not in all_text]
    if missing:
        raise AssertionError(f"THIẾU THÔNG TIN BẮT BUỘC: {missing}")

    print("[CHECK OK] 0 từ khóa cấm, footer 'Trang X' hợp lệ, đủ 100% thông tin Trầm Hương Thanh Hằng.")


def main():
    OUTPUT_DOCX.parent.mkdir(parents=True, exist_ok=True)
    doc = Document(str(TEMPLATE_PATH))
    bullet_num_id = configure_template_base(doc)
    setup_header_footer(doc)

    build_cover_page(doc)
    build_toc_and_lists_page(doc)
    build_chapter_a4_1(doc, bullet_num_id)

    doc.save(str(OUTPUT_DOCX))
    strip_zip_dir_entries(OUTPUT_DOCX)
    validate_no_forbidden_terms(OUTPUT_DOCX)
    print(f"[SUCCESS] Đã xuất báo cáo tại: {OUTPUT_DOCX}")


if __name__ == "__main__":
    main()
