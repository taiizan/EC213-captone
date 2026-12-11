import os
import re
import zipfile
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
MD_PATH = os.path.join(ROOT, "ban_giao_ca_nhan_C1_C8", "HUONG_DAN_CAI_DAT_VA_LAM_BAI_CA_NHAN_C1_C8.md")
DOCX_PATH = os.path.join(ROOT, "ban_giao_ca_nhan_C1_C8", "HUONG_DAN_CAI_DAT_VA_LAM_BAI_CA_NHAN_C1_C8.docx")
ENV_PATH = os.path.join(ROOT, ".env")

COLOR_PRIMARY = RGBColor(0x8F, 0x1D, 0x18)  # Crushed Berry
COLOR_CODE = RGBColor(0x23, 0x57, 0x89)     # Baltic Blue
COLOR_TEXT = RGBColor(0x1F, 0x1F, 0x1F)
COLOR_MUTED = RGBColor(0x55, 0x55, 0x55)

INLINE_RE = re.compile(r"(\*\*.*?\*\*|\*[^*]+?\*|`[^`]+?`)")


def set_run_font(run, size_pt=13, bold=False, italic=False, color=COLOR_TEXT):
    run.font.name = "Times New Roman"
    run.font.size = Pt(size_pt)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = color
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    for attr in ["w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"]:
        rFonts.set(qn(attr), "Times New Roman")


def add_formatted_runs(p, text, base_size=13, base_bold=False, base_italic=False, base_color=COLOR_TEXT):
    pos = 0
    for m in INLINE_RE.finditer(text):
        if m.start() > pos:
            r = p.add_run(text[pos : m.start()])
            set_run_font(r, base_size, base_bold, base_italic, base_color)
        tok = m.group(0)
        if tok.startswith("**") and tok.endswith("**"):
            inner = tok[2:-2]
            # Handle inline `code` inside bold if present
            if "`" in inner:
                add_formatted_runs(p, inner, base_size, True, base_italic, base_color)
            else:
                r = p.add_run(inner)
                set_run_font(r, base_size, True, base_italic, base_color)
        elif tok.startswith("`") and tok.endswith("`"):
            r = p.add_run(tok[1:-1])
            set_run_font(r, base_size, True if base_bold else False, base_italic, COLOR_CODE)
        elif tok.startswith("*") and tok.endswith("*"):
            r = p.add_run(tok[1:-1])
            set_run_font(r, base_size, base_bold, True, base_color)
        pos = m.end()
    if pos < len(text):
        r = p.add_run(text[pos:])
        set_run_font(r, base_size, base_bold, base_italic, base_color)


def set_paragraph_bottom_border(p, hex_color="8F1D18", sz="8"):
    pPr = p._p.get_or_add_pPr()
    pBdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="{sz}" w:space="4" w:color="{hex_color}"/></w:pBdr>'
    )
    pPr.append(pBdr)


def set_callout_style(p):
    pPr = p._p.get_or_add_pPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="FAF8F7"/>')
    pBdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}>'
        f'<w:left w:val="single" w:sz="24" w:space="8" w:color="8F1D18"/>'
        f'<w:top w:val="single" w:sz="4" w:space="4" w:color="E8DFDC"/>'
        f'<w:bottom w:val="single" w:sz="4" w:space="4" w:color="E8DFDC"/>'
        f'<w:right w:val="single" w:sz="4" w:space="8" w:color="E8DFDC"/>'
        f'</w:pBdr>'
    )
    pPr.append(shd)
    pPr.append(pBdr)


