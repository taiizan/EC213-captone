# -*- coding: utf-8 -*-
"""Xuất 2 tài liệu báo cáo học thuật chuẩn UIT dùng chung template với Report - Nhóm 06.docx:
1. output_baocao/Module-ChucNang-Nhom06.docx (A4.9.1)
2. output_baocao/Module-Reporting-Nhom06.docx (A4.9.2)
"""

import io
import sys
from pathlib import Path

from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

BASE_DIR = Path(r"C:\Users\NHAN TAI\odoo crm thanh hằng")
SCRIPTS_DIR = BASE_DIR / "output_baocao" / "scripts"
SHOT_DIR = BASE_DIR / "output_baocao" / "screenshots" / "a49"
OUT_DIR = BASE_DIR / "output_baocao"

if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from report_core import (
    RGB_BLACK,
    TEMPLATE_PATH,
    add_body,
    add_bullet,
    add_chapter_h1,
    add_figure_with_caption,
    add_front_title,
    add_h2,
    add_minimal_table,
    add_toc_field,
    finalize_docx_package,
    format_run,
    init_academic_document,
    start_main_body_section,
)


def _img(name):
    return (SHOT_DIR / name).read_bytes()


def _cover_center(doc, text, size_pt=14, bold=True, before=0, after=3, line=1.2):
    p = doc.add_paragraph()
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = line
    # Bù lệch lề trái 3.0cm vs phải 2.0cm (-0.5cm) giống hệt front_matter.py của Report
    p.paragraph_format.left_indent = Cm(-0.5)
    format_run(p.add_run(text), size_pt=size_pt, bold=bold, color=RGB_BLACK)
    return p


def _build_report_template_front_matter(doc, ctx, title_line_1, title_line_2, title_line_3):
    """Dựng trang bìa (logo UIT, khung viền, bảng 4 thành viên ẩn viền), Mục lục và Danh mục hình ảnh
    dùng chung template với Report - Nhóm 06.docx (front_matter.py)."""
    _cover_center(doc, "ĐẠI HỌC QUỐC GIA TP. HỒ CHÍ MINH", size_pt=13.5, bold=True, before=4, after=2)
    _cover_center(doc, "TRƯỜNG ĐẠI HỌC CÔNG NGHỆ THÔNG TIN", size_pt=14, bold=True, after=2)
    _cover_center(doc, "KHOA HỆ THỐNG THÔNG TIN", size_pt=13.5, bold=True, after=18)

    p_logo = doc.add_paragraph()
    p_logo.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_logo.paragraph_format.left_indent = Cm(-0.5)
    p_logo.paragraph_format.space_before = Pt(4)
    p_logo.paragraph_format.space_after = Pt(24)
    p_logo.add_run().add_picture(io.BytesIO(ctx["uit_logo_bytes"]), width=Cm(3.8))

    _cover_center(doc, title_line_1, size_pt=16, bold=True, after=6)
    _cover_center(doc, title_line_2, size_pt=16, bold=True, after=4)
    _cover_center(doc, title_line_3, size_pt=15, bold=True, after=24)

    for label, val, sp_after in (
        ("GIẢNG VIÊN HƯỚNG DẪN: ", "ThS. Văn Đức Sơn Hà", 6),
        ("NHÓM: ", "06", 6),
        ("LỚP: ", "EC213.R12", 8),
    ):
        p = doc.add_paragraph()
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.left_indent = Cm(-0.5)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(sp_after)
        format_run(p.add_run(label), size_pt=13, bold=True)
        format_run(p.add_run(val), size_pt=13, bold=False)

    _cover_center(doc, "NHÓM SINH VIÊN THỰC HIỆN", size_pt=13, bold=True, after=8)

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

    _cover_center(doc, "Thành phố Hồ Chí Minh, 2026", size_pt=13, bold=True, before=64, after=0)
    doc.add_page_break()

    # Trang Mục lục
    add_front_title(doc, "MỤC LỤC", space_after=12)
    add_toc_field(
        doc,
        'TOC \\o "1-4" \\h \\z \\u',
        "Mục lục tự động (cập nhật khi mở trong Microsoft Word).",
    )

    # Trang Danh mục hình ảnh
    p_tof = add_front_title(doc, "DANH MỤC HÌNH ẢNH", space_after=6)
    p_tof.paragraph_format.page_break_before = True
    add_toc_field(
        doc,
        'TOC \\h \\z \\c "Hình"',
        "Danh mục hình ảnh tự động (cập nhật khi mở trong Microsoft Word).",
    )


