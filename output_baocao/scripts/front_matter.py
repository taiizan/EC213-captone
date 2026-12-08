# -*- coding: utf-8 -*-
"""
Phần đầu sách (Section 1 - Không đánh số trang) cho Báo cáo Đồ án CRM Nhóm 06:
1. Trang bìa chuẩn UIT (bố cục giống trang 1 Report-THAM KHẢO.pdf)
2. Lời mở đầu
3. Nhận xét của giảng viên
4. Mục lục (Word TOC Field)
5. Danh mục hình ảnh (Word Table of Figures Field)
"""

import io

from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

from report_core import (
    CONTENT_WIDTH_DXA,
    RGB_BLACK,
    add_body,
    add_front_title,
    add_toc_field,
    format_run,
)


def _cover_center(doc, text, size_pt=14, bold=True, before=0, after=3, line=1.2):
    p = doc.add_paragraph()
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = line
    # Bù lệch lề trái 3.0cm vs phải 2.0cm (-0.5cm) để cân tâm quang học trong khung viền trang bìa
    p.paragraph_format.left_indent = Cm(-0.5)
    format_run(p.add_run(text), size_pt=size_pt, bold=bold, color=RGB_BLACK)
    return p


def _build_cover_page(doc, uit_logo_bytes):
    _cover_center(doc, "ĐẠI HỌC QUỐC GIA TP. HỒ CHÍ MINH", size_pt=13.5, bold=True, before=4, after=2)
    _cover_center(doc, "TRƯỜNG ĐẠI HỌC CÔNG NGHỆ THÔNG TIN", size_pt=14, bold=True, after=2)
    _cover_center(doc, "KHOA HỆ THỐNG THÔNG TIN", size_pt=13.5, bold=True, after=18)

    p_logo = doc.add_paragraph()
    p_logo.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_logo.paragraph_format.left_indent = Cm(-0.5)
    p_logo.paragraph_format.space_before = Pt(4)
    p_logo.paragraph_format.space_after = Pt(24)
    p_logo.add_run().add_picture(io.BytesIO(uit_logo_bytes), width=Cm(3.8))

    _cover_center(doc, "BÁO CÁO ĐỒ ÁN", size_pt=16, bold=True, after=6)
    _cover_center(doc, "TRIỂN KHAI HỆ THỐNG CRM CHO", size_pt=16, bold=True, after=4)
    _cover_center(doc, "CƠ SỞ KINH DOANH TRẦM HƯƠNG THANH HẰNG", size_pt=16, bold=True, after=28)

    # Khối thông tin GVHD, Nhóm, Lớp (căn giữa đồng bộ trang 1 mẫu)
    p_gvhd = doc.add_paragraph()
    p_gvhd.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_gvhd.paragraph_format.left_indent = Cm(-0.5)
    p_gvhd.paragraph_format.space_before = Pt(0)
    p_gvhd.paragraph_format.space_after = Pt(6)
    format_run(p_gvhd.add_run("GIẢNG VIÊN HƯỚNG DẪN: "), size_pt=13, bold=True)
    format_run(p_gvhd.add_run("ThS. Văn Đức Sơn Hà"), size_pt=13, bold=False)

    p_nhom = doc.add_paragraph()
    p_nhom.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_nhom.paragraph_format.left_indent = Cm(-0.5)
    p_nhom.paragraph_format.space_before = Pt(0)
    p_nhom.paragraph_format.space_after = Pt(6)
    format_run(p_nhom.add_run("NHÓM: "), size_pt=13, bold=True)
    format_run(p_nhom.add_run("06"), size_pt=13, bold=False)

    p_lop = doc.add_paragraph()
    p_lop.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_lop.paragraph_format.left_indent = Cm(-0.5)
    p_lop.paragraph_format.space_before = Pt(0)
    p_lop.paragraph_format.space_after = Pt(8)
    format_run(p_lop.add_run("LỚP: "), size_pt=13, bold=True)
    format_run(p_lop.add_run("EC213.R12"), size_pt=13, bold=False)

    _cover_center(doc, "NHÓM SINH VIÊN THỰC HIỆN", size_pt=13, bold=True, after=8)

    # Bảng 4 thành viên Nhóm 06 (ẩn viền giống Report-THAM KHẢO.pdf)
    members = [
        ("La Vi Nhân Tài", "24521546"),
        ("Nguyễn Chí Hiếu", "24520499"),
        ("Chu Huỳnh Khánh An", "24520038"),
        ("Ngụy Trọng Phúc", "24521383"),
    ]
    tbl = doc.add_table(rows=len(members), cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tblPr = tbl._tbl.tblPr
    tblLayout = OxmlElement("w:tblLayout")
    tblLayout.set(qn("w:type"), "fixed")
    tblPr.append(tblLayout)
    col_ws = [3800, 2000]
    tblW = OxmlElement("w:tblW")
    tblW.set(qn("w:w"), str(sum(col_ws)))
    tblW.set(qn("w:type"), "dxa")
    tblPr.append(tblW)

    tblGrid = tbl._tbl.tblGrid
    for ch in list(tblGrid):
        tblGrid.remove(ch)
    for w in col_ws:
        gc = OxmlElement("w:gridCol")
        gc.set(qn("w:w"), str(w))
        tblGrid.append(gc)

    for idx, (name, mssv) in enumerate(members):
        row = tbl.rows[idx]
        for ci, txt in enumerate((name, mssv)):
            cell = row.cells[ci]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            tcPr = cell._tc.get_or_add_tcPr()
            tcW = OxmlElement("w:tcW")
            tcW.set(qn("w:w"), str(col_ws[ci]))
            tcW.set(qn("w:type"), "dxa")
            tcPr.append(tcW)
            tcB = OxmlElement("w:tcBorders")
            for side in ("top", "left", "bottom", "right"):
                b = OxmlElement(f"w:{side}")
                b.set(qn("w:val"), "none")
                tcB.append(b)
            tcPr.append(tcB)
            p = cell.paragraphs[0]
            p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT if ci == 0 else WD_ALIGN_PARAGRAPH.RIGHT
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.line_spacing = 1.2
            format_run(p.add_run(txt), size_pt=13, bold=False)

    _cover_center(doc, "Thành phố Hồ Chí Minh, 2026", size_pt=13, bold=True, before=72, after=0)
    doc.add_page_break()


def _build_preface_page(doc):
    add_front_title(doc, "LỜI MỞ ĐẦU", space_after=14)

    add_body(
        doc,
        "Trước hết, nhóm chúng em xin gửi lời cảm ơn chân thành đến quý thầy cô giảng viên Trường Đại học Công nghệ Thông tin – ĐHQG TP.HCM nói chung và quý thầy cô Khoa Hệ thống Thông tin nói riêng, những người đã tận tâm giảng dạy và trang bị cho chúng em nền tảng kiến thức vững chắc để thực hiện đồ án môn học này.",
        space_after=8,
    )
    add_body(
        doc,
        "Đặc biệt, nhóm chúng em xin bày tỏ lòng biết ơn sâu sắc đến thầy ThS. Văn Đức Sơn Hà – giảng viên phụ trách môn Quản trị Quan hệ Khách hàng và Nhà cung cấp (EC213.R12), người đã trực tiếp định hướng, theo sát tiến độ và đưa ra nhiều góp ý chuyên môn quý báu giúp nhóm hoàn thiện phương pháp tiếp cận bài toán nghiệp vụ lẫn kỹ thuật triển khai.",
        space_after=8,
    )
    add_body(
        doc,
        "Trong quá trình thực hiện đề tài \"Triển khai hệ thống CRM cho Cơ sở kinh doanh Trầm Hương Thanh Hằng\", dựa trên hệ thống lý thuyết được thầy truyền đạt kết hợp cùng việc tự nghiên cứu nền tảng mã nguồn mở Odoo 18 Community, quy trình BPMN, phân tích chi phí theo hoạt động (ABC), giá trị vòng đời khách hàng (CLV) và tích hợp đa kênh, Nhóm 06 đã nỗ lực xây dựng giải pháp sát với đặc thù thương mại thuần túy của doanh nghiệp. Tuy nhiên, do giới hạn về thời gian thực hiện và kinh nghiệm thực tế trong môi trường vận hành thương mại, đồ án khó tránh khỏi những thiếu sót nhất định.",
        space_after=8,
    )
    add_body(
        doc,
        "Nhóm rất trân trọng và mong nhận được những ý kiến đóng góp từ phía thầy để rút kinh nghiệm, hoàn thiện kiến thức chuyên môn và vận dụng hiệu quả vào các dự án thực tiễn sau này.",
        space_after=8,
    )
    add_body(
        doc,
        "Một lần nữa, tập thể Nhóm 06 xin chân thành cảm ơn thầy đã dành thời gian và tâm huyết hướng dẫn. Kính chúc thầy luôn dồi dào sức khỏe, hạnh phúc và gặt hái nhiều thành công trong sự nghiệp giảng dạy.",
        space_after=20,
    )

    def sign_line(text, bold=False, italic=False, after=3):
        p = doc.add_paragraph()
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.left_indent = Cm(7.5)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(after)
        p.paragraph_format.line_spacing = 1.25
        format_run(p.add_run(text), size_pt=13, bold=bold, italic=italic)

    sign_line("Thành phố Hồ Chí Minh, tháng 12 năm 2026", italic=True, after=4)
    sign_line("Nhóm sinh viên thực hiện", bold=True, after=6)
    sign_line("La Vi Nhân Tài")
    sign_line("Nguyễn Chí Hiếu")
    sign_line("Chu Huỳnh Khánh An")
    sign_line("Ngụy Trọng Phúc", after=0)

    doc.add_page_break()


def _build_lecturer_review_page(doc):
    add_front_title(doc, "NHẬN XÉT CỦA GIẢNG VIÊN", space_after=16)

    for _ in range(22):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.line_spacing = 1.25
        pPr = p._p.get_or_add_pPr()
        tabs = OxmlElement("w:tabs")
        tab = OxmlElement("w:tab")
        tab.set(qn("w:val"), "right")
        tab.set(qn("w:leader"), "dot")
        tab.set(qn("w:pos"), str(CONTENT_WIDTH_DXA))
        tabs.append(tab)
        pPr.append(tabs)
        format_run(p.add_run("\t"), size_pt=13)

    doc.add_page_break()


def _build_toc_page(doc):
    add_front_title(doc, "MỤC LỤC", space_after=12)
    add_toc_field(
        doc,
        'TOC \\o "1-4" \\h \\z \\u',
        "[Mục lục tự động (Word TOC Field) — tự động cập nhật khi mở trong Microsoft Word]",
    )


def _build_list_of_figures_page(doc):
    p_title = add_front_title(doc, "DANH MỤC HÌNH ẢNH", space_after=6)
    p_title.paragraph_format.page_break_before = True
    add_toc_field(
        doc,
        'TOC \\h \\z \\c "Hình"',
        "[Danh mục hình ảnh tự động (Table of Figures) — tự động cập nhật khi mở trong Microsoft Word]",
    )


def build_front_matter(doc, ctx):
    """Xây dựng đủ 5 trang Phần đầu sách ở Section 1 (không đánh số trang)."""
    _build_cover_page(doc, ctx["uit_logo_bytes"])
    _build_preface_page(doc)
    _build_lecturer_review_page(doc)
    _build_toc_page(doc)
    _build_list_of_figures_page(doc)
