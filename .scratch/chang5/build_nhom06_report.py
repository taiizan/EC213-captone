# -*- coding: utf-8 -*-
"""
Tạo báo cáo Nhom06_Report.docx trực tiếp từ mẫu chính thức Mau_Bao_Cao_Do_An_CRM.docx:
- Giữ nguyên trang bìa, header/footer, 3 khối SDT tự động (MỤC LỤC, DANH MỤC HÌNH, DANH MỤC BẢNG), styles gốc và sectPr
- Xóa sạch trang QUY ƯỚC TRÌNH BÀY và mọi dòng style HuongDan ([Hướng dẫn...])
- Điền đầy đủ nội dung B1 -> B10 + PHỤ LỤC theo đúng số liệu thực tế trên DB crm_thanhhang
- Tuân thủ tuyệt đối chuẩn văn phong UIT + humanizer (0 em-dash, 0 en-dash, 0 màu brochure, Times New Roman 13pt, Consolas cho code)
- Chèn ảnh sắc nét đã crop đáy và giữ ảnh gắn liền với caption (keepNext)
"""

import copy
import shutil
from pathlib import Path
from PIL import Image
import docx
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

BASE_DIR = Path(r"C:\Users\NHAN TAI\odoo crm thanh hằng")
TEMPLATE_DOCX = Path(
    r"C:\Users\NHAN TAI\.gemini\antigravity\brain\f2a7e1b9-3002-4b34-9c01-f9cc9fbff027\.user_uploaded\media_1796840940923_3202420a.docx"
)
SHOT_DIR = BASE_DIR / "output_baocao" / "screenshots" / "chang5"
OUT_NOP = BASE_DIR / "output_nopbai" / "Nhom06_Report.docx"
OUT_BC = BASE_DIR / "output_baocao" / "Nhom06_Report.docx"

FONT_MAIN = "Times New Roman"
FONT_CODE = "Consolas"
MAX_IMG_WIDTH_CM = 15.2  # A4 21cm - 3cm left - 2cm right = 16cm printable width


def set_run_font(run, font_name=FONT_MAIN, size_pt=13, bold=None, italic=None, color_rgb=None):
    run.font.name = font_name
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rFonts.set(qn(attr), font_name)
    if size_pt is not None:
        run.font.size = Pt(size_pt)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    if color_rgb is not None:
        run.font.color.rgb = RGBColor(*color_rgb)


def add_p(doc, text="", style_name="Normal", align=None, space_before=None, space_after=4, line_spacing=1.3, keep_next=False, page_break_before=False):
    p = doc.add_paragraph(style=style_name)
    pf = p.paragraph_format
    if align is not None:
        pf.alignment = align
    if space_before is not None:
        pf.space_before = Pt(space_before)
    if space_after is not None:
        pf.space_after = Pt(space_after)
    if line_spacing is not None and style_name == "Normal":
        pf.line_spacing = line_spacing
    if keep_next:
        pf.keep_with_next = True
    if page_break_before:
        pf.page_break_before = True
    if text:
        r = p.add_run(text)
        if style_name == "Normal":
            set_run_font(r, FONT_MAIN, 13, color_rgb=(0, 0, 0))
        elif style_name == "List Paragraph":
            set_run_font(r, FONT_MAIN, 13, color_rgb=(0, 0, 0))
    return p


def add_bullet(doc, lead_text: str, rest_text: str = ""):
    p = doc.add_paragraph(style="List Paragraph")
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.3
    if lead_text:
        r1 = p.add_run(lead_text)
        set_run_font(r1, FONT_MAIN, 13, bold=bool(rest_text), color_rgb=(0, 0, 0))
    if rest_text:
        r2 = p.add_run(rest_text)
        set_run_font(r2, FONT_MAIN, 13, bold=False, color_rgb=(0, 0, 0))
    return p


def add_seq_caption(doc, label: str, title_text: str, is_table: bool):
    """Tạo chú thích Caption có trường tự động SEQ Hình / SEQ Bảng đúng chuẩn mẫu thầy."""
    p = doc.add_paragraph(style="Caption")
    pf = p.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf.keep_with_next = bool(is_table)
    pf.space_before = Pt(6 if is_table else 4)
    pf.space_after = Pt(4 if is_table else 8)

    r_lbl = p.add_run(f"{label} ")
    set_run_font(r_lbl, FONT_MAIN, 12, bold=True, italic=True, color_rgb=(30, 30, 30))

    # <w:fldSimple w:instr="SEQ Hình \* ARABIC"><w:r><w:t>1</w:t></w:r></w:fldSimple>
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), f"SEQ {label} \\* ARABIC")
    r_num = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    rFonts = OxmlElement("w:rFonts")
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rFonts.set(qn(attr), FONT_MAIN)
    rPr.append(rFonts)
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), "24")
    rPr.append(sz)
    b = OxmlElement("w:b")
    rPr.append(b)
    i = OxmlElement("w:i")
    rPr.append(i)
    r_num.append(rPr)
    t_num = OxmlElement("w:t")
    t_num.text = "1"
    r_num.append(t_num)
    fld.append(r_num)
    p._p.append(fld)

    r_txt = p.add_run(f". {title_text}")
    set_run_font(r_txt, FONT_MAIN, 12, bold=False, italic=True, color_rgb=(30, 30, 30))
    return p


def add_image_with_caption(doc, img_filename: str, caption_title: str, max_w_cm: float = MAX_IMG_WIDTH_CM, max_h_cm: float = 11.5):
    img_path = SHOT_DIR / img_filename
    assert img_path.exists(), f"Missing screenshot: {img_path}"
    with Image.open(img_path) as im:
        px_w, px_h = im.size
    ratio = px_h / max(1, px_w)
    w_cm = max_w_cm
    h_cm = w_cm * ratio
    if h_cm > max_h_cm:
        h_cm = max_h_cm
        w_cm = h_cm / ratio

    p_img = doc.add_paragraph(style="Normal")
    p_img.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.keep_with_next = True
    p_img.paragraph_format.space_before = Pt(4)
    p_img.paragraph_format.space_after = Pt(2)
    run = p_img.add_run()
    run.add_picture(str(img_path), width=Cm(w_cm))
    add_seq_caption(doc, "Hình", caption_title, is_table=False)


def set_cell_shading(cell, fill_hex: str):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)


def set_table_borders(tbl):
    tblPr = tbl._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="single" w:sz="4" w:space="0" w:color="BFBFBF"/>'
        '<w:left w:val="single" w:sz="4" w:space="0" w:color="BFBFBF"/>'
        '<w:bottom w:val="single" w:sz="4" w:space="0" w:color="BFBFBF"/>'
        '<w:right w:val="single" w:sz="4" w:space="0" w:color="BFBFBF"/>'
        '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="D9D9D9"/>'
        '<w:insideV w:val="single" w:sz="4" w:space="0" w:color="D9D9D9"/>'
        "</w:tblBorders>"
    )
    tblPr.append(borders)


def add_styled_table(doc, caption_title: str, headers: list, rows: list, col_widths_cm: list):
    add_seq_caption(doc, "Bảng", caption_title, is_table=True)
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    set_table_borders(tbl)

    # Header row repeat across pages
    trPr = tbl.rows[0]._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))
    trPr.append(OxmlElement("w:cantSplit"))

    for c_idx, h_txt in enumerate(headers):
        cell = tbl.rows[0].cells[c_idx]
        cell.width = Cm(col_widths_cm[c_idx])
        set_cell_shading(cell, "EDEFF2")
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.15
        r = p.add_run(str(h_txt))
        set_run_font(r, FONT_MAIN, 11.5, bold=True, color_rgb=(0, 0, 0))

    for r_idx, row_vals in enumerate(rows):
        tr = tbl.rows[r_idx + 1]
        tr._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        bg = "FAFAFA" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row_vals):
            cell = tr.cells[c_idx]
            cell.width = Cm(col_widths_cm[c_idx])
            set_cell_shading(cell, bg)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.line_spacing = 1.15
            r = p.add_run(str(val))
            set_run_font(r, FONT_MAIN, 11.5, bold=False, color_rgb=(0, 0, 0))

    add_p(doc, "", space_after=4)
    return tbl


def add_code_block(doc, title: str, code_text: str):
    p_ttl = add_p(doc, title, space_before=6, space_after=2, keep_next=True)
    for r in p_ttl.runs:
        set_run_font(r, FONT_MAIN, 12, bold=True, color_rgb=(0, 0, 0))

    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.rows[0].cells[0]
    cell.width = Cm(15.5)
    set_cell_shading(cell, "F5F7FA")
    set_table_borders(tbl)
    lines = code_text.splitlines()
    for i, ln in enumerate(lines):
        p = cell.paragraphs[0] if i == 0 else cell.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(1)
        p.paragraph_format.line_spacing = 1.05
        r = p.add_run(ln)
        set_run_font(r, FONT_CODE, 8.5, color_rgb=(20, 20, 20))
    add_p(doc, "", space_after=4)


def fill_cover_page(doc):
    # Replace cover paragraphs [0..11] cleanly preserving template alignment & styles
    replacements = {
        "[TÊN TRƯỜNG]": "TRƯỜNG ĐẠI HỌC CÔNG NGHỆ THÔNG TIN - ĐHQG TP.HCM",
        "[TÊN KHOA]": "KHOA HỆ THỐNG THÔNG TIN",
        "Triển khai Odoo CRM cho [tên doanh nghiệp]": "Triển khai Odoo CRM cho Cơ sở Kinh doanh Trầm Hương Thanh Hằng",
        "Nhóm [XX]": "Nhóm 06 - Lớp EC213.R12",
        "GV: Văn Đức Sơn Hà": "GV: ThS. Văn Đức Sơn Hà",
        "[Thành phố], tháng [..] năm [....]": "TP. Hồ Chí Minh, tháng 12 năm 2026",
    }
    for p in doc.paragraphs[:18]:
        txt = p.text.strip()
        if txt in replacements:
            new_val = replacements[txt]
            # Preserve first run formatting
            if p.runs:
                p.runs[0].text = new_val
                for extra in p.runs[1:]:
                    extra.text = ""
                set_run_font(p.runs[0], FONT_MAIN)

    # Cover table 0: Member list (4 members; delete 5th blank row)
    t_mem = doc.tables[0]
    members = [
        ("1", "24521546", "La Vi Nhân Tài", "Nhóm trưởng, quản trị hệ thống, API và Webhook"),
        ("2", "24520499", "Nguyễn Chí Hiếu", "Quản trị sản phẩm, quy trình bán hàng, kiểm thử"),
        ("3", "24520038", "Chu Huỳnh Khánh An", "Quản trị khách hàng, CSKH, Automation Rules"),
        ("4", "24521383", "Ngụy Trọng Phúc", "Quản trị đơn bán, báo cáo Dashboard và CLV"),
    ]
    for idx, row_data in enumerate(members, start=1):
        row = t_mem.rows[idx]
        for c_i, val in enumerate(row_data):
            cell = row.cells[c_i]
            cell.text = ""
            r = cell.paragraphs[0].add_run(val)
            set_run_font(r, FONT_MAIN, 12)
    # Remove unused 5th member row
    if len(t_mem.rows) > 5:
        t_mem._tbl.remove(t_mem.rows[5]._tr)

    # Cover table 1: URL database & Video link
    t_info = doc.tables[1]
    t_info.rows[1].cells[1].text = ""
    r_url = t_info.rows[1].cells[1].paragraphs[0].add_run("https://odoo.tramhuongthanhhang.me")
    set_run_font(r_url, FONT_MAIN, 12, bold=True)

    t_info.rows[2].cells[1].text = ""
    r_vid = t_info.rows[2].cells[1].paragraphs[0].add_run("https://youtu.be/[DIEN_LINK_VIDEO_B11_NHOM06]")
    set_run_font(r_vid, FONT_MAIN, 12)


