# -*- coding: utf-8 -*-
"""
CHƯƠNG 1. TỔNG QUAN ĐỀ TÀI (Tiêu chí A4.1)
Bám sát đúng cấu trúc mục lục Report-Nhom3.docx:
- 1.1. Lý do chọn đề tài (tổng quát cửa hàng Trầm Hương Thanh Hằng, bỏ bảng danh mục/địa chỉ chi tiết)
- 1.2. Mục tiêu
- 1.3. Các công cụ
- 1.4. Giới thiệu công cụ (1.4.1. Odoo là gì?, 1.4.2. Ưu điểm của Odoo, 1.4.3. Nhược điểm của Odoo)
Áp dụng /humanizer: văn phong mộc mạc, trực diện, không gạch nối trang trí, không bôi đậm lạm dụng.
"""

from report_core import (
    add_body,
    add_bullet,
    add_chapter_h1,
    add_h2,
    add_h3,
    add_numbered_point,
)


def build_ch1_overview(doc, ctx):
    """Xây dựng toàn bộ CHƯƠNG 1. TỔNG QUAN ĐỀ TÀI theo cấu trúc tối giản chuẩn UIT."""
    dash_id = ctx["dash_num_id"]

    add_chapter_h1(doc, "CHƯƠNG 1. TỔNG QUAN ĐỀ TÀI", is_first_in_section=True)

    # --------------------------------------------------------------------------
    # 1.1. LÝ DO CHỌN ĐỀ TÀI
    # --------------------------------------------------------------------------
    add_h2(doc, "1.1. Lý do chọn đề tài")
    add_body(
        doc,
        "Việc chọn cửa hàng kinh doanh trầm hương Trầm Hương Thanh Hằng để triển khai hệ thống CRM xuất phát từ các lý do sau:",
    )

    add_numbered_point(
        doc,
        1,
        "Nhu cầu mua trầm hương và vật phẩm phong thủy tăng đều. ",
        "Thị trường trầm hương, nhang sạch và quà biếu gỗ quý ngày càng mở rộng cho nhu cầu sử dụng hằng ngày lẫn biếu tặng lễ Tết. Lượng khách mua lẻ, khách biếu tặng và đối tác sỉ tăng lên nên cửa hàng cần quản lý thông tin khách hàng bài bản.",
    )
    add_numbered_point(
        doc,
        2,
        "Cạnh tranh giữa các cửa hàng đòi hỏi chăm sóc cá nhân hóa. ",
        "Sản phẩm trầm hương có giá trị cao và phụ thuộc nhiều vào uy tín tư vấn. Việc áp dụng CRM giúp nhân viên phản hồi nhanh, lưu lại sở thích mùi hương hay kích cỡ hạt của từng người mua để tư vấn đúng nhu cầu.",
    )
    add_numbered_point(
        doc,
        3,
        "Quy trình tư vấn và báo giá gồm nhiều bước. ",
        "Nhiều mặt hàng tại cửa hàng cần trao đổi kỹ về chất gỗ, phân khúc ngân sách và chiết khấu theo số lượng trước khi chốt đơn. CRM chuẩn hóa quy trình từ lúc tiếp nhận nhu cầu, gửi báo giá PDF qua email đến theo dõi thương lượng, hạn chế bỏ sót khách.",
    )
    add_numbered_point(
        doc,
        4,
        "Khách hàng tiếp cận cửa hàng qua nhiều kênh. ",
        "Người mua tìm đến Trầm Hương Thanh Hằng qua Website, Facebook, Zalo OA, TikTok và trực tiếp tại cửa hàng. Hệ thống CRM gom dữ liệu đầu mối về một nơi, giúp đánh giá kênh nào mang lại nhiều đơn hàng chất lượng.",
    )
    add_numbered_point(
        doc,
        5,
        "Yêu cầu duy trì chăm sóc hậu mãi và nhắc mua lặp lại. ",
        "Khách mua nhang trầm thường tiêu dùng theo chu kỳ hàng tháng, còn khách mua vòng trầm cần hướng dẫn bảo quản và bán thêm vật phẩm đi kèm. CRM hỗ trợ đặt lịch nhắc nhân viên chăm sóc đúng thời điểm.",
    )
    add_numbered_point(
        doc,
        6,
        "Nhu cầu chuẩn hóa vận hành để mở rộng kinh doanh. ",
        "Cửa hàng hoạt động theo mô hình thương mại thuần túy, tập trung phân phối các mặt hàng trầm hương và gỗ quý hoàn thiện. Chuẩn hóa dữ liệu trên CRM giúp đội ngũ phối hợp thống nhất và có cơ sở mở rộng tệp đại lý B2B.",
    )

    add_body(
        doc,
        "Từ những lý do trên, triển khai CRM tại Trầm Hương Thanh Hằng giúp giảm thao tác thủ công, giữ lịch sử tương tác xuyên suốt và hỗ trợ theo dõi hiệu quả bán hàng theo số liệu thực tế. Do website cửa hàng áp dụng cơ chế liên hệ báo giá, các đơn giá và chi phí dùng để minh họa trong đồ án là số liệu giả định mô phỏng.",
    )

    # --------------------------------------------------------------------------
    # 1.2. MỤC TIÊU
    # --------------------------------------------------------------------------
    add_h2(doc, "1.2. Mục tiêu")
    add_body(doc, "Tìm hiểu và tự động hóa một số quy trình quản trị quan hệ khách hàng qua công cụ Odoo 18 CRM, cụ thể gồm:")

    goals = [
        "Cài đặt và cấu hình hệ thống Odoo 18 Community, gồm tạo người dùng, phòng ban, phân quyền và các thiết lập vận hành cơ bản.",
        "Hoàn thiện cấu hình gửi email qua Gmail SMTP phục vụ gửi báo giá và thông báo chăm sóc khách hàng.",
        "Xây dựng Pipeline bán hàng, thiết lập các giai đoạn xử lý Lead và danh mục nguyên nhân thất bại.",
        "Thiết kế và mô tả quy trình CRM theo chuẩn BPMN, sau đó đối chiếu vận hành trên Odoo.",
        "Sử dụng Odoo CRM để quản lý hồ sơ khách hàng, lịch sử trao đổi và các hoạt động chăm sóc.",
        "Tìm hiểu cách ứng dụng CLV và ABC vào quản lý chi phí và đánh giá giá trị khách hàng từ dữ liệu CRM.",
        "Khai thác các báo cáo có sẵn trên Odoo CRM và Sales để theo dõi hiệu quả bán hàng.",
        "Tìm hiểu cơ chế API và Webhook trong Odoo 18 để mở rộng kết nối với hệ thống bên ngoài.",
        "Tích hợp Lead Form vào website WordPress nhằm thu thập và đồng bộ thông tin khách hàng về CRM.",
        "Phát triển module tùy chỉnh trên Odoo 18 phù hợp với nghiệp vụ thực tế của cửa hàng trầm hương.",
    ]
    for g in goals:
        add_bullet(doc, dash_id, g)

    # --------------------------------------------------------------------------
    # 1.3. CÁC CÔNG CỤ
    # --------------------------------------------------------------------------
    add_h2(doc, "1.3. Các công cụ")
    add_body(doc, "Phần mềm ERP: Odoo (phiên bản Odoo 18 Community).", space_after=4)
    add_body(doc, "Các phần mềm hỗ trợ: Docker, PostgreSQL, Cloudflare Tunnel, Gmail SMTP, WordPress, Python, Postman, Camunda Modeler.")

    # --------------------------------------------------------------------------
    # 1.4. GIỚI THIỆU CÔNG CỤ
    # --------------------------------------------------------------------------
    add_h2(doc, "1.4. Giới thiệu công cụ")

    add_h3(doc, "1.4.1. Odoo là gì?")
    add_body(
        doc,
        "Odoo (trước đây gọi là OpenERP) là phần mềm hoạch định nguồn lực doanh nghiệp (ERP) mã nguồn mở, cho phép tùy chỉnh và phát triển thêm tính năng theo nhu cầu. Hệ thống tích hợp sẵn nhiều phân hệ cơ bản như CRM, bán hàng, kế toán, quản lý kho, quản lý nhân sự và cho phép doanh nghiệp bật tắt hoặc viết thêm module riêng.",
    )
    add_body(
        doc,
        "Với hơn 70 phân hệ tích hợp sẵn và hơn 40.000 ứng dụng do cộng đồng phát triển, dưới đây là 5 phân hệ tiêu biểu được sử dụng trong đồ án:",
    )

    modules_used = [
        (
            "Odoo CRM",
            "Quản lý thông tin đầu mối (Leads) và cơ hội bán hàng tập trung trên bảng Pipeline trực quan. Hệ thống giúp theo dõi từng bước tư vấn, ghi lại lịch sử gọi điện hay gửi email, phân bổ đội kinh doanh và thống kê nguyên nhân mất đơn.",
        ),
        (
            "Odoo Sales",
            "Hỗ trợ tạo báo giá nhanh trực tiếp từ cơ hội trên CRM và chuyển thành đơn bán hàng khi khách đồng ý. Nhân viên có thể áp dụng mức chiết khấu theo số lượng, xuất báo giá PDF và gửi trực tiếp qua email.",
        ),
        (
            "Odoo Invoicing",
            "Quản lý hóa đơn bán hàng phát sinh sau khi xác nhận đơn hàng, theo dõi trạng thái thanh toán chuẩn từ khách hàng mà không phát sinh nghiệp vụ thu tiền tạm ứng phức tạp.",
        ),
        (
            "Odoo Contacts",
            "Lưu trữ tập trung danh bạ khách hàng và đối tác trên một nơi duy nhất, phân biệt rõ khách hàng cá nhân với doanh nghiệp và gắn thẻ phân loại nhóm khách sỉ, khách VIP hay khách lẻ.",
        ),
        (
            "Odoo Employees",
            "Quản lý cơ cấu nhân sự theo từng phòng ban, gắn kết hồ sơ nhân viên với tài khoản đăng nhập hệ thống và hỗ trợ phân tách quyền truy cập dữ liệu theo đúng nhiệm vụ.",
        ),
    ]
    for mod_name, mod_desc in modules_used:
        add_bullet(doc, dash_id, mod_name, space_after=2)
        add_body(doc, mod_desc, space_after=5)

    add_h3(doc, "1.4.2. Ưu điểm của Odoo")
    pros = [
        ("Kho ứng dụng đa dạng và liên kết chặt chẽ: ", "Nhiều phân hệ dùng chung một cơ sở dữ liệu nên dữ liệu đi liền mạch từ Leads sang Báo giá và Hóa đơn, giảm nhập liệu lặp."),
        ("Dễ mở rộng và tích hợp: ", "Mã nguồn mở Python cho phép viết thêm module mới và kết nối với WordPress hay công cụ ngoài qua API và Webhook."),
        ("Chi phí bản quyền linh hoạt: ", "Phiên bản Community miễn phí khi tự triển khai trên máy chủ riêng, phù hợp với cửa hàng quy mô vừa và nhỏ."),
        ("Cập nhật liên tục và hỗ trợ song ngữ: ", "Giao diện gọn gàng, hỗ trợ tiếng Việt và tiếng Anh, được cộng đồng cập nhật phiên bản mới hằng năm."),
    ]
    for lead, desc in pros:
        add_bullet(doc, dash_id, [(lead, False, False), (desc, False, False)])

    add_h3(doc, "1.4.3. Nhược điểm của Odoo")
    cons = [
        ("Đòi hỏi kiến thức kỹ thuật khi tự cài đặt: ", "Việc tự vận hành bản Community cần người nắm về Docker, cơ sở dữ liệu và sao lưu máy chủ."),
        ("Giới hạn tính năng nâng cao ở bản miễn phí: ", "Một số tiện ích như Odoo Studio hay báo cáo kế toán mở rộng chỉ có ở bản Enterprise trả phí."),
        ("Tự chịu trách nhiệm bảo trì và bảo mật: ", "Doanh nghiệp tự quản lý máy chủ phải tự thiết lập chứng chỉ HTTPS, phân quyền và cập nhật bản vá lỗi."),
        ("Cần kiểm tra tương thích khi nâng cấp lớn: ", "Các thay đổi ở giao diện hoặc API giữa các phiên bản đòi hỏi rà soát lại module viết riêng trước khi nâng cấp."),
    ]
    for lead, desc in cons:
        add_bullet(doc, dash_id, [(lead, False, False), (desc, False, False)])
