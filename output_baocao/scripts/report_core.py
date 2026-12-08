# -*- coding: utf-8 -*-
"""
Engine định dạng báo cáo học thuật chuẩn UIT (Khoa Hệ thống Thông tin)
- Khổ A4 (11906 x 16838 dxa), lề Trái 3.0cm, Phải 2.0cm, Trên/Dưới 2.5cm
- 100% Times New Roman, chữ đen #000000, nền trắng sạch #FFFFFF
- Bảng biểu học thuật tối giản, Section Break tách đánh số trang từ Chương 1
- Trường TOC & Table of Figures (Hình) kèm w:updateFields w:val="true"
"""

import io
import os
import zipfile
from pathlib import Path
import xml.etree.ElementTree as ET

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

BASE_DIR = Path(r"C:\Users\NHAN TAI\odoo crm thanh hằng")
TEMPLATE_PATH = BASE_DIR / "context_va_yeu_cau" / "Template-5(1).docx"
OUTPUT_DOCX = BASE_DIR / "output_baocao" / "Report - Nhóm 06.docx"
LEGACY_DOCX = BASE_DIR / "output_baocao" / "Report-Nhom06.docx"

# Kích thước A4 & Lề chuẩn báo cáo UIT (Trái 3.0cm, Phải 2.0cm, Trên 2.5cm, Dưới 2.5cm)
PAGE_W_DXA = 11906
PAGE_H_DXA = 16838
MARGIN_LEFT_DXA = 1701    # 3.0 cm
MARGIN_RIGHT_DXA = 1134   # 2.0 cm
MARGIN_TOP_DXA = 1417     # 2.5 cm
MARGIN_BOTTOM_DXA = 1417  # 2.5 cm
HEADER_DIST_DXA = 709     # 1.25 cm
FOOTER_DIST_DXA = 709     # 1.25 cm
CONTENT_WIDTH_DXA = PAGE_W_DXA - MARGIN_LEFT_DXA - MARGIN_RIGHT_DXA  # 9071 dxa (16.0 cm)

FONT_NAME = "Times New Roman"
HEX_BLACK = "000000"
HEX_WHITE = "FFFFFF"
HEX_HDR_FILL = "EFEFEF"
HEX_BORDER = "333333"
RGB_BLACK = RGBColor(0x00, 0x00, 0x00)
RGB_MUTED = RGBColor(0x44, 0x44, 0x44)


def set_run_font_tnr(rPr, size_half_pt=None, bold=None, italic=None, color_hex=HEX_BLACK):
    """Ép font Times New Roman ở cả 4 khe XML và xóa mọi thuộc tính theme font."""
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


def format_run(run, size_pt=13, bold=False, italic=False, color=RGB_BLACK):
    """Định dạng run văn bản với font Times New Roman chuẩn học thuật."""
    run.font.name = FONT_NAME
    run.font.size = Pt(size_pt)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = color
    rPr = run._r.get_or_add_rPr()
    set_run_font_tnr(
        rPr,
        size_half_pt=int(round(size_pt * 2)),
        bold=bold,
        italic=italic,
        color_hex=str(color),
    )
    return run


def _clear_header_or_footer(hf):
    el = hf._element
    for ch in list(el):
        el.remove(ch)
    p = hf.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)


def _apply_a4_margins(sectPr):
    pgSz = sectPr.find(qn("w:pgSz"))
    if pgSz is None:
        pgSz = OxmlElement("w:pgSz")
        sectPr.append(pgSz)
    pgSz.set(qn("w:w"), str(PAGE_W_DXA))
    pgSz.set(qn("w:h"), str(PAGE_H_DXA))

    pgMar = sectPr.find(qn("w:pgMar"))
    if pgMar is None:
        pgMar = OxmlElement("w:pgMar")
        sectPr.append(pgMar)
    pgMar.set(qn("w:top"), str(MARGIN_TOP_DXA))
    pgMar.set(qn("w:bottom"), str(MARGIN_BOTTOM_DXA))
    pgMar.set(qn("w:left"), str(MARGIN_LEFT_DXA))
    pgMar.set(qn("w:right"), str(MARGIN_RIGHT_DXA))
    pgMar.set(qn("w:header"), str(HEADER_DIST_DXA))
    pgMar.set(qn("w:footer"), str(FOOTER_DIST_DXA))
    pgMar.set(qn("w:gutter"), "0")