def strip_template_body_from_quyuoc(doc):
    """Giữ từ đầu file đến hết khối DANH MỤC BẢNG (sdt), xóa sạch QUY ƯỚC TRÌNH BÀY và thân mẫu cũ."""
    body = doc._body._body
    # Also remove [Hướng dẫn: mục lục tự động...] right below MỤC LỤC SDT
    children = list(body)
    cut_idx = None
    for i, ch in enumerate(children):
        tag = ch.tag.split("}")[-1]
        if tag == "p":
            txt = "".join(t.text or "" for t in ch.findall(".//w:t", {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"})).strip()
            pStyle = ch.find("./w:pPr/w:pStyle", {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"})
            st = pStyle.attrib.get("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}val") if pStyle is not None else ""
            if st == "HuongDan" and "mục lục tự động" in txt.lower():
                body.remove(ch)
            elif "QUY ƯỚC TRÌNH BÀY" in txt:
                cut_idx = i
                break

    assert cut_idx is not None, "Could not locate QUY ƯỚC TRÌNH BÀY marker"
    # Remove everything from cut_idx up to (excluding) w:sectPr at the very end
    children_now = list(body)
    # Re-find cut_idx in updated list
    start_rm = None
    for i, ch in enumerate(children_now):
        txt = "".join(t.text or "" for t in ch.findall(".//w:t", {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"})).strip()
        if "QUY ƯỚC TRÌNH BÀY" in txt:
            start_rm = i
            break
    for ch in children_now[start_rm:]:
        if ch.tag.split("}")[-1] != "sectPr":
            body.remove(ch)


def add_plain_note(doc, text: str, space_after=4):
    return add_p(doc, text, style_name="Normal", space_before=1, space_after=space_after)


def build_b1_to_b10(doc):
    # ============================================================
    # B1. Mô tả case study
    # ============================================================
    add_p(doc, "B1. Mô tả case study", style_name="Heading1", page_break_before=True)

    add_p(doc, "1.1. Giới thiệu doanh nghiệp", style_name="Heading2")
    add_styled_table(
        doc,
        "Thông tin doanh nghiệp Trầm Hương Thanh Hằng",
        ["Nội dung", "Mô tả"],
        [
            ["Tên doanh nghiệp", "Cơ sở Kinh doanh Trầm Hương Thanh Hằng"],
            ["Ngành", "Thương mại bán lẻ và phân phối sỉ sản phẩm trầm hương, gỗ quý và dụng cụ thưởng trầm"],
            ["Quy mô", "4 nhân sự chính vận hành CRM; 36 mã hàng; 39 khách hàng và 12 doanh nghiệp có người liên hệ trên hệ thống; tổng doanh số đơn xác nhận đạt 81.361.500 VNĐ"],
            ["Sản phẩm chính", "7 nhóm sản phẩm thuần thương mại: Chuỗi vòng trầm hương và gỗ quý (gỗ sưa, tử đàn), Nhang trầm và đàn hương, Lư xông trầm (gốm, đồng, điện), Tượng gỗ trầm, Cảnh gỗ trầm trưng bày, Trầm hút thuốc và Phụ kiện thưởng trầm"],
            ["Kênh bán hàng", "Cửa hàng tại 64 Cộng Hòa (Phường 4, Quận Tân Bình, TP.HCM, hotline 0824.656.747), Website WordPress / WooCommerce và Fanpage Facebook gắn tham số UTM"],
        ],
        [4.5, 11.0],
    )
    add_p(
        doc,
        "Cơ sở Kinh doanh Trầm Hương Thanh Hằng chuyên phân phối các sản phẩm quà biếu, vật phẩm phong thủy và dụng cụ thưởng trầm tự nhiên theo mô hình thương mại thuần túy. Trước khi triển khai Odoo CRM, dữ liệu khách hàng từ cửa hàng, hotline, website và Facebook được ghi chép riêng lẻ bằng sổ tay và file Excel nên thường bị trùng lặp hoặc quên lịch chăm sóc lại.",
    )
    add_p(
        doc,
        "Trên website thực tế, đơn giá của 36 sản phẩm hiện để trạng thái liên hệ. Vì vậy toàn bộ mức giá bán, giá vốn và doanh thu dùng trên Odoo 18 và WooCommerce trong đồ án đều là số liệu giả định mô phỏng để kiểm thử quy trình.",
    )

    add_p(doc, "1.2. Sơ đồ tổ chức", style_name="Heading2")
    add_p(
        doc,
        "Để phù hợp với quy mô vận hành thực tế, cơ cấu tổ chức trên hệ thống được chia thành 4 bộ phận gắn với 4 tài khoản người dùng tương ứng.",
    )
    add_image_with_caption(doc, "b1_org_chart.png", "Sơ đồ tổ chức và phân quyền CRM của Trầm Hương Thanh Hằng")
    add_p(
        doc,
        "Danh sách phòng ban được khai báo trong Employees -> Departments trên Odoo 18 nhằm liên kết chặt chẽ giữa nhân sự, quyền truy cập dữ liệu và Đội Kinh Doanh.",
    )
    add_image_with_caption(doc, "b1_departments_odoo.png", "Cấu hình 4 phòng ban trên Odoo 18 (Employees -> Departments)")
    add_styled_table(
        doc,
        "Vai trò các bộ phận khớp với database Odoo",
        ["Bộ phận", "Vai trò trong CRM", "Phòng ban trên Odoo", "User Odoo phụ trách"],
        [
            ["Quản trị và Điều hành", "Quản lý toàn bộ hệ thống, phân quyền, cấu hình API và Webhook tự động hóa", "Ban Quản lí & Điều hành", "La Vi Nhân Tài (24521546@gm.uit.edu.vn, Sales All Documents)"],
            ["Marketing", "Tiếp nhận Lead từ WordPress, Facebook và email; phân nguồn UTM và chuyển giao tư vấn", "Phòng Marketing", "Nguyễn Chí Hiếu (24520499@gm.uit.edu.vn, Sales Own Documents)"],
            ["Kinh doanh", "Sàng lọc Lead, tư vấn báo giá, thương lượng, xác nhận đơn bán sỉ/lẻ và xuất hóa đơn", "Phòng Kinh Doanh", "Ngụy Trọng Phúc (24521383@gm.uit.edu.vn, Sales All Documents)"],
            ["Chăm sóc khách hàng", "Tư vấn đơn lẻ, bàn giao hướng dẫn bảo quản trầm, xử lý khiếu nại và nhắc tái mua", "Phòng Chăm sóc khách hàng", "Chu Huỳnh Khánh An (24520038@gm.uit.edu.vn, Sales Own Documents)"],
        ],
        [3.3, 5.2, 3.3, 3.7],
    )

    add_p(doc, "1.3. Vấn đề và mục tiêu", style_name="Heading2")
    add_p(
        doc,
        "Qua khảo sát quy trình bán hàng hiện tại, nhóm tổng hợp 4 vấn đề chính gây thất thoát khách hàng kèm chỉ tiêu KPI cần đạt khi áp dụng CRM:",
    )
    add_styled_table(
        doc,
        "Vấn đề quản lý khách hàng (Pain point) và KPI mục tiêu",
        ["STT", "Vấn đề (pain point)", "KPI", "Hiện tại", "Mục tiêu"],
        [
            ["P1", "Lead từ website, hotline và Facebook ghi nhận thủ công nên dễ bỏ sót người hỏi và chậm phản hồi ngoài giờ", "Tỷ lệ Lead có lịch gọi trong 24h", "60%", "100%"],
            ["P2", "Lịch sử tư vấn nằm rải rác ở nhiều nơi, nhân viên không nắm được nhu cầu cũ của khách dẫn đến tỷ lệ chốt đơn thấp", "Tỷ lệ chuyển đổi chốt đơn (Win Rate)", "15%", ">= 25%"],
            ["P3", "Cơ hội quá hạn chốt hoặc khách đã mua nhang trầm chưa có lịch nhắc chăm sóc lại nên giảm tỷ lệ mua lặp lại", "Tỷ lệ cơ hội mở có bước tiếp theo (Next Activity)", "75%", "100% (0 quá hạn > 7 ngày)"],
            ["P4", "Nhân viên mới mất 15 đến 20 phút tra 36 mã trầm để chọn quà theo Ngũ Hành; trưởng nhóm phải lọc tay từng cơ hội thiếu lịch hẹn", "Thời gian gợi ý quà trầm và kiểm tra Pipeline", "15-20 phút/lần", "< 15 giây (AI Agent)"],
        ],
        [1.45, 5.95, 3.4, 2.1, 2.6],
    )

    add_p(doc, "1.4. Các app Odoo sử dụng", style_name="Heading2")
    add_p(
        doc,
        "Hệ thống chạy trên Odoo 18 Community (Docker và PostgreSQL 16) tại địa chỉ https://odoo.tramhuongthanhhang.me. Theo hướng dẫn phương án tương đương cho bản Community, nhóm viết thêm hai module Python để bổ sung phần tùy biến nghiệp vụ, mẫu in PDF và bảng điều khiển KPI.",
    )
    add_styled_table(
        doc,
        "Danh sách các app Odoo sử dụng",
        ["App Odoo", "Lý do chọn", "Giải quyết pain point"],
        [
            ["CRM", "Theo dõi tập trung toàn bộ Lead và Pipeline 5 giai đoạn từ khi tiếp nhận đến khi chốt đơn hoặc ghi nhận lý do thất bại", "P1, P2, P3"],
            ["Sales & Invoicing", "Quản lý danh mục 36 sản phẩm, lập báo giá kèm chiết khấu từ cơ hội, xác nhận đơn bán và ghi nhận thanh toán hóa đơn", "P2"],
            ["Contacts & Calendar", "Lưu trữ tập trung thông tin công ty, người liên hệ và đặt lịch hẹn xem mẫu trầm trực tiếp tại cửa hàng", "P1, P2"],
            ["Employees", "Thiết lập cơ cấu 4 phòng ban và gắn nhân viên với tài khoản người dùng phục vụ phân quyền", "P1"],
            ["Project (tương đương Helpdesk)", "Theo dõi phiếu chăm sóc sau bán hàng theo 3 trạng thái đến khi Đã giải quyết", "P3"],
            ["th_crm_social_webhook & th_crm_social_report", "Lưu lịch sử tương tác đa kênh gắn với cơ hội, xuất báo cáo tổng hợp PDF và hiển thị Dashboard KPI", "P1, P2, P3"],
        ],
        [4.9, 7.9, 2.7],
    )

    # ============================================================
    # B2. Quy trình CRM điển hình
    # ============================================================
    add_p(doc, "B2. Quy trình CRM điển hình", style_name="Heading1")

    add_p(doc, "2.1. Quy trình được chọn", style_name="Heading2")
    add_p(
        doc,
        "Nhóm lựa chọn Quy trình Tư vấn, Bán hàng và Chăm sóc Khách hàng Trầm Hương làm quy trình chuẩn xuyên suốt của cửa hàng. Quy trình bắt đầu từ lúc Marketing tiếp nhận đầu mối đa kênh, chuyển qua Kinh doanh sàng lọc, báo giá, thương lượng chốt đơn (hoặc xử lý thất bại), rồi kết thúc ở bộ phận CSKH bàn giao hướng dẫn bảo quản trầm và hẹn tái mua.",
    )

    add_p(doc, "2.2. Sơ đồ BPMN", style_name="Heading2")
    add_p(
        doc,
        "Sơ đồ được vẽ trên phần mềm Camunda Modeler Desktop 5.44.0 và lưu thành file Nhom06_QuyTrinh_TuVanBanHang.bpmn. Mô hình gồm Pool Khách hàng bên ngoài và Pool Trầm Hương Thanh Hằng chia thành 3 Lane phòng ban, tích hợp 2 cổng rẽ nhánh (Gateway), 5 luồng trao đổi thông điệp và 10 bước công việc từ T01 đến T10.",
    )
    add_image_with_caption(doc, "b2_bpmn.png", "Sơ đồ quy trình BPMN Tư vấn, Bán hàng và Chăm sóc Khách hàng Trầm Hương", max_h_cm=10.5)

    add_p(doc, "2.3. Mô tả các task", style_name="Heading2")
    add_styled_table(
        doc,
        "Mô tả các task trong quy trình",
        ["Mã", "Tên task", "Người thực hiện (lane)", "Đầu vào", "Đầu ra", "App/màn hình Odoo"],
        [
            ["T01", "Tiếp nhận và phân loại Lead", "Phòng Marketing", "Form WordPress, Email hoặc yêu cầu tư vấn từ khách", "Bản ghi Lead gắn nguồn, thẻ sản phẩm và Sales Team", "CRM -> Leads"],
            ["T02", "Sàng lọc và chuyển đổi cơ hội", "Phòng Kinh Doanh", "Lead hợp lệ cần xác minh nhu cầu và ngân sách", "Hoạt động gọi điện (Call) và chuyển đổi thành cơ hội", "CRM -> Leads -> Convert"],
            ["T03", "Lưu hồ sơ và đánh dấu Lost Lead", "Phòng Kinh Doanh", "Lead ngoài danh mục trầm tự nhiên (nhánh Không)", "Lead chuyển trạng thái Lost kèm lý do thất bại", "CRM -> Leads -> Lost"],
            ["T04", "Tư vấn mẫu trầm và gửi báo giá", "Phòng Kinh Doanh", "Cơ hội tiềm năng (nhánh Có) và bảng giá 36 sản phẩm", "Báo giá hoàn chỉnh gửi cho khách", "CRM -> New Quotation / Sales"],
            ["T05", "Tiếp nhận phản hồi và thương lượng", "Phòng Kinh Doanh", "Phản hồi của khách qua Chatter, email hoặc lịch hẹn", "Ghi chú thương lượng và cập nhật cột trên Pipeline", "CRM -> Pipeline (Chatter)"],
            ["T06", "Đánh dấu Lost và lên lịch tái tiếp cận", "Phòng Kinh Doanh", "Khách từ chối báo giá (nhánh Không tại Gateway 2)", "Cơ hội Lost kèm lý do; hẹn liên hệ lại sau 30 ngày", "CRM -> Pipeline -> Lost"],
            ["T07", "Xác nhận đơn bán và đánh dấu Won", "Phòng Kinh Doanh", "Khách đồng ý chốt đơn (nhánh Có tại Gateway 2)", "Đơn bán xác nhận (Sales Order) và cơ hội chuyển Won", "Sales -> Orders -> Confirm / CRM"],
            ["T08", "Xuất hóa đơn và ghi nhận thanh toán", "Phòng Kinh Doanh", "Đơn bán đã xác nhận", "Hóa đơn đã vào sổ và ghi nhận thanh toán (Paid)", "Invoicing -> Customer Invoices"],
            ["T09", "Bàn giao hàng và gửi hướng dẫn bảo quản", "Phòng CSKH", "Đơn hàng đã thu tiền hoặc giao COD", "Phiếu hỗ trợ trạng thái Đã giải quyết kèm tin nhắn hướng dẫn", "Project (Helpdesk sau bán)"],
            ["T10", "Lên lịch chăm sóc và nhắc tái mua", "Phòng CSKH", "Khách hàng hoàn tất đơn hàng đầu tiên", "Lịch Activity gọi hỏi thăm và nhắc tái mua trầm nụ", "CRM -> Pipeline (Activities)"],
        ],
        [1.15, 2.95, 2.3, 3.0, 3.3, 2.8],
    )

    add_p(doc, "2.4. Thực hiện quy trình trên Odoo", style_name="Heading2")
    add_p(
        doc,
        "Nhóm chạy thử trọn vẹn quy trình trên cơ sở dữ liệu Odoo với khách hàng chính là Hệ thống Spa Thiền Việt. Song song với luồng chốt đơn thành công từ đầu đến cuối, nhóm cũng chạy đủ hai nhánh thất bại tại cổng Gateway 1 và Gateway 2 để kiểm chứng toàn bộ quy trình.",
    )
    b2_steps = [
        (
            "Khi khách hàng gửi yêu cầu tư vấn từ kênh tiếp thị, Marketing vào CRM -> Leads -> New để tạo mới hồ sơ, điền thông tin liên hệ và gắn Đội Kinh Doanh phụ trách.",
            "b2_t01_lead.png",
            "T01 Tiếp nhận và phân loại Lead trên màn hình CRM Leads",
        ),
        (
            "Nhân viên kinh doanh gọi xác nhận nhu cầu mua 20 lư điện và 30 hộp nụ trầm, sau đó bấm Convert to Opportunity để đưa khách hàng lên bảng Pipeline của Đội Sỉ & B2B.",
            "b2_t02_qualify_convert.png",
            "T02 Sàng lọc nhu cầu và chuyển đổi thành cơ hội cho Hệ thống Spa Thiền Việt",
        ),
        (
            "Trường hợp khách hỏi mua mặt hàng ngoài danh mục trầm hương tự nhiên (nhánh Không tại cổng kiểm tra thứ nhất), nhân viên bấm nút Lost và chọn lý do thất bại phù hợp.",
            "b2_t03_lost_lead.png",
            "T03 Đánh dấu Lost Lead cho nhu cầu ngoài danh mục trầm tự nhiên",
        ),
        (
            "Với cơ hội đạt yêu cầu, nhân viên bấm New Quotation ngay từ màn hình cơ hội, thêm đủ 20 lư điện và 30 hộp nụ trầm kèm thuế VAT 10% rồi gửi báo giá S00005 cho khách.",
            "b2_t04_quotation.png",
            "T04 Tạo và gửi báo giá S00005 từ cơ hội trên Odoo Sales",
        ),
        (
            "Mọi phản hồi trao đổi với khách về chiết khấu và tiến độ giao hàng được ghi chép trực tiếp vào khung Chatter của cơ hội để cả nhóm cùng theo dõi.",
            "b2_t05_negotiate_chatter.png",
            "T05 Ghi nhận trao đổi thương lượng trên khung Chatter của cơ hội",
        ),
        (
            "Nếu khách từ chối vì không kịp tiến độ giao gấp (nhánh Không tại cổng kiểm tra thứ hai), nhân viên đánh dấu cơ hội là Lost kèm lý do cụ thể để làm dữ liệu phân tích sau này.",
            "b2_t06_lost_opp.png",
            "T06 Đánh dấu Lost cho cơ hội không kịp tiến độ giao hàng",
        ),
        (
            "Khi Hệ thống Spa Thiền Việt đồng ý chốt đơn, nhân viên bấm Confirm trên báo giá để chuyển thành đơn bán chính thức và đưa cơ hội sang cột Chốt đơn (Won) trên Pipeline.",
            "b2_t07_won_so.png",
            "T07 Đưa cơ hội sang cột Chốt đơn trên bảng Kanban Pipeline",
        ),
        (
            "Từ đơn bán đã xác nhận, bộ phận kinh doanh tạo hóa đơn bán hàng, bấm Confirm rồi Register Payment để chuyển hóa đơn sang trạng thái Paid.",
            "b2_t08_invoice_paid.png",
            "T08 Xuất hóa đơn INV/2026/00003 và ghi nhận thanh toán hoàn tất",
        ),
        (
            "Phòng CSKH tiếp nhận đơn đã thanh toán trên dự án chăm sóc sau bán, gửi hướng dẫn cách bảo quản nụ trầm và chuyển thẻ công việc sang trạng thái Solved.",
            "b2_t09_cskh_task.png",
            "T09 Bàn giao hàng và hoàn tất phiếu hướng dẫn bảo quản trầm trên Project",
        ),
        (
            "Cuối cùng, nhân viên CSKH tạo một Activity mới với thời hạn 30 ngày sau ngày giao hàng để nhắc lịch gọi hỏi thăm và tư vấn mua thêm nhang nụ định kỳ.",
            "b2_t10_reengage_activity.png",
            "T10 Tạo lịch Activity chăm sóc và nhắc tái mua sau bán hàng",
        ),
    ]
    for desc, fn, cap in b2_steps:
        add_plain_note(doc, desc, space_after=3)
        add_image_with_caption(doc, fn, cap, max_h_cm=9.0)

    add_p(doc, "2.5. Bản ghi đã dùng", style_name="Heading2")
    add_styled_table(
        doc,
        "Bản ghi dùng để chạy quy trình",
        ["Loại bản ghi", "Tên bản ghi trên Odoo", "Task/nhánh liên quan"],
        [
            ["Khách hàng", "Hệ thống Spa Thiền Việt (kh008@thanhhang.example.com)", "Khách hàng chính của quy trình"],
            ["Lead mở đầu", "Yêu cầu tư vấn quà trầm doanh nghiệp - Hệ thống Spa Thiền Việt", "T01 (Tiếp nhận Lead)"],
            ["Lead thất bại", "Hỏi mua sáp thơm tổng hợp ngoài danh mục trầm tự nhiên", "T03 (Nhánh Không cổng 1)"],
            ["Cơ hội (nhánh chốt được)", "[CH-010] Cung cấp 20 lư điện & 30 hộp nụ trầm - Spa Thiền Việt", "T02, T04, T05, T07, T10 (Nhánh Có Won)"],
            ["Cơ hội (nhánh thất bại)", "[CH-015] Đặt gấp 30 hộp quà Trầm Hương - Spa Thiền Việt", "T06 (Nhánh Không cổng 2)"],
            ["Báo giá / đơn bán", "S00005 (19.635.000 VNĐ đã bao gồm VAT 10%)", "T04, T07"],
            ["Hóa đơn", "INV/2026/00003 (Posted / Paid)", "T08"],
            ["Phiếu CSKH", "Bàn giao 20 lư điện và gửi hướng dẫn bảo quản trầm - Hệ thống Spa Thiền Việt", "T09 (Solved)"],
        ],
        [3.6, 8.1, 3.8],
    )

    # ============================================================
    # B3. Giá trị vòng đời khách hàng (CLV)
    # ============================================================
    add_p(doc, "B3. Giá trị vòng đời khách hàng (CLV)", style_name="Heading1")

    add_p(doc, "3.1. Dữ liệu", style_name="Heading2")
    add_p(
        doc,
        "Nhóm lọc danh sách các đơn bán đã xác nhận (Sales Order) tại menu Sales -> Orders và xuất dữ liệu sang tệp CSV trong giai đoạn 4 tháng từ 09/2026 đến 12/2026. Kết quả thu được 13 đơn hàng của 11 khách hàng riêng biệt với tổng doanh thu 81.361.500 VNĐ. Các cột được trích xuất gồm: Order Reference, Order Date, Customer, Customer Email, Salesperson, Sales Team, Status, Untaxed Amount và Total.",
    )
    add_image_with_caption(doc, "b3_sales_orders_confirmed.png", "Danh sách đơn bán đã xác nhận trên Odoo dùng để xuất dữ liệu tính CLV")

    add_p(doc, "3.2. Công thức CLV", style_name="Heading2")
    add_p(
        doc,
        "Chỉ số CLV ước tính lợi nhuận gộp mà một khách hàng có thể mang lại cho cửa hàng trong suốt chu kỳ mua lặp lại. Nhóm áp dụng công thức: CLV = AOV x F x M x T.",
    )
    add_styled_table(
        doc,
        "Tham số trong công thức CLV",
        ["Tham số", "Ký hiệu", "Ý nghĩa", "Cách lấy số liệu"],
        [
            ["Giá trị đơn trung bình", "AOV", "Số tiền trung bình khách hàng chi trả cho mỗi đơn hàng (VNĐ/đơn)", "Lấy tổng doanh thu của khách hàng chia cho số đơn đã xác nhận trên Odoo"],
            ["Tần suất mua mỗi năm", "F", "Số lần khách hàng quay lại mua dự kiến trong một năm (đơn/năm)", "Lấy số đơn trong 4 tháng thực tế (09/2026 đến 12/2026) nhân hệ số 3 để quy đổi ra năm"],
            ["Tỷ suất lợi nhuận gộp", "M", "Tỷ lệ lợi nhuận gộp sau khi trừ giá vốn sản phẩm", "Dùng mức giả định mô phỏng 35% (0,35) cho nhóm mặt hàng trầm hương và quà tặng"],
            ["Số năm gắn bó", "T", "Thời gian trung bình khách hàng tiếp tục quay lại mua hàng", "Giả định 3 năm dựa trên chu kỳ tiêu dùng nhang trầm và biếu tặng lễ Tết"],
        ],
        [3.4, 1.5, 5.2, 5.4],
    )

    add_p(doc, "3.3. Kết quả CLV", style_name="Heading2")
    clv_rows = [
        ["Hệ thống Spa Thiền Việt", "19.635.000", "3", "35%", "3", "61.850.250", "Nhóm A"],
        ["Phan Quốc Dũng", "12.155.000", "3", "35%", "3", "38.288.250", "Nhóm A"],
        ["Công ty CP TM Á Đông", "10.208.000", "3", "35%", "3", "32.155.200", "Nhóm A"],
        ["Võ Minh Khang", "3.899.500", "6", "35%", "3", "24.566.850", "Nhóm B"],
        ["Nguyễn Minh Anh", "6.600.000", "3", "35%", "3", "20.790.000", "Nhóm B"],
        ["Lý Gia Hưng", "5.742.000", "3", "35%", "3", "18.087.300", "Nhóm B"],
        ["Nguyễn Ngọc Thảo Vy", "4.950.000", "3", "35%", "3", "15.592.500", "Nhóm B"],
        ["Trần Thị Thu Hà", "4.510.000", "3", "35%", "3", "14.206.500", "Nhóm C"],
        ["CH Phong Thủy Minh Tâm", "4.372.500", "3", "35%", "3", "13.773.375", "Nhóm C"],
        ["Đỗ Hoàng Yến", "2.051.500", "6", "35%", "3", "12.924.450", "Nhóm C"],
        ["Trần Quốc Huy", "1.287.000", "3", "35%", "3", "4.054.050", "Nhóm C"],
    ]
    add_styled_table(
        doc,
        "CLV của các khách hàng",
        ["Khách hàng", "Giá trị đơn TB", "Số lần mua/năm", "Tỷ suất LN", "Số năm gắn bó", "CLV (VNĐ)", "Nhóm"],
        clv_rows,
        [3.6, 2.7, 2.1, 1.5, 1.3, 2.7, 1.6],
    )
    add_p(
        doc,
        "Tổng CLV dự kiến trong 3 năm của 11 khách hàng hiện có đạt 256.288.725 VNĐ. Ba khách hàng đứng đầu gồm Spa Thiền Việt, Phan Quốc Dũng và Công ty Á Đông đóng góp hơn 51% tổng giá trị này.",
    )

    add_p(doc, "3.4. Phân nhóm khách hàng và hành động đề xuất", style_name="Heading2")
    add_styled_table(
        doc,
        "Phân nhóm khách hàng theo CLV",
        ["Nhóm khách hàng", "Tiêu chí (theo CLV)", "Số khách hàng", "Hành động đề xuất"],
        [
            ["Nhóm A (VIP)", "CLV >= 30.000.000 VNĐ", "3", "Gắn thẻ VIP để trưởng nhóm theo sát mọi cơ hội phát sinh; gửi mẫu thử trầm cao cấp trước lễ Tết và áp dụng mức chiết khấu đơn sỉ 10% đến 15%."],
            ["Nhóm B (Tiềm năng)", "15.000.000 <= CLV < 30.000.000 VNĐ", "4", "Đề xuất bán kèm thêm sản phẩm bổ trợ khi tư vấn (ví dụ mua vòng tay 108 hạt sẽ giới thiệu thêm hộp nhang trầm hoặc lư điện) để tăng giá trị đơn."],
            ["Nhóm C (Phổ thông)", "CLV < 15.000.000 VNĐ", "4", "Đặt lịch Activity nhắc gọi chăm sóc lại sau 30 đến 45 ngày kể từ lúc giao nhang hoặc nụ trầm để tăng tần suất quay lại mua hàng."],
        ],
        [3.3, 3.2, 1.5, 7.5],
    )

    # ============================================================
    # B4. Đọc báo cáo
    # ============================================================
    add_p(doc, "B4. Đọc báo cáo", style_name="Heading1")
    add_p(
        doc,
        "Trên hệ thống Odoo 18, nhóm thiết lập và lưu sẵn 6 bộ lọc báo cáo dùng chung (Shared Favorite), gồm 3 báo cáo trên CRM -> Reporting và 3 báo cáo trên Sales -> Reporting.",
    )

    reports_b4 = [
        (
            "4.1. Báo cáo 1: Pipeline CRM theo Đội Kinh Doanh",
            "b4_1_team_bar.png",
            "Pipeline CRM theo Đội Kinh Doanh",
            "Biểu đồ cột (Bar Chart) phù hợp nhất để so sánh trực tiếp tổng doanh thu kỳ vọng và quy mô cơ hội giữa hai Đội Kinh Doanh độc lập.",
            "Trên dữ liệu thực tế, Đội Kinh Doanh Sỉ & B2B nắm giữ 17 cơ hội nhưng đạt doanh thu kỳ vọng tới 181.155.000 VNĐ (trung bình hơn 10,6 triệu/cơ hội), còn Đội Tư Vấn Khách Lẻ & VIP phụ trách 27 cơ hội với 112.880.000 VNĐ. Nhóm đề xuất lọc sớm các yêu cầu sỉ dưới 5 triệu đồng để đội Sỉ tập trung trọn nguồn lực cho hợp đồng quà biếu cuối năm.",
        ),
        (
            "4.2. Báo cáo 2: Cơ hội và Doanh thu kỳ vọng theo Tháng",
            "b4_2_month_line.png",
            "Cơ hội và Doanh thu kỳ vọng theo Tháng",
            "Nhóm chọn biểu đồ đường (Line Chart) nhằm quan sát xu hướng tăng giảm của doanh thu kỳ vọng theo từng tháng dự kiến chốt đơn.",
            "Doanh thu kỳ vọng tăng mạnh vào mùa cao điểm cuối năm, đạt 74.275.000 VNĐ ở tháng 12/2026 (10 cơ hội) và đạt đỉnh 82.160.000 VNĐ vào tháng 01/2027 (13 cơ hội) trước khi giảm về 42.800.000 VNĐ ở tháng 02/2027. Cửa hàng cần chuẩn bị tồn kho sẵn cho nhóm nhang hộp và lư điện ngay từ đầu tháng 12 để kịp giao dịp Tết.",
        ),
        (
            "4.3. Báo cáo 3: Bảng chéo Pipeline theo Đội Kinh Doanh và Tháng",
            "b4_3_team_month_pivot.png",
            "Bảng chéo Pipeline theo Đội Kinh Doanh và Tháng",
            "Bảng xoay chiều (Pivot Table) cho phép đối chiếu đồng thời hai chiều dữ liệu là Sales Team theo hàng và Tháng chốt dự kiến theo cột.",
            "Đội Sỉ & B2B tập trung doanh số lớn vào tháng 01/2027 (54.850.000 VNĐ từ 5 cơ hội), trong khi Đội Khách Lẻ & VIP giữ nhịp 5 đến 8 cơ hội mỗi tháng. Do tháng 10/2026 vẫn còn 1 cơ hội sỉ chưa đóng, trưởng nhóm cần rà soát dứt điểm cơ hội này và chuyển bớt các yêu cầu lẻ ở tháng 01 sang cho Đội Lẻ.",
        ),
        (
            "4.4. Báo cáo 4: Doanh thu bán hàng theo Nhân viên tư vấn",
            "b4_4_salesperson_bar.png",
            "Doanh thu bán hàng theo Nhân viên tư vấn",
            "Biểu đồ cột (Bar Chart) giúp xếp hạng nhanh hiệu quả chốt đơn đã xác nhận của 4 nhân sự tham gia bán hàng trên hệ thống.",
            "Ngụy Trọng Phúc dẫn đầu với 7 đơn hàng đạt 54.680.000 VNĐ doanh thu trước thuế, tiếp theo là La Vi Nhân Tài (9.195.000 VNĐ, 2 đơn), Chu Huỳnh Khánh An (5.990.000 VNĐ, 3 đơn) và Nguyễn Chí Hiếu (4.100.000 VNĐ, 1 đơn). Nhóm cần tổ chức chia sẻ kinh nghiệm tư vấn bộ quà tặng giữa các thành viên để nâng giá trị trung bình của nhóm đơn lẻ.",
        ),
        (
            "4.5. Báo cáo 5: Xu hướng Doanh số theo Tháng",
            "b4_5_sales_month_line.png",
            "Xu hướng Doanh số theo Tháng",
            "Biểu đồ đường (Line Chart) cho thấy biến động doanh thu bán hàng thực tế của cửa hàng qua 4 tháng vận hành.",
            "Doanh số thuần tháng 09/2026 đạt 29.850.000 VNĐ (4 đơn), giảm xuống 5.145.000 VNĐ vào tháng 10/2026 (2 đơn) rồi tăng mạnh lên mức cao nhất 37.140.000 VNĐ trong tháng 11/2026 (6 đơn); riêng tháng 12/2026 mới có 1 đơn đầu tháng đạt 1.830.000 VNĐ. Đội kinh doanh cần ưu tiên gọi nhắc các báo giá đã gửi để duy trì đà tăng trưởng của tháng 11.",
        ),
        (
            "4.6. Báo cáo 6: Tỷ trọng Doanh số theo Nhóm sản phẩm",
            "b4_6_categ_team_pivot.png",
            "Tỷ trọng Doanh số theo Nhóm sản phẩm",
            "Bảng xoay chiều (Pivot Table) kết hợp Nhóm sản phẩm với Đội Kinh Doanh để xác định mặt hàng chủ lực của từng đội.",
            "Nhóm Nhang trầm dẫn đầu với 18.855.000 VNĐ (Đội Sỉ chiếm 15.825.000 VNĐ), kế đến là Lư xông điện (16.560.000 VNĐ) và Chuỗi gỗ sưa (11.050.000 VNĐ), trong khi Cảnh gỗ trầm và Tượng gỗ trầm bán hoàn toàn qua Đội Lẻ & VIP. Cửa hàng nên đóng gói sẵn bộ quà Nhang kèm Lư xông điện cho khách doanh nghiệp, đồng thời tăng trưng bày nhóm Cảnh gỗ và Tượng trầm tại quầy 64 Cộng Hòa.",
        ),
    ]
    for h2_title, img_fn, img_cap, p_reason, p_insight in reports_b4:
        add_p(doc, h2_title, style_name="Heading2")
        add_plain_note(doc, p_reason, space_after=3)
        add_image_with_caption(doc, img_fn, img_cap, max_h_cm=9.0)
        add_p(doc, p_insight, space_after=6)

    # ============================================================
    # B5. API và webhook
    # ============================================================
    add_p(doc, "B5. API và webhook", style_name="Heading1")

    add_p(doc, "5.1. Tìm hiểu model và field", style_name="Heading2")
    add_p(
        doc,
        "Phiên bản Odoo 18 Community không tích hợp sẵn giao diện tài liệu API tự động (/doc) như Odoo 19 hay 20 Cloud. Nhóm thực hiện tra cứu tên model và tên kỹ thuật của từng trường dữ liệu theo 3 bước sau:",
    )
    add_bullet(doc, "Bước 1 - Bật Developer Mode: ", "Vào Settings -> Developer Tools -> Activate the developer mode để xem nhanh tên model và tên trường trực tiếp khi rê chuột vào các ô nhập liệu.")
    add_bullet(doc, "Bước 2 - Tra cứu danh mục Models: ", "Truy cập Settings -> Technical -> Database Structure -> Models, mở đối tượng crm.lead để kiểm tra kiểu dữ liệu, thuộc tính bắt buộc và các phương thức liên quan.")
    add_bullet(doc, "Bước 3 - Đối chiếu tài liệu External API: ", "Tham khảo chuẩn gọi hàm execute_kw của Odoo 18 qua giao thức JSON-RPC 2.0 trên endpoint /jsonrpc.")
    add_image_with_caption(doc, "b5_1_models_fields.png", "Tra cứu danh sách trường của model crm.lead trong Settings -> Technical -> Models")

    add_p(doc, "5.2. Xác thực JSON-2", style_name="Heading2")
    add_p(
        doc,
        "Trên Odoo 18 Community, mọi yêu cầu tích hợp từ bên ngoài xác thực bằng API Key cá nhân gửi qua endpoint POST https://odoo.tramhuongthanhhang.me/jsonrpc (tương đương cơ chế API Key dùng cho /json/2/ ở Odoo 19/20). Khóa được tạo theo các bước: đăng nhập Odoo -> bấm ảnh đại diện góc phải -> My Profile -> tab Account Security -> New API Key.",
    )
    add_image_with_caption(doc, "b5_2_api_key.png", "Tạo và quản lý API Key trong mục Account Security trên Odoo 18")
    add_styled_table(
        doc,
        "Xác thực JSON-2",
        ["Nội dung", "Mô tả"],
        [
            ["Tạo API key", "Đăng nhập -> My Profile -> tab Account Security -> New API Key -> nhập mật khẩu xác nhận và đặt mô tả gợi nhớ"],
            ["Thời hạn key", "Cho phép chọn thời hạn tự động thu hồi (1 ngày, 1 tuần, 1 tháng, 1 năm) hoặc ngày hết hạn cụ thể"],
            ["Quyền của key", "Kế thừa toàn bộ Access Rights và Record Rules của tài khoản người dùng đã tạo khóa đó"],
            ["Endpoint và tham số xác thực", "POST https://odoo.tramhuongthanhhang.me/jsonrpc với JSON body gọi dịch vụ object, hàm execute_kw; truyền {{api_key}} vào tham số thứ 3 của mảng args"],
        ],
        [4.2, 11.3],
    )

    add_p(doc, "5.3. Gọi API bằng Postman", style_name="Heading2")
    add_p(
        doc,
        "Nhóm sử dụng công cụ Postman trên Windows và tạo biến môi trường secret {{api_key}} để không lưu khóa thật trực tiếp trong phần nội dung gửi đi. Dưới đây là 4 yêu cầu thử nghiệm thực tế trên cơ sở dữ liệu crm_thanhhang:",
    )
    add_styled_table(
        doc,
        "Các request gọi bằng Postman",
        ["STT", "Model / method", "Mục đích", "Body (rút gọn)", "Kết quả"],
        [
            ["1", "crm.lead / search_read", "Lấy các cơ hội Won", "domain: stage_id.is_won=True, fields: name, partner_id, expected_revenue, user_id", "HTTP 200 OK; trả về danh sách các cơ hội đã chốt đơn"],
            ["2", "crm.lead / create", "Tạo lead \"Lead tạo từ Postman\"", "vals: name='Lead tạo từ Postman', type='lead', expected_revenue=2500000", "HTTP 200 OK; trả về mã ID bản ghi vừa tạo trên database"],
            ["3", "crm.lead / write", "Cập nhật Expected Revenue", "args: [[<id_vua_tao>], {'expected_revenue': 4500000.0}]", "HTTP 200 OK; kết quả trả về true"],
            ["4", "crm.lead / search_read", "Cố ý gửi sai tên trường", "fields: ['non_existent_field_xyz']", "Odoo Server Error (ValueError): Invalid field 'non_existent_field_xyz'"],
        ],
        [1.25, 3.15, 3.1, 4.2, 3.8],
    )
    b5_shots = [
        (
            "Yêu cầu 1 gọi phương thức search_read với điều kiện stage_id.is_won = True để đọc 5 cơ hội đã chốt đơn cùng 4 trường theo yêu cầu.",
            "b5_3_req1_search_read.png",
            "Postman gọi crm.lead / search_read lấy danh sách cơ hội Won",
        ),
        (
            "Yêu cầu 2 gọi phương thức create trên model crm.lead để tạo một khách hàng tiềm năng mới mang tên Lead tạo từ Postman với doanh thu kỳ vọng 2.500.000 VNĐ.",
            "b5_3_req2_create.png",
            "Postman gọi crm.lead / create tạo bản ghi Lead tạo từ Postman",
        ),
        (
            "Yêu cầu 3 gọi phương thức write theo đúng ID vừa nhận ở bước trên để cập nhật Expected Revenue lên 4.500.000 VNĐ.",
            "b5_3_req3_write.png",
            "Postman gọi crm.lead / write cập nhật doanh thu kỳ vọng lên 4.500.000",
        ),
        (
            "Yêu cầu 4 cố ý truyền một tên trường không tồn tại trong model crm.lead nhằm kiểm tra phản hồi báo lỗi của máy chủ Odoo.",
            "b5_3_req4_error.png",
            "Postman cố ý gửi sai tên trường để kiểm tra thông báo lỗi từ Odoo",
        ),
    ]
    for desc, fn, cap in b5_shots:
        add_plain_note(doc, desc, space_after=3)
        add_image_with_caption(doc, fn, cap, max_h_cm=8.5)

    add_p(doc, "Lỗi và giải thích", style_name="Heading3")
    add_p(
        doc,
        "Khi cố ý truyền trường non_existent_field_xyz vào hàm search_read, Odoo trả về lỗi ValueError với thông báo: Invalid field 'non_existent_field_xyz' on model 'crm.lead'. Nguyên nhân là ORM của Odoo kiểm tra tính hợp lệ của toàn bộ tên cột trên model trước khi thực thi truy vấn. Cách sửa là mở Settings -> Technical -> Database Structure -> Models để đối chiếu đúng tên trường thực tế rồi mới gửi lại yêu cầu.",
    )

    add_p(doc, "5.4. Webhook chúc mừng chốt đơn (n8n, Telegram)", style_name="Heading2")
    add_p(
        doc,
        "Sau khi chốt đơn, việc báo kết quả lên nhóm chat theo cách thủ công dễ bị chậm hoặc thiếu thông tin. Nhóm cấu hình luồng tự động hóa kết nối Odoo 18 với n8n và Telegram gồm 4 bước:",
    )
    add_bullet(doc, "1. Kích hoạt từ Odoo: ", "Khi cơ hội chuyển sang giai đoạn Chốt đơn, Automation Rule chạy hành động Send Webhook Notification gửi tên cơ hội, khách hàng, doanh thu và người tạo sang n8n.")
    add_bullet(doc, "2. Đọc thông tin người tạo: ", "n8n gọi JSON-RPC về Odoo để lấy đầy đủ họ tên nhân viên đã tạo cơ hội.")
    add_bullet(doc, "3. Nhắn tin lên Telegram: ", "n8n gọi Telegram Bot API để gửi thông báo chúc mừng vào nhóm chat chung (Token và Chat ID nạp qua biến môi trường).")
    add_bullet(doc, "4. Ghi nhận log note trên Odoo: ", "n8n gọi hàm message_post đính kèm dòng xác nhận 'Đã gửi chúc mừng Telegram: ...' ngược lại vào khung Chatter của cơ hội vừa chốt.")

    add_plain_note(doc, "Bước đầu tiên trên Odoo 18, nhóm thiết lập Automation Rule lắng nghe sự kiện chuyển giai đoạn Chốt đơn và cấu hình hành động Send Webhook Notification (URL đích đã được che để bảo mật).", space_after=3)
    add_image_with_caption(doc, "b5_4_odoo_rule_a7f.png", "Rule gửi webhook khi cơ hội Won trên Odoo 18 (đã che URL webhook)", max_h_cm=7.8)

    add_plain_note(doc, "Phía máy chủ tự động hóa n8n trên Windows, workflow được kích hoạt trạng thái Published gồm 4 node nối tiếp nhau từ nhận Webhook, đọc dữ liệu Odoo, gửi Telegram và ghi log note.", space_after=3)
    add_image_with_caption(doc, "b5_4_n8n_workflow_exec.png", "Giao diện workflow n8n đang hoạt động trên http://localhost:5678", max_h_cm=7.8)

    add_plain_note(doc, "Khi chuyển cơ hội #36 sang trạng thái Chốt đơn, mục Executions của n8n ghi nhận luồng chạy thành công và node Telegram SendMessage trả về kết quả đã gửi tin nhắn vào nhóm.", space_after=3)
    add_image_with_caption(doc, "b5_4_n8n_execution_ok.png", "Kết quả chạy thực tế trên mục Executions của n8n và phản hồi gửi Telegram thành công", max_h_cm=8.2)

    add_plain_note(doc, "Trên nhóm Telegram, bot tự động gửi tin nhắn chúc mừng kèm tên người tạo cơ hội, tên khách hàng và doanh thu lấy trực tiếp từ Odoo.", space_after=3)
    add_image_with_caption(doc, "b5_4_telegram_won.png", "Tin nhắn chúc mừng chốt đơn do n8n gửi tự động lên nhóm Telegram", max_h_cm=8.0)

    add_plain_note(doc, "Ngay sau đó, khung Chatter trên cơ hội #36 ở Odoo tự động xuất hiện dòng ghi chú nội bộ bắt đầu bằng 'Đã gửi chúc mừng Telegram' để kiểm chứng luồng khép kín.", space_after=3)
    add_image_with_caption(doc, "b5_4_odoo_lognote.png", "Log note do n8n tự động ghi ngược lên Chatter cơ hội #36 trên Odoo", max_h_cm=8.5)

    # ============================================================
    # B6. Kết nối WordPress và WooCommerce
    # ============================================================
    add_p(doc, "B6. Kết nối WordPress và WooCommerce", style_name="Heading1")

    add_p(doc, "6.1. Cách kết nối", style_name="Heading2")
    add_p(
        doc,
        "Nhóm dựng trang bán hàng WordPress kết hợp plugin WooCommerce chạy độc lập trên Docker (cổng 8080, dùng phương thức thanh toán COD và chuyển khoản VietQR) và kết nối với Odoo qua hai luồng Webhook:",
    )
    add_bullet(doc, "Luồng Form liên hệ WordPress: ", "Khi khách gửi biểu mẫu tại trang /lien-he/, plugin gửi dữ liệu về Automation Rule (trigger On webhook) trên model crm.lead để tạo Lead mới gắn Source = Website WordPress và tự phân Sales Team.")
    add_bullet(doc, "Luồng đơn hàng WooCommerce: ", "Khi phát sinh đơn hàng mới, WooCommerce bắn Webhook Order created sang Automation Rule thứ hai trên model sale.order để tạo đơn bán mang mã tham chiếu WC-<số đơn>, khớp khách hàng theo email và khớp sản phẩm theo mã SKU nội bộ để tránh tạo trùng khách hàng.")

    add_p(doc, "6.2. Bảng map trường", style_name="Heading2")
    add_styled_table(
        doc,
        "Map trường WordPress/WooCommerce sang Odoo",
        ["Nguồn", "Trường trên form/đơn hàng", "Field Odoo (model.field)", "Ghi chú"],
        [
            ["Form liên hệ", "name / contact_name", "crm.lead.contact_name", "Tìm khách hàng cũ theo email trước khi tạo liên hệ mới"],
            ["Form liên hệ", "email", "crm.lead.email_from", "Dùng làm khóa đối chiếu chống trùng email trên bảng res.partner"],
            ["Form liên hệ", "phone", "crm.lead.phone", "Lưu số điện thoại hỗ trợ gọi tư vấn"],
            ["Form liên hệ", "product_group + message", "crm.lead.description & team_id", "Gắn Source = Website WordPress và chia đội kinh doanh"],
            ["Đơn WooCommerce", "number (mã đơn Woo)", "sale.order.client_order_ref", "Lưu dạng WC-<số đơn>, ví dụ WC-9001"],
            ["Đơn WooCommerce", "billing.email / first_name / last_name", "sale.order.partner_id", "Tìm đúng đối tác theo email, chỉ tạo mới nếu chưa tồn tại"],
            ["Đơn WooCommerce", "line_items[].sku & quantity", "sale.order.order_line (product_id)", "Khớp sản phẩm trên Odoo qua trường default_code (Internal Reference)"],
        ],
        [3.1, 3.6, 4.3, 4.5],
    )

    add_p(doc, "6.3. Minh chứng", style_name="Heading2")
    add_plain_note(doc, "Khách hàng nhập họ tên, email, số điện thoại và nhóm sản phẩm quan tâm trên trang Liên hệ của website WordPress.", space_after=3)
    add_image_with_caption(doc, "b6_1_wp_form_live.png", "Biểu mẫu tư vấn trực tuyến trên website WordPress", max_h_cm=8.5)

    add_plain_note(doc, "Odoo nhận dữ liệu từ trang WordPress thông qua Automation Rule cấu hình trigger On webhook (đã che địa chỉ webhook bảo mật).", space_after=3)
    add_image_with_caption(doc, "b6_1_wp_webhook_rule.png", "Cấu hình Automation Rule nhận biểu mẫu liên hệ từ WordPress", max_h_cm=8.0)

    add_plain_note(doc, "Sau khi khách bấm gửi biểu mẫu, hệ thống tự động tạo bản ghi Lead trên Odoo kèm đúng nguồn Website WordPress và Đội Kinh Doanh phụ trách.", space_after=3)
    add_image_with_caption(doc, "b6_1_wp_lead_odoo.png", "Form WordPress tạo lead mới trên Odoo 18 CRM", max_h_cm=8.2)

    add_plain_note(doc, "Tại trang cửa hàng trực tuyến WooCommerce, 36 mã sản phẩm trầm hương được đồng bộ kèm giá bán giả định mô phỏng và nút đặt mua.", space_after=3)
    add_image_with_caption(doc, "b6_2_woo_shop_live.png", "Trang sản phẩm cửa hàng WooCommerce của Trầm Hương Thanh Hằng", max_h_cm=8.5)

    add_plain_note(doc, "Khi khách hoàn tất đặt một đơn hàng có 2 dòng sản phẩm trên WooCommerce, Odoo tự động sinh đơn bán S00024 với Customer Reference là WC-9001 và không tạo trùng thông tin khách hàng.", space_after=3)
    add_image_with_caption(doc, "b6_2_woo_order_odoo.png", "Đơn WooCommerce tạo đơn bán S00024 (WC-9001) trên Odoo", max_h_cm=8.5)

    # ============================================================
    # B7. Tùy biến: chức năng hữu ích
    # ============================================================
    add_p(doc, "B7. Tùy biến: chức năng hữu ích", style_name="Heading1")

    add_p(doc, "7.1. Bài toán", style_name="Heading2")
    add_p(
        doc,
        "Odoo chuẩn lưu tin nhắn email trong khung Chatter nhưng chưa có bảng theo dõi riêng từng lượt trao đổi rời rạc của khách hàng qua nhiều kênh như Form Website, đơn hàng WooCommerce, Fanpage Facebook và Hotline tại quầy (liên quan pain point P1 và P2 ở B1). Nhóm xây dựng chức năng lưu vết tương tác đa kênh để nhân viên tư vấn tra cứu nhanh toàn bộ lịch sử tiếp cận ngay trên mỗi cơ hội.",
    )

    add_p(doc, "7.2. Model tạo bằng Studio", style_name="Heading2")
    add_p(
        doc,
        "Do Odoo 18 Community không có ứng dụng Studio kéo thả của bản Enterprise, nhóm triển khai phương án tương đương bằng module Python th_crm_social_webhook để tạo model mới th.crm.interaction kèm giao diện danh sách, biểu mẫu nhập liệu và Smart Button gắn trực tiếp lên form crm.lead.",
    )
    add_styled_table(
        doc,
        "Các field của model th.crm.interaction",
        ["Tên field", "Loại", "Ý nghĩa"],
        [
            ["lead_id", "Many2one (crm.lead)", "Liên kết bắt buộc tới hồ sơ Lead hoặc cơ hội tương ứng"],
            ["channel", "Selection", "Kênh tương tác gồm: Form Website, Đơn hàng WooCommerce COD, Fanpage Facebook, Cửa hàng / Hotline"],
            ["interaction_date", "Datetime", "Thời điểm phát sinh tương tác, mặc định lấy giờ hệ thống hiện tại"],
            ["user_id", "Many2one (res.users)", "Nhân viên tiếp nhận hoặc thực hiện cuộc gọi chăm sóc"],
            ["summary", "Text", "Tóm tắt nội dung câu hỏi của khách hàng hoặc kết quả tư vấn"],
            ["outcome", "Selection", "Trạng thái phân loại: Quan tâm, Cần chăm sóc thêm, Đã gửi báo giá hoặc Chưa phản hồi"],
        ],
        [3.3, 3.7, 8.5],
    )

    add_p(doc, "7.3. Tự động hóa", style_name="Heading2")
    add_styled_table(
        doc,
        "Mô tả phần tự động hóa",
        ["Thành phần", "Mô tả"],
        [
            ["Script JSON-2 / rule Execute Code", "Hàm Python trong module th_crm_social_webhook/models/crm_lead_integration.py (mã nguồn tại Phụ lục A)"],
            ["Trigger", "Phát sinh khi khách hàng gửi biểu mẫu WordPress hoặc đặt đơn hàng WooCommerce gửi qua webhook"],
            ["Điều kiện", "Kiểm tra token xác thực hợp lệ, đối chiếu khách hàng theo email hoặc 9 số cuối điện thoại để tránh trùng lặp"],
            ["Hành động", "Tạo hoặc liên kết đối tác, tạo cơ hội/đơn hàng và ghi thêm 1 dòng tương tác mới vào model th.crm.interaction"],
        ],
        [4.2, 11.3],
    )

    add_p(doc, "7.4. Minh chứng", style_name="Heading2")
    add_plain_note(doc, "Toàn bộ các lượt tương tác từ website, đơn hàng online, Facebook và cửa hàng được tập hợp tại danh sách quản lý của model th.crm.interaction.", space_after=3)
    add_image_with_caption(doc, "b7_1_interaction_list.png", "Chức năng theo dõi lịch sử tương tác đa kênh trên Odoo 18", max_h_cm=8.5)

    add_plain_note(doc, "Ngay trên giao diện chi tiết của mỗi cơ hội crm.lead, nhân viên kinh doanh có thể bấm vào tab Lịch sử tương tác hoặc Smart Button ở góc trên để xem ngay các lần khách đã liên hệ.", space_after=3)
    add_image_with_caption(doc, "b7_2_lead_tab_interactions.png", "Tab Lịch sử tương tác hiển thị trực tiếp trên hồ sơ cơ hội", max_h_cm=8.5)

    # ============================================================
    # B8. Tùy biến: báo cáo
    # ============================================================
    add_p(doc, "B8. Tùy biến: báo cáo", style_name="Heading1")

    add_p(doc, "8.1. Mẫu in", style_name="Heading2")
    add_p(
        doc,
        "Nhóm thiết kế riêng mẫu in PDF mới trong module th_crm_social_report với tên 'In Báo cáo Tổng hợp Kênh & Chuyển đổi (PDF)' mà không chỉnh sửa các mẫu in hóa đơn hay báo giá mặc định của Odoo. Mẫu in thể hiện rõ logo Trầm Hương Thanh Hằng, địa chỉ cửa hàng, bảng thống kê lượt tương tác, số cơ hội, số đơn chốt và dòng tổng hợp cuối bảng.",
    )
    add_image_with_caption(doc, "b8_1_pdf_preview.png", "Mẫu in Báo cáo Tổng hợp Kênh & Chuyển đổi kết xuất ra PDF", max_h_cm=10.5)

    add_p(doc, "8.2. Dashboard", style_name="Heading2")
    add_p(
        doc,
        "Trên giao diện OWL Dashboard trong menu CRM -> Reporting, người quản lý xem được tức thì 4 chỉ số KPI tổng quan cùng 2 khối phân tích doanh số và tỷ lệ chuyển đổi theo thời gian thực, hỗ trợ lọc nhanh theo Thời gian và Đội Kinh Doanh.",
    )
    add_image_with_caption(doc, "b8_2_owl_dashboard.png", "Dashboard Tổng Hợp CRM & Sales kèm bộ lọc Thời gian và Đội Kinh Doanh", max_h_cm=8.5)
    add_styled_table(
        doc,
        "Các KPI trên dashboard",
        ["KPI/biểu đồ", "Công thức", "Đo mục tiêu nào ở B1"],
        [
            ["Tổng Cơ Hội và Đã chốt Won", "Đếm số bản ghi crm.lead trong kỳ lọc và số cơ hội có stage_id.is_won = True", "Theo dõi lượng đầu mối thu thập qua các kênh (P1)"],
            ["Tỷ Lệ Chốt Đơn (Win Rate %)", "(Số cơ hội Won / Tổng số cơ hội) x 100%", "Kiểm tra mục tiêu P2: nâng tỷ lệ chốt từ 15% lên >= 25%"],
            ["Doanh Thu Đơn Đã Xác Nhận (VNĐ)", "Tổng amount_total của sale.order có trạng thái sale hoặc done", "Theo dõi doanh thu thực thu từ hệ thống CRM (P2)"],
            ["Tổng Lượt Tương Tác Đa Kênh", "Đếm số lượt ghi nhận trong th.crm.interaction theo 4 kênh bán hàng", "Đo lường độ phủ chăm sóc đa kênh (P1, P3)"],
        ],
        [4.2, 6.3, 5.0],
    )

    add_p(doc, "8.3. Hướng dẫn sử dụng dashboard", style_name="Heading2")
    add_p(
        doc,
        "Hướng dẫn thao tác nhanh dành cho quản lý cửa hàng và trưởng nhóm kinh doanh khi theo dõi báo cáo hằng tuần:",
    )
    add_bullet(doc, "Bước 1 - Mở Dashboard: ", "Đăng nhập Odoo, vào menu CRM -> Reporting -> Báo cáo Tương tác & Chuyển đổi -> Dashboard Tổng hợp KPI.")
    add_bullet(doc, "Bước 2 - Lọc theo thời gian và đội bán hàng: ", "Chọn mốc thời gian ở góc trên bên phải (Tất cả, 30 ngày gần đây, 90 ngày gần đây hoặc Trong năm nay) và chọn Đội Kinh Doanh muốn xem; các thẻ số liệu sẽ tự cập nhật ngay lập tức.")
    add_bullet(doc, "Bước 3 - Đối chiếu hiệu quả từng kênh: ", "Quan sát bảng doanh thu hai đội bên trái và tỷ lệ chốt theo từng kênh bên phải để phân bổ lại nhân sự tư vấn hoặc chi phí quảng cáo.")
    add_bullet(doc, "Bước 4 - In báo cáo PDF họp tuần: ", "Mở mục Hiệu quả theo Kênh tiếp cận trong menu báo cáo, chọn các dòng dữ liệu rồi bấm Print -> In Báo cáo Tổng hợp Kênh & Chuyển đổi (PDF).")

    # ============================================================
    # B9. Automation Rules: thiết kế và kiểm thử
    # ============================================================
    add_p(doc, "B9. Automation Rules: thiết kế và kiểm thử", style_name="Heading1")

    add_p(doc, "9.1. Danh sách rule", style_name="Heading2")
    add_p(
        doc,
        "Nhóm thiết kế 5 Automation Rule nghiệp vụ trên model Lead/Opportunity sử dụng 100% hành động chuẩn có sẵn của Odoo (không dùng Execute Code), phủ 4 loại trigger khác nhau và 4 loại hành động khác nhau để xử lý trực tiếp các pain point từ P1 đến P3.",
    )
    add_image_with_caption(doc, "b9_1_rules_list.png", "Danh sách các Automation Rule đang bật trên hệ thống Odoo 18")
    add_styled_table(
        doc,
        "Các automation rule",
        ["Tên rule", "Trigger", "Điều kiện (domain)", "Hành động", "Pain point"],
        [
            ["Lead mới có nguồn - Giao việc gọi 24h và ưu tiên 1 sao", "On create", "[('type', '=', 'lead'), ('source_id', '!=', False)]", "Create Activity (hẹn gọi sau 1 ngày) + Update Record (Priority 1 sao)", "P1"],
            ["Chuyển sang Đã gửi báo giá - Nhắc theo dõi sau 3 ngày", "Stage is set to", "[('type', '=', 'opportunity'), ('stage_id', '=', 3)]", "Create Activity (gọi nhắc khách phản hồi sau 3 ngày)", "P2"],
            ["Cơ hội từ 10 triệu - Ưu tiên 3 sao và thêm Nhóm trưởng", "On create and edit", "[('type', '=', 'opportunity'), ('expected_revenue', '>=', 10000000), ('priority', '!=', '3')]", "Add Followers (thêm Nhóm trưởng) + Update Record (Priority 3 sao)", "P2"],
            ["Cơ hội Chốt đơn - Gửi lời cảm ơn trên Chatter", "Stage is set to", "[('type', '=', 'opportunity'), ('stage_id', '=', 4)]", "Send Message gửi tin nhắn cảm ơn trên Chatter cơ hội", "P3"],
            ["Cơ hội quá hạn dự kiến chốt 1 ngày - Gắn tag Nguội và nhắc xử lý", "Based on date field (date_deadline +1 day)", "[('type', '=', 'opportunity'), ('probability', '<', 100), ('active', '=', True)]", "Update Record (gắn tag Cơ hội nguội) + Create Activity nhắc xử lý", "P3"],
        ],
        [3.5, 2.3, 3.6, 4.7, 1.4],
    )

    add_p(doc, "9.2. Kiểm thử", style_name="Heading2")
    add_p(
        doc,
        "Nhóm kiểm tra đầy đủ cả hai kịch bản thỏa điều kiện và không thỏa điều kiện cho từng rule. Riêng rule theo ngày dự kiến chốt, nhóm thử nghiệm đặt hạn chốt về trước 1 ngày để xác nhận tác vụ định kỳ của hệ thống kích hoạt đúng.",
    )
    add_styled_table(
        doc,
        "Kết quả kiểm thử automation rule",
        ["Rule", "Trường hợp", "Bản ghi kiểm thử", "Kết quả mong đợi", "Kết quả thực tế"],
        [
            ["Rule giao việc Lead mới", "Thỏa điều kiện", "Lead hỏi vòng trầm có chọn Source Website WordPress", "Tự gán Priority 1 sao và tạo lịch gọi trong 24h", "Đạt: priority = 1 sao, tạo 1 Activity Call hạn +1 ngày"],
            ["Rule giao việc Lead mới", "Không thỏa ĐK", "Lead nhập tay không chọn nguồn (Source trống)", "Rule không chạy", "Đạt: priority giữ 0 sao, không tạo thêm Activity"],
            ["Rule nhắc báo giá", "Thỏa điều kiện", "Cơ hội kéo sang cột Đã gửi báo giá", "Tạo Activity nhắc gọi lại sau 3 ngày", "Đạt: sinh 1 Activity Call hạn +3 ngày trên cơ hội"],
            ["Rule nhắc báo giá", "Không thỏa ĐK", "Cơ hội giữ nguyên ở cột Đang tư vấn", "Rule không chạy", "Đạt: không phát sinh Activity nhắc báo giá"],
            ["Rule cơ hội >= 10 triệu", "Thỏa điều kiện", "Cơ hội [CH-010] có doanh thu 17.850.000 VNĐ", "Tăng Priority 3 sao và thêm La Vi Nhân Tài làm Follower", "Đạt: hiển thị 3 sao và đủ Follower trên Chatter"],
            ["Rule cơ hội >= 10 triệu", "Không thỏa ĐK", "Cơ hội mua lẻ giá trị 2.500.000 VNĐ (< 10 triệu)", "Rule không chạy", "Đạt: giữ nguyên 0 sao, không thêm Follower"],
            ["Rule cảm ơn Won", "Thỏa điều kiện", "Cơ hội [CH-029] chuyển sang cột Chốt đơn (Won)", "Đăng tin nhắn cảm ơn trên Chatter cơ hội", "Đạt: Chatter hiển thị tin nhắn cảm ơn gửi khách"],
            ["Rule cảm ơn Won", "Không thỏa ĐK", "Cơ hội chuyển sang cột Thương lượng", "Rule không chạy", "Đạt: Chatter không phát sinh tin nhắn cảm ơn"],
            ["Rule cơ hội quá hạn chốt", "Thỏa điều kiện", "Cơ hội mở đặt Expected Closing quá hạn 1 ngày", "Tự gắn tag 'Cơ hội nguội' và tạo Activity To-Do", "Đạt: tự động gắn đúng tag và tạo Activity xử lý"],
            ["Rule cơ hội quá hạn chốt", "Không thỏa ĐK", "Cơ hội [CH-046] có Expected Closing ngày 05/03/2027", "Rule không chạy", "Đạt: giữ nguyên trạng thái bình thường, không gắn tag nguội"],
        ],
        [2.7, 2.0, 3.6, 3.5, 3.7],
    )
    add_plain_note(doc, "Hình minh họa dưới đây ghi lại kết quả thực tế trên cơ hội [CH-010] sau khi rule tự động gắn mức ưu tiên 3 sao, thêm trưởng nhóm vào danh sách theo dõi và gửi thông báo trên Chatter.", space_after=3)
    add_image_with_caption(doc, "b9_2_rule_match_r3_r4.png", "Kiểm thử rule trên cơ hội [CH-010] đạt mức doanh thu cao và chốt đơn", max_h_cm=8.5)

    # ============================================================
    # B10. Đề xuất khác biệt, có giá trị cho khách hàng
    # ============================================================
    add_p(doc, "B10. Đề xuất khác biệt, có giá trị cho khách hàng", style_name="Heading1")

    add_p(doc, "10.1. Đề xuất", style_name="Heading2")
    add_p(
        doc,
        "Mặc dù phần B7 (lưu tương tác), B8 (báo cáo Dashboard) và B9 (Automation Rules theo điều kiện cố định) đã giải quyết được các vấn đề P1, P2 và P3, cửa hàng vẫn gặp vướng mắc ở pain point P4: nhân viên mới mất nhiều thời gian tra cứu 36 mã trầm theo mệnh phong thủy của khách, trong khi trưởng nhóm phải kiểm tra thủ công từng cơ hội để phát hiện thiếu sót lịch hẹn.",
    )
    add_p(
        doc,
        "Nhóm đề xuất xây dựng hai nhân viên ảo AI Agent kết nối trực tiếp với Odoo 18 qua External API và Telegram Bot API. Nhân viên ảo thứ nhất đọc yêu cầu tiếng Việt của khách, trích xuất mệnh Ngũ Hành cùng ngân sách để gợi ý 3 mẫu trầm phù hợp nhất từ kho 36 sản phẩm và tự tạo Lead trên CRM. Nhân viên ảo thứ hai quét định kỳ toàn bộ Pipeline, chấm điểm chất lượng từ 0 đến 100 và gửi báo cáo nhắc việc lên nhóm Telegram.",
    )

    add_p(doc, "10.2. Hiện thực trên Odoo", style_name="Heading2")
    add_p(
        doc,
        "Giải pháp được viết bằng Python tại thư mục ai_agent/, gồm lớp công cụ odoo_tools.py (gọi JSON-RPC/XML-RPC đọc 36 sản phẩm, tạo Lead, quét dữ liệu Pipeline và gửi Telegram), lớp xử lý agents.py (hỗ trợ Gemini 2.5 Flash hoặc suy luận luật kết hợp) và giao diện web demo chạy tại http://127.0.0.1:8095/.",
    )
    add_plain_note(doc, "Khi khách hàng mô tả nhu cầu mua quà theo mệnh Mộc và mức ngân sách khoảng 3 triệu đồng, nhân viên ảo 1 tự động lọc ra 3 sản phẩm trầm phù hợp từ Odoo và tạo thẳng Lead mới vào CRM.", space_after=3)
    add_image_with_caption(doc, "b10_1_tuvan_agent.png", "Đề xuất nhân viên ảo tư vấn quà trầm theo Ngũ Hành và tạo Lead vào Odoo", max_h_cm=8.5)

    add_plain_note(doc, "Ở tab thứ hai, nhân viên ảo 2 đọc trực tiếp trạng thái cơ hội mở, lịch hẹn và danh bạ khách hàng để chấm điểm sức khỏe Pipeline (đạt 100/100) và bắn tóm tắt sang nhóm Telegram.", space_after=3)
    add_image_with_caption(doc, "b10_2_auditor_agent.png", "Đề xuất nhân viên ảo kiểm tra chất lượng Pipeline và gửi báo cáo Telegram", max_h_cm=8.5)

    add_plain_note(doc, "Thông báo tổng hợp sức khỏe Pipeline từ nhân viên ảo 2 hiển thị trực tiếp trong nhóm Telegram kèm 3 cơ hội mở giá trị cao cần ưu tiên trong ngày.", space_after=3)
    add_image_with_caption(doc, "b10_3_telegram_audit.png", "Kết quả báo cáo sức khỏe Pipeline gửi từ AI Auditor sang nhóm Telegram", max_h_cm=8.5)

    add_p(doc, "10.3. Giá trị mang lại", style_name="Heading2")
    add_styled_table(
        doc,
        "KPI trước và sau đề xuất",
        ["KPI", "Trước", "Sau", "Giả định"],
        [
            ["Thời gian chọn gợi ý quà trầm và tạo Lead mới", "15 đến 20 phút / khách", "< 15 giây / khách", "So sánh nhân viên mới dò bảng giá 36 sản phẩm bằng tay với thời gian AI Agent truy xuất API và trả lời tự động"],
            ["Thời gian trưởng nhóm rà soát Pipeline hàng tuần", "30 phút / tuần", "< 5 giây / lần chạy", "So sánh thao tác mở lọc nhiều màn hình với một lần chạy quét dữ liệu qua External API"],
            ["Tỷ lệ cơ hội mở bị quên đặt lịch hẹn tiếp theo", "Khoảng 25%", "0% (100% có lịch hẹn)", "Giả định nhóm trưởng kiểm tra điểm sức khỏe định kỳ mỗi ngày và bổ sung ngay các cơ hội còn thiếu"],
            ["Phản hồi gợi ý mẫu ban đầu ngoài giờ (18h đến 22h)", "0% (chờ sáng hôm sau)", "100% nhận 3 gợi ý + tạo Lead", "Giả định khách hàng nhập nhu cầu trên cổng tư vấn để nhận gợi ý trước khi nhân viên gọi xác nhận"],
        ],
        [4.2, 2.7, 2.8, 5.8],
    )

    # ============================================================
    # PHỤ LỤC
    # ============================================================
    add_p(doc, "PHỤ LỤC", style_name="Heading1", page_break_before=True)

    add_p(doc, "Phụ lục A. Mã nguồn", style_name="Heading2")
    add_p(
        doc,
        "Dưới đây là mã nguồn định nghĩa model tùy biến th.crm.interaction và hàm xử lý đồng bộ webhook trong module th_crm_social_webhook ở mục B7. Các khóa xác thực đều nạp từ cấu hình hệ thống, không ghi trực tiếp trong mã.",
    )
    interaction_src = (BASE_DIR / "addons" / "th_crm_social_webhook" / "models" / "th_crm_interaction.py").read_text(encoding="utf-8")
    interaction_src = (
        interaction_src.replace("—", "-")
        .replace("–", "-")
        .replace(" (không dùng Zalo OA)", "")
    )
    add_code_block(doc, "A.1. addons/th_crm_social_webhook/models/th_crm_interaction.py", interaction_src)

    integ_lines = (BASE_DIR / "addons" / "th_crm_social_webhook" / "models" / "crm_lead_integration.py").read_text(encoding="utf-8").splitlines()
    snippet_wp = "\n".join(integ_lines[424:479]).replace("—", "-").replace("–", "-").replace("[WP-Form] ", "")
    add_code_block(doc, "A.2. Hàm nhận Webhook Form WordPress (_th_handle_wp_form_webhook)", snippet_wp)

    add_p(doc, "Phụ lục B. Bảng dữ liệu", style_name="Heading2")
    add_p(
        doc,
        "Bảng dưới đây liệt kê 13 đơn bán đã xác nhận xuất từ menu Sales -> Orders làm dữ liệu tính toán CLV ở mục B3.",
    )
    import csv
    csv_path = BASE_DIR / "output_baocao" / "B3_Sales_Orders_Export.csv"
    with open(csv_path, encoding="utf-8-sig") as f:
        r = list(csv.reader(f))
    hdr_csv = ["Mã đơn", "Ngày đơn", "Khách hàng", "Nhân viên", "Đội KD", "Tổng (VNĐ)"]
    rows_csv = []
    for row in r[1:]:
        total_int = int(float(row[8]))
        total_fmt = f"{total_int:,}".replace(",", ".")
        rows_csv.append([row[0], row[1][:10], row[2], row[4], row[5], total_fmt])
    add_styled_table(
        doc,
        "Danh sách 13 đơn bán đã xác nhận xuất từ Odoo",
        hdr_csv,
        rows_csv,
        [1.7, 2.35, 3.5, 2.55, 2.95, 2.45],
    )


def main():
    OUT_NOP.parent.mkdir(parents=True, exist_ok=True)
    OUT_BC.parent.mkdir(parents=True, exist_ok=True)
    doc = docx.Document(str(TEMPLATE_DOCX))
    fill_cover_page(doc)
    strip_template_body_from_quyuoc(doc)
    build_b1_to_b10(doc)
    doc.save(str(OUT_NOP))
    shutil.copy2(OUT_NOP, OUT_BC)
    print(f"[PASS] Built DOCX from official template -> {OUT_NOP} ({OUT_NOP.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