def set_cell_shading(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>'))


def set_cell_margins(cell, top=80, bottom=80, left=110, right=110):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(
        f'<w:tcMar {nsdecls("w")}>'
        f'<w:top w:w="{top}" w:type="dxa"/>'
        f'<w:bottom w:w="{bottom}" w:type="dxa"/>'
        f'<w:left w:w="{left}" w:type="dxa"/>'
        f'<w:right w:w="{right}" w:type="dxa"/>'
        f'</w:tcMar>'
    )
    tcPr.append(tcMar)


def style_table(tbl):
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tblPr = tbl._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="8" w:space="0" w:color="8F1D18"/>'
        f'<w:bottom w:val="single" w:sz="8" w:space="0" w:color="8F1D18"/>'
        f'<w:left w:val="single" w:sz="4" w:space="0" w:color="D6C7C4"/>'
        f'<w:right w:val="single" w:sz="4" w:space="0" w:color="D6C7C4"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="E5DCDA"/>'
        f'<w:insideV w:val="single" w:sz="4" w:space="0" w:color="E5DCDA"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)


def add_page_number_footer(section):
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r1 = p.add_run("Trầm Hương Thanh Hằng · Nhóm 06 (EC213.R12)  |  Trang ")
    set_run_font(r1, 10, False, True, COLOR_MUTED)
    fld = parse_xml(r'<w:fldSimple %s w:instr="PAGE"/>' % nsdecls("w"))
    p._p.append(fld)


def render_table(doc, lines):
    rows = []
    for idx, line in enumerate(lines):
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if idx == 1 and all(re.fullmatch(r":?-{2,}:?", c) for c in cells):
            continue
        rows.append(cells)
    if not rows:
        return
    ncols = len(rows[0])
    tbl = doc.add_table(rows=len(rows), cols=ncols)
    style_table(tbl)
    for r_idx, row_vals in enumerate(rows):
        row = tbl.rows[r_idx]
        trPr = row._tr.get_or_add_trPr()
        trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        if r_idx == 0:
            trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
        for c_idx in range(ncols):
            val = row_vals[c_idx] if c_idx < len(row_vals) else ""
            cell = row.cells[c_idx]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_margins(cell, top=75, bottom=75, left=100, right=100)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.15
            if r_idx == 0:
                set_cell_shading(cell, "8F1D18")
                add_formatted_runs(p, val, base_size=11, base_bold=True, base_color=RGBColor(0xFF, 0xFF, 0xFF))
            else:
                if r_idx % 2 == 0:
                    set_cell_shading(cell, "FAF7F5")
                add_formatted_runs(p, val, base_size=11, base_bold=False, base_color=COLOR_TEXT)
    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)