def _create_numbering_defs(doc):
    """Tạo numbering sạch cho gạch đầu dòng '-' và dấu chấm '•' bằng Times New Roman."""
    num_part = doc.part.numbering_part
    num_root = num_part.numbering_definitions._numbering
    existing_abs = [int(el.attrib.get(qn("w:abstractNumId"))) for el in num_root.findall(qn("w:abstractNum"))]
    existing_nums = [int(el.attrib.get(qn("w:numId"))) for el in num_root.findall(qn("w:num"))]
    next_abs = max(existing_abs, default=0) + 1
    next_num = max(existing_nums, default=0) + 1

    specs = [
        ("dash", "-", 720, 360),
        ("bullet", "•", 720, 360),
    ]
    created = {}
    first_num = num_root.find(qn("w:num"))
    for key, lvl_txt, ind_left, ind_hang in specs:
        abs_xml = f"""
        <w:abstractNum {nsdecls("w")} w:abstractNumId="{next_abs}">
          <w:multiLevelType w:val="singleLevel"/>
          <w:lvl w:ilvl="0">
            <w:start w:val="1"/>
            <w:numFmt w:val="bullet"/>
            <w:lvlText w:val="{lvl_txt}"/>
            <w:lvlJc w:val="left"/>
            <w:pPr>
              <w:ind w:left="{ind_left}" w:hanging="{ind_hang}"/>
            </w:pPr>
            <w:rPr>
              <w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="Times New Roman" w:cs="Times New Roman"/>
              <w:color w:val="{HEX_BLACK}"/>
              <w:sz w:val="26"/>
              <w:szCs w:val="26"/>
            </w:rPr>
          </lvl>
        </w:abstractNum>
        """.replace("</lvl>", "</w:lvl>")
        num_xml = f"""
        <w:num {nsdecls("w")} w:numId="{next_num}">
          <w:abstractNumId w:val="{next_abs}"/>
        </w:num>
        """
        if first_num is not None:
            first_num.addprevious(parse_xml(abs_xml))
        else:
            num_root.append(parse_xml(abs_xml))
        num_root.append(parse_xml(num_xml))
        created[key] = next_num
        next_abs += 1
        next_num += 1
    return created


