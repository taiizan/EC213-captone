# -*- coding: utf-8 -*-
"""
CHƯƠNG 3. QUẢN LÝ CHI PHÍ (Tiêu chí A4.5)
Bám sát đúng cấu trúc 3.1 -> 3.3 của Report-Nhom3.docx, chuyển hóa tự nhiên sang ngữ cảnh Trầm Hương Thanh Hằng.
Áp dụng /humanizer: thẳng vào cách tiếp cận, không câu kết sáo rỗng, không bôi đậm trang trí.
"""

from report_core import (
    add_body,
    add_bullet,
    add_chapter_h1,
    add_h2,
)


def build_ch3_cost_clv_abc(doc, ctx):
    """Xây dựng toàn bộ CHƯƠNG 3. QUẢN LÝ CHI PHÍ (3.1 -> 3.3)."""
    dash_id = ctx["dash_num_id"]
    bullet_id = ctx["bullet_num_id"]

    add_chapter_h1(doc, "CHƯƠNG 3. QUẢN LÝ CHI PHÍ", is_first_in_section=False)

    # --------------------------------------------------------------------------
    # 3.1. QUẢN LÝ CHI PHÍ
    # --------------------------------------------------------------------------
    add_h2(doc, "3.1. Quản lý Chi phí")
    add_body(
        doc,
        "Trong phạm vi đồ án, nhóm tìm hiểu hướng sử dụng phân hệ kế toán / hóa đơn (Invoicing / Accounting) kết hợp tài khoản phân tích (Analytic Accounts) để theo dõi các khoản chi phí liên quan đến marketing, tư vấn và chăm sóc khách hàng của Trầm Hương Thanh Hằng. Cách tiếp cận thực hiện như sau:",
    )

    add_bullet(doc, bullet_id, "Thiết lập nhóm tài khoản chi phí:")
    for sub in [
        "Chi phí quảng cáo và tiếp thị đa kênh (Facebook, TikTok, Google, Website).",
        "Chi phí vận hành tư vấn bán hàng và gửi mẫu thử trầm hương.",
        "Chi phí đóng gói hộp quà biếu và trưng bày tại cửa hàng.",
        "Chi phí chăm sóc hậu mãi, bảo dưỡng vòng trầm cho khách hàng.",
    ]:
        add_bullet(doc, dash_id, sub)

    add_bullet(doc, bullet_id, "Ghi nhận hóa đơn từ nhà cung cấp (Vendor Bills) và phân loại vào đúng tài khoản chi phí tương ứng.")
    add_bullet(doc, bullet_id, "Liên kết chi phí với khách hàng hoặc cơ hội (Opportunity) thông qua Analytic Accounts hoặc Analytic Plans (ví dụ: \"Quảng cáo Lead\", \"Gửi mẫu trầm\", \"Chăm sóc VIP\").")
    add_bullet(doc, bullet_id, "Gắn chi phí về từng Sales Team (Đội Sỉ B2B và Đội Khách Lẻ VIP) để phục vụ đánh giá hiệu quả theo đội bán hàng.")

    add_body(
        doc,
        "Nhóm đã nắm được cách thiết lập các mục trên ở mức mô hình hóa trên Odoo. Tuy nhiên, do cửa hàng chưa cung cấp số liệu kế toán thực tế và chưa tách chi phí chi tiết đến từng hoạt động hằng ngày nên phần triển khai hiện dừng ở mức thiết kế quy trình chuẩn bị dữ liệu, chưa tự động hóa hạch toán chi phí sâu.",
    )

    # --------------------------------------------------------------------------
    # 3.2. CLV (CUSTOMER LIFETIME VALUES)
    # --------------------------------------------------------------------------
    add_h2(doc, "3.2. CLV (Customer Lifetime Values)")
    add_body(
        doc,
        "Chỉ số CLV giúp cửa hàng trầm hương ước tính giá trị dài hạn của một khách hàng dựa trên doanh thu và chi phí phát sinh trong suốt vòng đời mua hàng. Trong Odoo, dữ liệu tính CLV lấy từ phân hệ Sales, CRM và Invoicing theo các bước sau:",
    )

    add_bullet(doc, bullet_id, "Thu thập tổng doanh thu từ các đơn hàng đã xác nhận (Sales Order) của từng khách hàng hoặc phân khúc.")
    add_bullet(doc, bullet_id, "Tổng hợp chi phí marketing, tư vấn, gửi mẫu thử và chăm sóc gắn với khách hàng đó qua Analytic Accounts.")
    add_bullet(doc, bullet_id, "Tính CLV theo công thức cơ bản: CLV = Tổng doanh thu từ khách hàng - Tổng chi phí phát sinh.")
    add_bullet(doc, bullet_id, "Tính CLV dự phóng khi theo dõi chu kỳ mua lặp lại (nhang trầm hàng tháng, quà biếu dịp lễ Tết): CLV = (Giá trị trung bình mỗi đơn hàng x Số lần mua dự kiến) - Chi phí duy trì chăm sóc.")

    add_body(
        doc,
        "Do chưa có dữ liệu chi phí vận hành thực tế dài hạn, nhóm chưa xây dựng bảng tính CLV tự động trong hệ thống nhưng đã thiết kế sẵn trường phân khúc khách hàng và nguồn tiếp cận để phục vụ tính toán khi vận hành lâu dài.",
    )

    # --------------------------------------------------------------------------
    # 3.3. ABC (ACTIVITY-BASED COSTING)
    # --------------------------------------------------------------------------
    add_h2(doc, "3.3. ABC (Activity-based Costing)")
    add_body(
        doc,
        "Phương pháp ABC phân bổ chi phí theo từng hoạt động cụ thể, phù hợp với cửa hàng trầm hương vốn cần nhiều bước tư vấn như lọc Lead, gọi điện tư vấn chất gỗ, gửi mẫu hoặc hẹn xem trực tiếp và chăm sóc sau bán. Quy trình áp dụng ABC trên Odoo gồm các bước:",
    )

    add_bullet(doc, bullet_id, "Xác định các hoạt động chính cần tính chi phí:")
    for act in [
        "Chạy quảng cáo Facebook, Zalo OA, Website thu Lead.",
        "Gọi điện tư vấn mẫu sản phẩm, kích cỡ hạt và ngân sách.",
        "Hẹn khách trải nghiệm mùi trầm tại cửa hàng hoặc gửi mẫu thử cho đối tác sỉ.",
        "Chăm sóc, nhắc tái mua nhang trầm định kỳ và bảo dưỡng dây chuỗi.",
    ]:
        add_bullet(doc, dash_id, act)

    add_bullet(doc, bullet_id, "Thiết lập các Analytic Accounts tương ứng cho từng nhóm hoạt động.")
    add_bullet(doc, bullet_id, "Ghi nhận chi phí phát sinh thực tế (chi phí quảng cáo, chi phí mẫu thử, chi phí nhân sự tư vấn).")
    add_bullet(doc, bullet_id, "Phân bổ chi phí về đúng hoạt động và đúng cơ hội (Opportunity) để biết khách hàng nào tiêu tốn nhiều nguồn lực chăm sóc nhất.")