def build_doc_a491():
    """Tạo output_baocao/Module-ChucNang-Nhom06.docx (A4.9.1) theo văn phong /humanizer."""
    out_path = OUT_DIR / "Module-ChucNang-Nhom06.docx"
    doc, ctx = init_academic_document(TEMPLATE_PATH)
    doc.core_properties.author = "Nhóm 06 - EC213.R12 - UIT"
    doc.core_properties.title = "Báo cáo Module Chức năng - Trầm Hương Thanh Hằng (A4.9.1)"
    num_id = ctx["bullet_num_id"]

    _build_report_template_front_matter(
        doc,
        ctx,
        "BÁO CÁO MODULE CHỨC NĂNG (A4.9.1)",
        "QUẢN LÝ LỊCH SỬ TƯƠNG TÁC ĐA KÊNH VÀ WEBHOOK",
        "ĐỀ TÀI: CRM TRẦM HƯƠNG THANH HẰNG",
    )

    start_main_body_section(doc)

    # CHƯƠNG 1
    add_chapter_h1(doc, "CHƯƠNG 1. BÀI TOÁN NGHIỆP VỤ VÀ GIẢI PHÁP", is_first_in_section=True)

    add_h2(doc, "1.1. Vấn đề đặt ra")
    add_body(
        doc,
        "Khách hàng của Trầm Hương Thanh Hằng thường liên hệ qua 4 nguồn: điền biểu mẫu trên Website, đặt đơn COD trên WooCommerce, nhắn tin Fanpage Facebook và gọi hotline hoặc ghé cửa hàng 64 Cộng Hòa. Với Odoo 18 Community mặc định, nhân viên tư vấn phải ghi nội dung trao đổi vào mục ghi chú (Chatter) trên từng cơ hội. Vì ghi chú ở dạng văn bản tự do, người quản lý khó lọc lại xem khách đến từ kênh nào, nhân viên đã gọi bao nhiêu lần hay kết quả sau mỗi lần liên hệ ra sao.",
    )

    add_h2(doc, "1.2. Giải pháp trên Odoo 18 Community")
    add_body(
        doc,
        "Bản Odoo Enterprise có sẵn ứng dụng Social Marketing để gom tin nhắn và tương tác từ nhiều kênh. Do đồ án triển khai trên bản Odoo 18 Community (giấy phép LGPL-3), nhóm viết module th_crm_social_webhook (phiên bản 18.0.1.1.0) làm phần thay thế tương đương. Module giữ nguyên luồng nhận Lead từ /lead-form-wp và Webhook WooCommerce ở phần trước, đồng thời thêm bảng lịch sử tương tác đa kênh nối thẳng vào từng cơ hội (crm.lead).",
    )
    add_bullet(doc, num_id, "Phân loại từng lượt trao đổi theo 4 kênh thực tế: Form Website, Đơn hàng WooCommerce COD, Fanpage Facebook và Cửa hàng / Hotline.")
    add_bullet(doc, num_id, "Tự động tạo sẵn một dòng tương tác khi khách gửi biểu mẫu /lead-form-wp hoặc đặt đơn hàng COD từ WooCommerce.")
    add_bullet(doc, num_id, "Hiển thị nút đếm số lượt tương tác và tab Lịch sử tương tác ngay trên biểu mẫu cơ hội, kèm một menu riêng để xem toàn bộ lịch sử trong CRM.")

    # CHƯƠNG 2
    add_chapter_h1(doc, "CHƯƠNG 2. CẤU TRÚC MODULE VÀ THIẾT KẾ DỮ LIỆU")

    add_h2(doc, "2.1. Thông tin module")
    add_body(
        doc,
        "Mã nguồn đặt tại thư mục addons/th_crm_social_webhook, khai báo phụ thuộc các module có sẵn của Odoo gồm crm, website, utm và base_automation. Bên trong gồm các phần quen thuộc của một module Odoo: tệp khai báo __manifest__.py, thư mục models chứa định nghĩa bảng và hàm xử lý, thư mục controllers mở đường dẫn HTTP/Webhook, tệp security/ir.model.access.csv chia quyền truy cập và thư mục views chứa giao diện XML.",
    )
    add_figure_with_caption(
        doc,
        _img("a49_1_01_module_info.png"),
        chapter_num=2,
        fig_num=1,
        title="Thông tin module th_crm_social_webhook sau khi cài đặt trên Odoo 18",
    )

    add_h2(doc, "2.2. Thiết kế model th.crm.interaction và mở rộng crm.lead")
    add_body(
        doc,
        "Nhóm tạo bảng mới th.crm.interaction để lưu từng lần tương tác với khách hàng. Mỗi dòng đều nối về một cơ hội trong bảng crm.lead bằng khóa ngoại Many2one (khi xóa cơ hội, các dòng lịch sử đi kèm cũng tự xóa theo). Bảng gồm 6 trường dữ liệu chính:",
    )
    add_bullet(doc, num_id, "lead_id (Many2one -> crm.lead): Cơ hội gắn với lượt tương tác, bắt buộc phải chọn.")
    add_bullet(doc, num_id, "channel (Selection): Kênh tiếp cận gồm 4 giá trị là website_form (Form Website), woocommerce_cod (Đơn hàng WooCommerce COD), facebook (Fanpage Facebook) và store_hotline (Cửa hàng / Hotline).")
    add_bullet(doc, num_id, "interaction_date (Datetime): Ngày giờ diễn ra lượt tương tác, mặc định lấy thời điểm hiện tại.")
    add_bullet(doc, num_id, "user_id (Many2one -> res.users): Nhân viên tư vấn tiếp nhận hoặc gọi lại cho khách.")
    add_bullet(doc, num_id, "outcome (Selection): Kết quả sau khi trao đổi gồm 4 mức là interested (Quan tâm), need_followup (Cần chăm sóc thêm), quoted (Đã gửi báo giá) và no_response (Chưa phản hồi).")
    add_bullet(doc, num_id, "summary (Text): Ghi chú ngắn nội dung khách hỏi và việc cần làm tiếp theo.")

    add_body(
        doc,
        "Ở phía bảng crm.lead, nhóm mở rộng thêm trường interaction_ids (One2many) để hiển thị danh sách tương tác trong tab mới và trường interaction_count (Integer) tự đếm số dòng để gắn lên nút Smart Button ở đầu màn hình cơ hội.",
    )

    add_h2(doc, "2.3. Phân quyền sử dụng")
    add_body(
        doc,
        "Tệp security/ir.model.access.csv chia quyền trên bảng th.crm.interaction theo hai nhóm có sẵn của phân hệ bán hàng. Nhóm nhân viên bán hàng (sales_team.group_sale_salesman) được xem, thêm và sửa lượt tương tác nhưng không được xóa lịch sử đã lưu. Nhóm quản lý bán hàng (sales_team.group_sale_manager) có đủ cả bốn quyền xem, thêm, sửa và xóa.",
    )

    # CHƯƠNG 3
    add_chapter_h1(doc, "CHƯƠNG 3. CƠ CHẾ HOẠT ĐỘNG VÀ KẾT QUẢ THỰC TẾ")

    add_h2(doc, "3.1. Luồng ghi nhận tương tác")
    add_body(
        doc,
        "Dữ liệu tương tác đi vào hệ thống theo hai hướng tự động và nhập tay:",
    )
    add_bullet(doc, num_id, "Từ biểu mẫu Website (/lead-form-wp): Khi khách nhấn gửi form tư vấn trên trang Liên hệ WordPress, hàm th_create_wp_iframe_lead tạo cơ hội mới và tự ghi thêm 1 dòng tương tác thuộc kênh website_form với trạng thái interested.")
    add_bullet(doc, num_id, "Từ đơn hàng WooCommerce: Khi khách đặt đơn COD, WooCommerce bắn Webhook về đường dẫn /api/th/webhook/woo-order. Sau khi kiểm tra chữ ký HMAC-SHA256 và tạo cơ hội, hàm th_process_woo_order_webhook tự ghi thêm 1 dòng tương tác thuộc kênh woocommerce_cod với trạng thái quoted.")
    add_bullet(doc, num_id, "Nhập thủ công: Khi khách nhắn Fanpage Facebook, gọi điện hotline hoặc đến trực tiếp cửa hàng, nhân viên mở tab Lịch sử tương tác trong cơ hội hoặc vào menu CRM -> Sales -> Lịch sử tương tác để thêm dòng mới.")

    add_h2(doc, "3.2. Kết quả chạy trên Odoo 18")
    add_body(
        doc,
        "Nhóm nâng cấp module trên container Docker Odoo 18 (cơ sở dữ liệu crm_thanhhang) và chạy script nạp 40 lượt tương tác mẫu lên 21 cơ hội gốc ([CH-001] đến [CH-021]), phân bổ đủ 4 kênh và 4 tài khoản thành viên trong nhóm. Toàn bộ 36 sản phẩm, 18 khách hàng, 21 cơ hội gốc và 7 báo giá trước đó đều được giữ nguyên.",
    )

    add_figure_with_caption(
        doc,
        _img("a49_1_02_lead_form_tab_interactions.png"),
        chapter_num=3,
        fig_num=1,
        title="Biểu mẫu cơ hội crm.lead hiển thị nút đếm Tương tác và tab Lịch sử tương tác",
    )

    add_body(
        doc,
        "Người quản lý có thể vào đường dẫn CRM -> Sales -> Lịch sử tương tác để xem toàn bộ 40 lượt trao đổi theo thứ tự mới nhất, đồng thời lọc nhanh theo từng kênh, từng nhân viên hoặc kết quả tư vấn.",
    )

    add_figure_with_caption(
        doc,
        _img("a49_1_03_interaction_list.png"),
        chapter_num=3,
        fig_num=2,
        title="Danh sách 40 lượt tương tác đa kênh tại menu CRM -> Sales -> Lịch sử tương tác",
    )

    add_figure_with_caption(
        doc,
        _img("a49_1_04_interaction_form.png"),
        chapter_num=3,
        fig_num=3,
        title="Giao diện Form View xem chi tiết một lượt tương tác",
    )

    doc.save(str(out_path))
    finalize_docx_package(out_path)
    print(f"DOCX_OK {out_path}")