def _configure_styles(doc):
    """Chuẩn hóa toàn bộ styles của Template-5(1).docx sang quy chuẩn học thuật UIT."""
    styles_el = doc.styles._element
    doc_defaults = styles_el.find(qn("w:docDefaults"))
    if doc_defaults is not None:
        rPrDef = doc_defaults.find(qn("w:rPrDefault"))
        if rPrDef is not None and rPrDef.find(qn("w:rPr")) is not None:
            set_run_font_tnr(rPrDef.find(qn("w:rPr")), size_half_pt=26, color_hex=HEX_BLACK)
        pPrDef = doc_defaults.find(qn("w:pPrDefault"))
        if pPrDef is not None and pPrDef.find(qn("w:pPr")) is not None:
            sp = pPrDef.find(qn("w:pPr")).find(qn("w:spacing"))
            if sp is not None:
                sp.set(qn("w:after"), "120")
                sp.set(qn("w:line"), "312")
                sp.set(qn("w:lineRule"), "auto")

    # Đảm bảo tồn tại đúng styleId="Heading4" (name="heading 4") và styleId="TOC4" (name="toc 4")
    existing_sids = {st.attrib.get(qn("w:styleId"), "") for st in styles_el.findall(qn("w:style"))}
    for sid, sname, based_on in (
        ("Heading4", "heading 4", "Normal"),
        ("TOC4", "toc 4", "Normal"),
    ):
        if sid not in existing_sids:
            st_xml = f"""
            <w:style {nsdecls("w")} w:type="paragraph" w:styleId="{sid}">
              <w:name w:val="{sname}"/>
              <w:basedOn w:val="{based_on}"/>
              <w:next w:val="Normal"/>
              <w:qFormat/>
            </w:style>
            """
            styles_el.append(parse_xml(st_xml))

    style_specs = {
        "Normal": {"sz": 26, "bold": False, "italic": False, "before": 0, "after": 120, "line": 312},
        "Heading1": {"sz": 32, "bold": True, "italic": False, "before": 0, "after": 280, "line": 276, "outline": "0", "jc": "center", "page_break": True},
        "Heading2": {"sz": 28, "bold": True, "italic": False, "before": 220, "after": 120, "line": 276, "outline": "1", "jc": "left"},
        "Heading3": {"sz": 26, "bold": True, "italic": True, "before": 160, "after": 80, "line": 276, "outline": "2", "jc": "left"},
        "Heading4": {"sz": 26, "bold": True, "italic": False, "before": 120, "after": 60, "line": 276, "outline": "3", "jc": "left"},
        "Caption": {"sz": 24, "bold": False, "italic": True, "before": 80, "after": 200, "line": 264, "jc": "center"},
        "Header": {"sz": 24, "bold": False, "italic": False, "before": 0, "after": 0, "line": 240},
        "Footer": {"sz": 26, "bold": False, "italic": False, "before": 0, "after": 0, "line": 240},
        "TOC1": {"sz": 26, "bold": True, "italic": False, "before": 40, "after": 15, "line": 228, "ind_left": 0},
        "TOC2": {"sz": 26, "bold": True, "italic": False, "before": 18, "after": 10, "line": 228, "ind_left": 260},
        "TOC3": {"sz": 26, "bold": False, "italic": False, "before": 8, "after": 6, "line": 228, "ind_left": 520},
        "TOC4": {"sz": 24, "bold": False, "italic": False, "before": 4, "after": 4, "line": 228, "ind_left": 780},
        "TableofFigures": {"sz": 24, "bold": False, "italic": False, "before": 6, "after": 6, "line": 220, "ind_left": 0},
    }

    for st in styles_el.findall(qn("w:style")):
        sid = st.attrib.get(qn("w:styleId"), "")
        if sid in style_specs:
            sp = style_specs[sid]
            pPr = st.find(qn("w:pPr"))
            if pPr is None:
                pPr = OxmlElement("w:pPr")
                st.append(pPr)
            # Xóa numPr lỗi từ template khỏi Heading 1..4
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

            if "jc" in sp:
                jc = pPr.find(qn("w:jc"))
                if jc is None:
                    jc = OxmlElement("w:jc")
                    pPr.append(jc)
                jc.set(qn("w:val"), sp["jc"])

            if "outline" in sp:
                for tag in ("w:keepNext", "w:keepLines"):
                    if pPr.find(qn(tag)) is None:
                        pPr.append(OxmlElement(tag))
                out = pPr.find(qn("w:outlineLvl"))
                if out is None:
                    out = OxmlElement("w:outlineLvl")
                    pPr.append(out)
                out.set(qn("w:val"), sp["outline"])

            if sp.get("page_break") and pPr.find(qn("w:pageBreakBefore")) is None:
                pPr.append(OxmlElement("w:pageBreakBefore"))

            if sid in ("TOC1", "TOC2", "TOC3", "TOC4", "TableofFigures"):
                tabs = pPr.find(qn("w:tabs"))
                if tabs is None:
                    tabs = OxmlElement("w:tabs")
                    pPr.append(tabs)
                for tb in list(tabs):
                    tabs.remove(tb)
                tab = OxmlElement("w:tab")
                tab.set(qn("w:val"), "right")
                tab.set(qn("w:leader"), "dot")
                tab.set(qn("w:pos"), str(CONTENT_WIDTH_DXA))
                tabs.append(tab)

                ind = pPr.find(qn("w:ind"))
                if ind is None:
                    ind = OxmlElement("w:ind")
                    pPr.append(ind)
                ind.set(qn("w:left"), str(sp.get("ind_left", 0)))
                for attr in ("hanging", "firstLine"):
                    if qn(f"w:{attr}") in ind.attrib:
                        del ind.attrib[qn(f"w:{attr}")]

            rPr = st.find(qn("w:rPr"))
            if rPr is None:
                rPr = OxmlElement("w:rPr")
                st.append(rPr)
            set_run_font_tnr(
                rPr,
                size_half_pt=sp["sz"],
                bold=sp["bold"],
                italic=sp["italic"],
                color_hex=HEX_BLACK,
            )