def build_docx():
    with open(MD_PATH, encoding="utf-8") as f:
        lines = [line.rstrip("\n") for line in f]

    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.left_margin = Cm(2.5)
    sec.right_margin = Cm(2.0)
    sec.top_margin = Cm(2.0)
    sec.bottom_margin = Cm(2.0)
    add_page_number_footer(sec)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(13)

    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if not stripped or stripped == "---":
            i += 1
            continue

        # Title Banner
        if line.startswith("# "):
            p_kicker = doc.add_paragraph()
            p_kicker.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_kicker.paragraph_format.space_before = Pt(0)
            p_kicker.paragraph_format.space_after = Pt(2)
            rk = p_kicker.add_run("TRƯỜNG ĐẠI HỌC CÔNG NGHỆ THÔNG TIN – ĐHQG TP.HCM  |  NHÓM 06 (EC213.R12)")
            set_run_font(rk, 10.5, True, False, COLOR_MUTED)

            p_title = doc.add_paragraph()
            p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_title.paragraph_format.space_before = Pt(2)
            p_title.paragraph_format.space_after = Pt(4)
            rt = p_title.add_run(line[2:].strip().upper())
            set_run_font(rt, 16, True, False, COLOR_PRIMARY)

            p_sub = doc.add_paragraph()
            p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_sub.paragraph_format.space_before = Pt(0)
            p_sub.paragraph_format.space_after = Pt(10)
            rs = p_sub.add_run("Đề tài: Cơ sở kinh doanh Trầm Hương Thanh Hằng  ·  Phiên bản Odoo 18 Community")
            set_run_font(rs, 11.5, False, True, COLOR_MUTED)
            set_paragraph_bottom_border(p_sub, "8F1D18", "12")
            i += 1
            continue

        # H2
        if line.startswith("## "):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(12)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.keep_with_next = True
            add_formatted_runs(p, line[3:].strip(), base_size=14, base_bold=True, base_color=COLOR_PRIMARY)
            set_paragraph_bottom_border(p, "8F1D18", "6")
            i += 1
            continue

        # H3
        if line.startswith("### "):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(8)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.keep_with_next = True
            add_formatted_runs(p, line[4:].strip(), base_size=13, base_bold=True, base_color=COLOR_PRIMARY)
            i += 1
            continue

        # Table block
        if stripped.startswith("|"):
            tbl_lines = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                tbl_lines.append(lines[i])
                i += 1
            render_table(doc, tbl_lines)
            continue

        # Blockquote callout
        if stripped.startswith(">"):
            quote_lines = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                content = lines[i].strip()[1:].strip()
                if content:
                    quote_lines.append(content)
                i += 1
            for q_idx, q_txt in enumerate(quote_lines):
                p = doc.add_paragraph()
                p.paragraph_format.left_indent = Cm(0.4)
                p.paragraph_format.right_indent = Cm(0.2)
                p.paragraph_format.space_before = Pt(3 if q_idx == 0 else 1)
                p.paragraph_format.space_after = Pt(4 if q_idx == len(quote_lines) - 1 else 2)
                p.paragraph_format.line_spacing = 1.2
                set_callout_style(p)
                add_formatted_runs(p, q_txt, base_size=12, base_color=COLOR_TEXT)
            continue

        # Indented bullet (4 spaces or 2 spaces + -)
        m_sub_bullet = re.match(r"^\s{2,}[-*]\s+(.*)$", line)
        if m_sub_bullet:
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(1.25)
            p.paragraph_format.first_line_indent = Cm(-0.35)
            p.paragraph_format.space_before = Pt(1.5)
            p.paragraph_format.space_after = Pt(1.5)
            p.paragraph_format.line_spacing = 1.25
            add_formatted_runs(p, "◦  " + m_sub_bullet.group(1), base_size=12.5)
            i += 1
            continue

        # Top bullet
        m_bullet = re.match(r"^[-*]\s+(.*)$", line)
        if m_bullet:
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.75)
            p.paragraph_format.first_line_indent = Cm(-0.35)
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.line_spacing = 1.25
            add_formatted_runs(p, "•  " + m_bullet.group(1), base_size=13)
            i += 1
            continue

        # Numbered item
        m_num = re.match(r"^(\d+\.)\s+(.*)$", stripped)
        if m_num:
            indent_level = len(line) - len(line.lstrip(" "))
            p = doc.add_paragraph()
            if indent_level >= 2:
                p.paragraph_format.left_indent = Cm(1.3)
                p.paragraph_format.first_line_indent = Cm(-0.45)
                sz = 12.5
            else:
                p.paragraph_format.left_indent = Cm(0.75)
                p.paragraph_format.first_line_indent = Cm(-0.45)
                sz = 13
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.line_spacing = 1.25
            r_num = p.add_run(m_num.group(1) + " ")
            set_run_font(r_num, sz, True, False, COLOR_PRIMARY)
            add_formatted_runs(p, m_num.group(2), base_size=sz)
            i += 1
            continue

        # Plain paragraph
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.line_spacing = 1.3
        add_formatted_runs(p, stripped, base_size=13)
        i += 1

    doc.save(DOCX_PATH)
    print(f"Saved DOCX: {DOCX_PATH} ({os.path.getsize(DOCX_PATH)} bytes)")
    verify_docx_zero_leak()


def verify_docx_zero_leak():
    env_secrets = []
    if os.path.exists(ENV_PATH):
        with open(ENV_PATH, encoding="utf-8") as f:
            for line in f:
                s = line.strip()
                if not s or s.startswith("#") or "=" not in s:
                    continue
                k, v = s.split("=", 1)
                v = v.strip().strip('"').strip("'")
                if any(t in k.upper() for t in ["PASS", "SECRET", "KEY", "TOKEN"]) and len(v) >= 6:
                    env_secrets.append((k.strip(), v))

    forbidden = [
        "IELTS",
        "Nhóm 3",
        "Hoàng Phương Nhật Nam",
        "signatureofyouth",
        "EC213.Q12",
        "Outlook",
        "Entra",
        "Exchange Online",
    ]

    with zipfile.ZipFile(DOCX_PATH) as z:
        xml_text = ""
        for name in z.namelist():
            if name.startswith("word/") and name.endswith(".xml"):
                xml_text += z.read(name).decode("utf-8", errors="ignore")
        for k, v in env_secrets:
            assert v not in xml_text, f"SECRET LEAK in DOCX XML: {k}"
        for bad in forbidden:
            assert bad not in xml_text, f"FORBIDDEN TERM in DOCX XML: {bad}"
        fonts = set(re.findall(r'w:ascii="([^"]+)"', xml_text))
        print("Fonts in DOCX XML:", fonts)
    print("DOCX Zero-Leak verification: ALL PASSED!")


if __name__ == "__main__":
    build_docx()