def build_doc_a492():
    """Tạo output_baocao/Module-Reporting-Nhom06.docx (A4.9.2) theo văn phong /humanizer."""
    out_path = OUT_DIR / "Module-Reporting-Nhom06.docx"
    doc, ctx = init_academic_document(TEMPLATE_PATH)
    doc.core_properties.author = "Nhóm 06 - EC213.R12 - UIT"
    doc.core_properties.title = "Báo cáo Module Báo cáo Tương tác & Chuyển đổi - Trầm Hương Thanh Hằng (A4.9.2)"
    num_id = ctx["bullet_num_id"]

    _build_report_template_front_matter(
        doc,
        ctx,
        "BÁO CÁO MODULE BÁO CÁO (A4.9.2)",
        "PHÂN TÍCH TƯƠNG TÁC VÀ CHUYỂN ĐỔI ĐA KÊNH",
        "ĐỀ TÀI: CRM TRẦM HƯƠNG THANH HẰNG",
    )

    start_main_body_section(doc)

    # CHƯƠNG 1
    add_chapter_h1(doc, "CHƯƠNG 1. NHU CẦU BÁO CÁO VÀ HƯỚNG TRIỂN KHAI", is_first_in_section=True)

    add_h2(doc, "1.1. Hai câu hỏi quản lý cần theo dõi")
    add_body(
        doc,
        "Khi bảng lịch sử tương tác ở module A4.9.1 đã có dữ liệu thực tế, chủ cửa hàng cần xem nhanh hai góc nhìn để phân bổ công việc và ngân sách bán hàng:",
    )
    add_bullet(doc, num_id, "Trong 4 kênh tiếp cận (Cửa hàng / Hotline, Fanpage Facebook, Form Website, Đơn hàng WooCommerce COD), kênh nào mang về nhiều cơ hội, có tỷ lệ chốt đơn (Win Rate) và tổng doanh thu kỳ vọng cao nhất?")
    add_bullet(doc, num_id, "Mỗi nhân viên tư vấn đang phụ trách bao nhiêu lượt tương tác, chốt được bao nhiêu cơ hội và trung bình cần bao nhiêu lượt trao đổi cho một cơ hội?")

    add_h2(doc, "1.2. Cách làm tương đương trên Odoo 18 Community")
    add_body(
        doc,
        "Bản Odoo Enterprise có sẵn công cụ Spreadsheet và Dashboard nâng cao để ghép số liệu từ nhiều bảng. Trên bản Odoo 18 Community (LGPL-3), nhóm lập trình module th_crm_social_report (phiên bản 18.0.1.0.0) phụ thuộc vào hai module crm và th_crm_social_webhook. Module dùng hai model SQL View chỉ đọc (_auto = False) để PostgreSQL tự tổng hợp số liệu ngay lúc người dùng mở màn hình, hiển thị đủ 3 chế độ List, Pivot và Graph dưới menu CRM -> Reporting -> Báo cáo Tương tác & Chuyển đổi.",
    )
    add_figure_with_caption(
        doc,
        _img("a49_2_00_module_info.png"),
        chapter_num=1,
        fig_num=1,
        title="Thông tin module th_crm_social_report sau khi cài đặt trên Odoo 18",
    )

    # CHƯƠNG 2
    add_chapter_h1(doc, "CHƯƠNG 2. THIẾT KẾ HAI SQL VIEW BÁO CÁO")

    add_h2(doc, "2.1. Báo cáo Hiệu quả theo Kênh tiếp cận (th.crm.channel.report)")
    add_body(
        doc,
        "Model th.crm.channel.report đọc dữ liệu từ ba bảng th_crm_interaction, crm_lead và crm_stage. Trong hàm init(), câu lệnh SQL tách thành hai bảng tạm: bảng channel_leads lấy danh sách cơ hội duy nhất (SELECT DISTINCT) theo từng kênh để không bị cộng trùng doanh thu kỳ vọng nếu một cơ hội có nhiều lượt tương tác, còn bảng channel_interactions đếm tổng số lượt tương tác của mỗi kênh. Các cột hiển thị gồm:",
    )
    add_bullet(doc, num_id, "channel: Tên kênh tiếp cận trong 4 kênh đang vận hành.")
    add_bullet(doc, num_id, "interaction_count: Tổng số lượt tương tác ghi nhận trên kênh.")
    add_bullet(doc, num_id, "lead_count: Số cơ hội duy nhất có tương tác thuộc kênh.")
    add_bullet(doc, num_id, "won_count và lost_count: Số cơ hội đã chốt thành công (is_won = True, active = True) và số cơ hội thất bại (active = False, probability = 0).")
    add_bullet(doc, num_id, "win_rate: Tỷ lệ chốt tính theo công thức (won_count / lead_count) * 100, hiển thị bằng thanh tiến độ progressbar.")
    add_bullet(doc, num_id, "expected_revenue: Tổng doanh thu kỳ vọng (VND) của các cơ hội duy nhất trên kênh.")

    add_h2(doc, "2.2. Báo cáo Hiệu suất theo Nhân viên tư vấn (th.crm.salesperson.report)")
    add_body(
        doc,
        "Model th.crm.salesperson.report gom dữ liệu theo nhân viên (user_id) trên bảng th_crm_interaction để theo dõi khối lượng tư vấn và tỷ lệ chuyển đổi của từng thành viên. Ngoài các cột số lượng tương tác, số cơ hội, Won, Lost và tỷ lệ chốt (progressbar), báo cáo tính thêm cột avg_interactions_per_lead bằng tổng lượt tương tác chia cho tổng số cơ hội mà nhân viên đó tham gia chăm sóc.",
    )

    add_h2(doc, "2.3. Số liệu tổng hợp từ cơ sở dữ liệu crm_thanhhang")
    add_body(
        doc,
        "Dưới đây là kết quả truy vấn trực tiếp từ 40 lượt tương tác trên 21 cơ hội gốc (giá bán và doanh thu kỳ vọng trong hệ thống là số liệu giả định mô phỏng cho đồ án):",
    )
    add_minimal_table(
        doc,
        headers=["Kênh tiếp cận", "Tương tác", "Cơ hội", "Won", "Lost", "Tỷ lệ chốt", "Doanh thu kỳ vọng (VND)"],
        rows=[
            ["Cửa hàng / Hotline", "14", "14", "3", "2", "21,43%", "173.390.000"],
            ["Fanpage Facebook", "10", "10", "2", "2", "20,00%", "53.310.000"],
            ["Form Website", "9", "9", "2", "1", "22,22%", "129.130.000"],
            ["Đơn hàng WooCommerce COD", "7", "7", "3", "1", "42,86%", "10.780.000"],
        ],
        col_widths_dxa=[2350, 950, 850, 700, 700, 1150, 2371],
        font_size=11,
        caption="Bảng 2.1. Số liệu Báo cáo Hiệu quả theo Kênh tiếp cận",
    )

    add_minimal_table(
        doc,
        headers=["Nhân viên tư vấn", "Tương tác", "Cơ hội", "Won", "Lost", "Tỷ lệ chốt", "Tương tác TB/CH"],
        rows=[
            ["Ngụy Trọng Phúc", "14", "10", "4", "3", "40,00%", "1,40"],
            ["Chu Huỳnh Khánh An", "10", "8", "2", "1", "25,00%", "1,25"],
            ["Nguyễn Chí Hiếu", "9", "7", "0", "0", "0,00%", "1,29"],
            ["La Vi Nhân Tài", "7", "7", "1", "0", "14,29%", "1,00"],
        ],
        col_widths_dxa=[2550, 1050, 900, 750, 750, 1300, 1771],
        font_size=11,
        caption="Bảng 2.2. Số liệu Báo cáo Hiệu suất theo Nhân viên tư vấn",
    )

    # CHƯƠNG 3
    add_chapter_h1(doc, "CHƯƠNG 3. KẾT QUẢ GIAO DIỆN BÁO CÁO TRÊN ODOO 18")

    add_h2(doc, "3.1. Báo cáo Hiệu quả theo Kênh tiếp cận (List, Pivot, Graph)")
    add_body(
        doc,
        "Mở đường dẫn CRM -> Reporting -> Báo cáo Tương tác & Chuyển đổi -> Hiệu quả theo Kênh tiếp cận. Kênh Cửa hàng / Hotline và Form Website có tổng doanh thu kỳ vọng lớn nhất do chứa nhiều đơn sỉ và quà biếu doanh nghiệp. Riêng kênh Đơn hàng WooCommerce COD có tỷ lệ chốt cao nhất (42,86%) vì khách đã chọn sẵn sản phẩm và đặt mua trực tiếp trên website.",
    )
    add_figure_with_caption(
        doc,
        _img("a49_2_01_channel_list.png"),
        chapter_num=3,
        fig_num=1,
        title="Báo cáo Hiệu quả theo Kênh tiếp cận ở chế độ Danh sách (List View)",
    )
    add_figure_with_caption(
        doc,
        _img("a49_2_02_channel_pivot.png"),
        chapter_num=3,
        fig_num=2,
        title="Báo cáo Hiệu quả theo Kênh tiếp cận ở chế độ Bảng chéo (Pivot View)",
    )
    add_figure_with_caption(
        doc,
        _img("a49_2_03_channel_graph.png"),
        chapter_num=3,
        fig_num=3,
        title="Báo cáo Hiệu quả theo Kênh tiếp cận ở chế độ Biểu đồ cột (Graph View)",
    )

    add_h2(doc, "3.2. Báo cáo Hiệu suất theo Nhân viên tư vấn (List, Pivot, Graph)")
    add_body(
        doc,
        "Mở đường dẫn CRM -> Reporting -> Báo cáo Tương tác & Chuyển đổi -> Hiệu suất theo Nhân viên tư vấn. Kết quả khớp với vai trò từng phòng ban trong nhóm: Phòng Kinh Doanh (Ngụy Trọng Phúc) và Phòng CSKH (Chu Huỳnh Khánh An) phụ trách tư vấn sâu và chốt đơn nên có tỷ lệ chuyển đổi cao nhất, còn Phòng Marketing (Nguyễn Chí Hiếu) đảm nhận tiếp nhận và sàng lọc đầu mối mới ở giai đoạn đầu nên chưa phát sinh cơ hội Won.",
    )
    add_figure_with_caption(
        doc,
        _img("a49_2_04_salesperson_list.png"),
        chapter_num=3,
        fig_num=4,
        title="Báo cáo Hiệu suất theo Nhân viên tư vấn ở chế độ Danh sách (List View)",
    )
    add_figure_with_caption(
        doc,
        _img("a49_2_05_salesperson_pivot.png"),
        chapter_num=3,
        fig_num=5,
        title="Báo cáo Hiệu suất theo Nhân viên tư vấn ở chế độ Bảng chéo (Pivot View)",
    )
    add_figure_with_caption(
        doc,
        _img("a49_2_06_salesperson_graph.png"),
        chapter_num=3,
        fig_num=6,
        title="Báo cáo Hiệu suất theo Nhân viên tư vấn ở chế độ Biểu đồ cột (Graph View)",
    )

    doc.save(str(out_path))
    finalize_docx_package(out_path)
    print(f"DOCX_OK {out_path}")


if __name__ == "__main__":
    build_doc_a491()
    build_doc_a492()