def init_academic_document(template_path=TEMPLATE_PATH):
    """Khởi tạo tài liệu từ Template-5(1).docx, làm sạch body, cấu hình Section 1 (không số trang)."""
    with zipfile.ZipFile(template_path, "r") as z:
        uit_logo_bytes = z.read("word/media/image1.jpeg")

    doc = Document(str(template_path))
    doc.core_properties.author = "Nhóm 06 - EC213.R12 - UIT"
    doc.core_properties.title = "Báo cáo Đồ án CRM - Trầm Hương Thanh Hằng"
    doc.core_properties.subject = "Triển khai hệ thống CRM cho Cơ sở kinh doanh Trầm Hương Thanh Hằng"

    body = doc._body._body
    sectPr = body.find(qn("w:sectPr"))
    for ch in list(body):
        if ch is not sectPr:
            body.remove(ch)

    _apply_a4_margins(sectPr)
    # Khung viền trang bìa giống Report-THAM KHẢO.pdf (đôi đen ở trang đầu tiên của Section 1)
    pgBorders = sectPr.find(qn("w:pgBorders"))
    if pgBorders is None:
        pgBorders = OxmlElement("w:pgBorders")
        sectPr.append(pgBorders)
    pgBorders.set(qn("w:display"), "firstPage")
    pgBorders.set(qn("w:offsetFrom"), "page")
    pgBorders.set(qn("w:zOrder"), "front")
    border_specs = {
        "top": "thinThickSmallGap",
        "left": "thinThickSmallGap",
        "bottom": "thickThinSmallGap",
        "right": "thickThinSmallGap",
    }
    for side, style_val in border_specs.items():
        el = pgBorders.find(qn(f"w:{side}"))
        if el is None:
            el = OxmlElement(f"w:{side}")
            pgBorders.append(el)
        el.set(qn("w:val"), style_val)
        el.set(qn("w:sz"), "24")
        el.set(qn("w:space"), "24")
        el.set(qn("w:color"), HEX_BLACK)

    sec1 = doc.sections[0]
    sec1.different_first_page_header_footer = True
    _clear_header_or_footer(sec1.first_page_header)
    _clear_header_or_footer(sec1.first_page_footer)
    _clear_header_or_footer(sec1.header)
    _clear_header_or_footer(sec1.footer)

    _configure_styles(doc)
    nums = _create_numbering_defs(doc)

    ctx = {
        "dash_num_id": nums["dash"],
        "bullet_num_id": nums["bullet"],
        "uit_logo_bytes": uit_logo_bytes,
    }
    return doc, ctx


def start_main_body_section(doc):
    """Tạo Section 2 cho phần Chương nội dung: bỏ khung bìa, bỏ titlePg, đánh số trang 1, 2, 3... giữa footer."""
    sec2 = doc.add_section(WD_SECTION.NEW_PAGE)
    sp2 = sec2._sectPr
    _apply_a4_margins(sp2)

    # Xóa sạch pgBorders & titlePg kế thừa từ Section 1
    pgBorders = sp2.find(qn("w:pgBorders"))
    if pgBorders is not None:
        sp2.remove(pgBorders)
    sec2.different_first_page_header_footer = False
    titlePg = sp2.find(qn("w:titlePg"))
    if titlePg is not None:
        sp2.remove(titlePg)

    # Đánh số trang bắt đầu từ 1 ở Section 2
    pgNum = sp2.find(qn("w:pgNumType"))
    if pgNum is None:
        pgNum = OxmlElement("w:pgNumType")
        sp2.append(pgNum)
    pgNum.set(qn("w:start"), "1")

    sec2.header.is_linked_to_previous = False
    _clear_header_or_footer(sec2.header)

    sec2.footer.is_linked_to_previous = False
    ftr = sec2.footer
    ftr_el = ftr._element
    for ch in list(ftr_el):
        ftr_el.remove(ch)

    fp = ftr.add_paragraph()
    fp.style = doc.styles["Footer"]
    fp.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fp.paragraph_format.space_before = Pt(4)
    fp.paragraph_format.space_after = Pt(0)

    # Kẻ đường viền trên mảnh màu đen giống Report-THAM KHẢO.pdf
    pPr = fp._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    top = OxmlElement("w:top")
    top.set(qn("w:val"), "single")
    top.set(qn("w:sz"), "6")
    top.set(qn("w:space"), "4")
    top.set(qn("w:color"), HEX_BLACK)
    pBdr.append(top)
    pPr.append(pBdr)

    for part in ("begin", "instr", "separate", "val", "end"):
        r = fp.add_run()
        format_run(r, size_pt=13, bold=False, color=RGB_BLACK)
        if part == "begin":
            fc = OxmlElement("w:fldChar")
            fc.set(qn("w:fldCharType"), "begin")
            r._r.append(fc)
        elif part == "instr":
            it = OxmlElement("w:instrText")
            it.set(qn("xml:space"), "preserve")
            it.text = " PAGE \\* MERGEFORMAT "
            r._r.append(it)
        elif part == "separate":
            fc = OxmlElement("w:fldChar")
            fc.set(qn("w:fldCharType"), "separate")
            r._r.append(fc)
        elif part == "val":
            r.text = "1"
        elif part == "end":
            fc = OxmlElement("w:fldChar")
            fc.set(qn("w:fldCharType"), "end")
            r._r.append(fc)
    return sec2


def add_front_title(doc, text, space_after=12):
    """Tiêu đề trang đầu sách (Lời mở đầu, Nhận xét GV, Mục lục, Danh mục hình ảnh) không đưa vào TOC."""
    p = doc.add_paragraph()
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.2
    format_run(p.add_run(text), size_pt=15, bold=True, color=RGB_BLACK)
    return p


def add_chapter_h1(doc, text, is_first_in_section=False):
    """Heading 1 cho tên Chương (16pt IN HOA ĐẬM căn giữa). Tự sang trang mới từ Chương 2+."""
    p = doc.add_paragraph(style="Heading 1")
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(14)
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.keep_together = True
    if is_first_in_section:
        p.paragraph_format.page_break_before = False
    format_run(p.add_run(text), size_pt=16, bold=True, color=RGB_BLACK)
    return p


def add_h2(doc, text):
    p = doc.add_paragraph(style="Heading 2")
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.keep_together = True
    format_run(p.add_run(text), size_pt=14, bold=True, color=RGB_BLACK)
    return p


def add_h3(doc, text):
    p = doc.add_paragraph(style="Heading 3")
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.keep_together = True
    format_run(p.add_run(text), size_pt=13, bold=True, italic=True, color=RGB_BLACK)
    return p


def add_h4(doc, text):
    p = doc.add_paragraph(style="Heading 4")
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.keep_together = True
    format_run(p.add_run(text), size_pt=13, bold=True, italic=False, color=RGB_BLACK)
    return p


def add_body(doc, parts, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=6, first_line_indent_cm=0.0):
    p = doc.add_paragraph(style="Normal")
    p.paragraph_format.alignment = align
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.3
    if first_line_indent_cm:
        p.paragraph_format.first_line_indent = Cm(first_line_indent_cm)
    if isinstance(parts, str):
        parts = [(parts, False, False)]
    for item in parts:
        if isinstance(item, str):
            format_run(p.add_run(item), size_pt=13)
        else:
            txt = item[0]
            b = item[1] if len(item) > 1 else False
            it = item[2] if len(item) > 2 else False
            format_run(p.add_run(txt), size_pt=13, bold=b, italic=it)
    return p


def add_bullet(doc, num_id, parts, space_after=4):
    p = doc.add_paragraph(style="Normal")
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.3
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
        parts = [(parts, False, False)]
    for item in parts:
        if isinstance(item, str):
            format_run(p.add_run(item), size_pt=13)
        else:
            txt = item[0]
            b = item[1] if len(item) > 1 else False
            it = item[2] if len(item) > 2 else False
            format_run(p.add_run(txt), size_pt=13, bold=b, italic=it)
    return p


def add_numbered_point(doc, idx_num, bold_lead, body_text, space_after=5):
    """Đoạn luận điểm đánh số 1., 2., 3. thụt lề treo gọn giống trang 8 Report-THAM KHẢO.pdf."""
    p = doc.add_paragraph(style="Normal")
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.3
    p.paragraph_format.left_indent = Cm(0.95)
    p.paragraph_format.first_line_indent = Cm(-0.55)
    format_run(p.add_run(f"{idx_num}.\t"), size_pt=13, bold=True)
    format_run(p.add_run(bold_lead), size_pt=13, bold=True)
    format_run(p.add_run(body_text), size_pt=13, bold=False)
    return p


def _set_cell_w(cell, width_dxa):
    tcPr = cell._tc.get_or_add_tcPr()
    tcW = tcPr.find(qn("w:tcW"))
    if tcW is None:
        tcW = OxmlElement("w:tcW")
        tcPr.append(tcW)
    tcW.set(qn("w:w"), str(width_dxa))
    tcW.set(qn("w:type"), "dxa")


def _set_cell_shd(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = tcPr.find(qn("w:shd"))
    if shd is not None:
        tcPr.remove(shd)
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill_hex)
    tcPr.append(shd)


def _set_cell_margins(cell, top=80, bottom=80, left=100, right=100):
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


def _set_cell_borders(cell, color_hex=HEX_BORDER, sz="4"):
    tcPr = cell._tc.get_or_add_tcPr()
    tcB = tcPr.find(qn("w:tcBorders"))
    if tcB is not None:
        tcPr.remove(tcB)
    tcB = OxmlElement("w:tcBorders")
    for side in ("top", "left", "bottom", "right"):
        el = OxmlElement(f"w:{side}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), sz)
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color_hex)
        tcB.append(el)
    tcPr.append(tcB)


def add_minimal_table(doc, headers, rows, col_widths_dxa, col_aligns=None, font_size=11.5, caption=None, note_below=None):
    """Bảng học thuật tối giản nền trắng, viền đen/xám nhạt, tiêu đề xám nhạt #EFEFEF."""
    assert sum(col_widths_dxa) == CONTENT_WIDTH_DXA, f"Table width {sum(col_widths_dxa)} != {CONTENT_WIDTH_DXA}"

    if caption:
        pc = doc.add_paragraph()
        pc.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pc.paragraph_format.space_before = Pt(8)
        pc.paragraph_format.space_after = Pt(4)
        pc.paragraph_format.keep_with_next = True
        format_run(pc.add_run(caption), size_pt=12, bold=True, italic=True)

    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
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

    hdr_tr = tbl.rows[0]
    hdr_trPr = hdr_tr._tr.get_or_add_trPr()
    hdr_trPr.append(OxmlElement("w:tblHeader"))
    hdr_trPr.append(OxmlElement("w:cantSplit"))

    for ci, htxt in enumerate(headers):
        cell = hdr_tr.cells[ci]
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        _set_cell_w(cell, col_widths_dxa[ci])
        _set_cell_shd(cell, HEX_HDR_FILL)
        _set_cell_margins(cell, top=85, bottom=85, left=100, right=100)
        _set_cell_borders(cell, color_hex=HEX_BORDER, sz="4")
        p = cell.paragraphs[0]
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.15
        format_run(p.add_run(htxt), size_pt=font_size, bold=True)

    for ri, rdata in enumerate(rows):
        tr = tbl.rows[ri + 1]
        tr._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        for ci, val in enumerate(rdata):
            cell = tr.cells[ci]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.TOP
            _set_cell_w(cell, col_widths_dxa[ci])
            _set_cell_shd(cell, HEX_WHITE)
            _set_cell_margins(cell, top=75, bottom=75, left=100, right=100)
            _set_cell_borders(cell, color_hex=HEX_BORDER, sz="4")
            p = cell.paragraphs[0]
            p.paragraph_format.alignment = col_aligns[ci] if col_aligns else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.18
            format_run(p.add_run(str(val)), size_pt=font_size, bold=(ci == 0))

    if note_below:
        pn = doc.add_paragraph()
        pn.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
        pn.paragraph_format.space_before = Pt(3)
        pn.paragraph_format.space_after = Pt(6)
        pn.paragraph_format.line_spacing = 1.15
        format_run(pn.add_run("Ghi chú: "), size_pt=11, bold=True, italic=True)
        format_run(pn.add_run(note_below), size_pt=11, italic=True)
    else:
        sp = doc.add_paragraph()
        sp.paragraph_format.space_before = Pt(0)
        sp.paragraph_format.space_after = Pt(4)
        sp.paragraph_format.line_spacing = 1.0
    return tbl


def add_code_block(doc, code_text, title=None):
    """Khối mã nguồn/cấu hình học thuật nền xám rất nhạt (#F5F5F5), viền mảnh."""
    if title:
        add_body(doc, [(title, True, False)], space_after=3)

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

    cell = tbl.rows[0].cells[0]
    _set_cell_w(cell, CONTENT_WIDTH_DXA)
    _set_cell_shd(cell, "F5F5F5")
    _set_cell_margins(cell, top=90, bottom=90, left=140, right=140)
    _set_cell_borders(cell, color_hex="CCCCCC", sz="4")

    lines = code_text.strip("\n").splitlines()
    for idx, ln in enumerate(lines):
        p = cell.paragraphs[0] if idx == 0 else cell.add_paragraph()
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(1)
        p.paragraph_format.line_spacing = 1.1
        r = p.add_run(ln if ln else " ")
        r.font.name = "Courier New"
        r.font.size = Pt(10.5)
        r.font.color.rgb = RGB_BLACK
        rPr = r._r.get_or_add_rPr()
        rFonts = OxmlElement("w:rFonts")
        for attr in ("ascii", "hAnsi", "eastAsia", "cs"):
            rFonts.set(qn(f"w:{attr}"), "Courier New")
        rPr.insert(0, rFonts)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)
    sp.paragraph_format.line_spacing = 1.0
    return tbl


def add_figure_with_caption(doc, img_bytes, chapter_num, fig_num, title, width_cm=15.0):
    """Chèn ảnh căn giữa kèm Caption chuẩn 'Hình X.Y. Tên hình' dùng trường SEQ Hình."""
    p_img = doc.add_paragraph()
    p_img.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(8)
    p_img.paragraph_format.space_after = Pt(4)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(io.BytesIO(img_bytes), width=Cm(width_cm))

    p_cap = doc.add_paragraph(style="Caption")
    p_cap.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(2)
    p_cap.paragraph_format.space_after = Pt(10)
    format_run(p_cap.add_run(f"Hình {chapter_num}."), size_pt=12, italic=True)

    seq_instr = ' SEQ Hình \\* ARABIC \\r 1 ' if fig_num == 1 else ' SEQ Hình \\* ARABIC '
    for part in ("begin", "instr", "separate", "val", "end"):
        r = p_cap.add_run()
        format_run(r, size_pt=12, italic=True)
        if part == "begin":
            fc = OxmlElement("w:fldChar")
            fc.set(qn("w:fldCharType"), "begin")
            r._r.append(fc)
        elif part == "instr":
            it = OxmlElement("w:instrText")
            it.set(qn("xml:space"), "preserve")
            it.text = seq_instr
            r._r.append(it)
        elif part == "separate":
            fc = OxmlElement("w:fldChar")
            fc.set(qn("w:fldCharType"), "separate")
            r._r.append(fc)
        elif part == "val":
            r.text = str(fig_num)
        elif part == "end":
            fc = OxmlElement("w:fldChar")
            fc.set(qn("w:fldCharType"), "end")
            r._r.append(fc)

    format_run(p_cap.add_run(f". {title}"), size_pt=12, italic=True)
    return p_cap


def add_toc_field(doc, instr_text, placeholder_text):
    """Chèn trường TOC hoặc Table of Figures chuẩn Word."""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.0
    for part in ("begin", "instr", "separate", "placeholder", "end"):
        r = p.add_run()
        format_run(r, size_pt=1 if part == "end" else 13)
        if part == "begin":
            fc = OxmlElement("w:fldChar")
            fc.set(qn("w:fldCharType"), "begin")
            fc.set(qn("w:dirty"), "true")
            r._r.append(fc)
        elif part == "instr":
            it = OxmlElement("w:instrText")
            it.set(qn("xml:space"), "preserve")
            it.text = f" {instr_text} "
            r._r.append(it)
        elif part == "separate":
            fc = OxmlElement("w:fldChar")
            fc.set(qn("w:fldCharType"), "separate")
            r._r.append(fc)
        elif part == "placeholder":
            r.text = placeholder_text
            format_run(r, size_pt=12, italic=True, color=RGB_MUTED)
        elif part == "end":
            fc = OxmlElement("w:fldChar")
            fc.set(qn("w:fldCharType"), "end")
            r._r.append(fc)
    return p


def finalize_docx_package(docx_path):
    """Bật <w:updateFields w:val="true"/> trong word/settings.xml và xóa entry thư mục rỗng trong ZIP."""
    tmp_path = str(docx_path) + ".tmp"
    W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
    ET.register_namespace("w", W_NS)

    with zipfile.ZipFile(docx_path, "r") as zin, zipfile.ZipFile(tmp_path, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            if item.filename.endswith("/"):
                continue
            data = zin.read(item.filename)
            if item.filename == "word/settings.xml":
                text = data.decode("utf-8")
                if "w:updateFields" not in text:
                    # Chèn đúng vị trí schema sau characterSpacingControl (hoặc trước footnotePr/compat)
                    if "<w:footnotePr" in text:
                        text = text.replace("<w:footnotePr", '<w:updateFields w:val="true"/><w:footnotePr', 1)
                    elif "<w:compat" in text:
                        text = text.replace("<w:compat", '<w:updateFields w:val="true"/><w:compat', 1)
                    else:
                        text = text.replace("</w:settings>", '<w:updateFields w:val="true"/></w:settings>')
                data = text.encode("utf-8")
            zout.writestr(item, data)
    os.replace(tmp_path, docx_path)
