# -*- coding: utf-8 -*-
"""
CHƯƠNG 4. BÁO CÁO (Tiêu chí A4.6)
Bám sát đúng cấu trúc 4.1 -> 4.4 của Report-Nhom3.docx, bỏ toàn bộ bảng số liệu rườm rà,
nhưng giữ đầy đủ ảnh chụp biểu đồ thật trên Odoo 18 CRM & Sales để minh họa trực quan.
"""

from report_core import (
    BASE_DIR,
    add_body,
    add_bullet,
    add_chapter_h1,
    add_figure_with_caption,
    add_h2,
)

OUT_DIR = BASE_DIR / "output_baocao"
SHOT_DIR = OUT_DIR / "screenshots" / "chuong4"


def _fig(doc, fname, fig_num, title, width_cm=15.0):
    img_bytes = (SHOT_DIR / fname).read_bytes()
    add_figure_with_caption(doc, img_bytes, chapter_num=4, fig_num=fig_num, title=title, width_cm=width_cm)


def build_ch4_reporting(doc, ctx):
    """Xây dựng CHƯƠNG 4. BÁO CÁO gọn nhẹ theo cấu trúc 4.1 -> 4.4 của Report-Nhom3.docx."""
    dash_id = ctx["dash_num_id"]

    add_chapter_h1(doc, "CHƯƠNG 4. BÁO CÁO", is_first_in_section=False)

    add_body(
        doc,
        "Odoo 18 cung cấp sẵn các mẫu báo cáo trực quan trong CRM -> Reporting -> Pipeline và Sales -> Reporting -> Sales dưới dạng biểu đồ cột, biểu đồ đường, biểu đồ tròn và bảng Pivot. Nhóm sử dụng các chiều phân tích sau để theo dõi tình hình bán hàng:",
    )

    # --------------------------------------------------------------------------
    # 4.1. BÁO CÁO THEO SALES TEAM
    # --------------------------------------------------------------------------
    add_h2(doc, "4.1. Báo cáo theo Sales Team")
    add_body(doc, "Báo cáo theo Sales Team giúp quản lý so sánh hiệu suất giữa Đội Kinh Doanh Sỉ & B2B và Đội Tư Vấn Khách Lẻ & VIP qua các chỉ số:")
    for item in [
        "Số lượng cơ hội tiếp nhận ở từng giai đoạn của Pipeline.",
        "Doanh thu kỳ vọng (Expected Revenue) và tỷ trọng đóng góp của mỗi đội.",
        "Số lượng cơ hội chuyển thành thắng (Won) và giá trị báo giá trên phân hệ Sales.",
        "Phân bổ cơ hội theo từng nhân viên phụ trách thông qua bảng xoay chiều Pivot.",
    ]:
        add_bullet(doc, dash_id, item)

    _fig(doc, "01_crm_bar_stage_team.png", 1, "Biểu đồ cột phân tích doanh thu kỳ vọng theo Giai đoạn và Sales Team")
    _fig(doc, "02_crm_pie_sales_team.png", 2, "Biểu đồ tròn tỷ trọng doanh thu kỳ vọng giữa hai Đội Kinh doanh")
    _fig(doc, "06_crm_pivot_team_stage.png", 3, "Bảng Pivot phân bổ cơ hội theo Đội Kinh doanh, nhân viên và giai đoạn")
    _fig(doc, "07_sales_bar_team_status.png", 4, "Biểu đồ cột giá trị Báo giá và Đơn bán hàng theo Sales Team và trạng thái")

    add_body(
        doc,
        "Từ các biểu đồ trên có thể thấy Đội Kinh Doanh Sỉ & B2B đóng góp phần lớn giá trị kỳ vọng và doanh số đơn hàng nhờ các đơn quà tặng doanh nghiệp và đại lý, trong khi Đội Tư Vấn Khách Lẻ & VIP giữ số lượng giao dịch đều đặn hơn.",
    )

    # --------------------------------------------------------------------------
    # 4.2. BÁO CÁO THEO THÁNG
    # --------------------------------------------------------------------------
    add_h2(doc, "4.2. Báo cáo theo tháng")
    add_body(doc, "Báo cáo theo tháng trên màn hình Line Chart (nhóm theo Expected Closing: Month) hỗ trợ cửa hàng theo dõi biến động kinh doanh theo thời gian:")
    for item in [
        "Doanh thu kỳ vọng dự kiến chốt qua từng tháng.",
        "Nhận diện mùa cao điểm mua quà biếu trầm hương dịp cuối năm (tháng 11 và tháng 12).",
        "Theo dõi tiến độ chuyển đổi đơn hàng để điều phối nguồn lực tư vấn kịp thời.",
    ]:
        add_bullet(doc, dash_id, item)

    _fig(doc, "03_crm_line_expected_closing_month.png", 5, "Biểu đồ đường biến động doanh thu kỳ vọng theo Tháng dự kiến chốt")

    # --------------------------------------------------------------------------
    # 4.3. BÁO CÁO THEO KÊNH MARKETING (WEBSITE, FACEBOOK, ZALO, TIKTOK…)
    # --------------------------------------------------------------------------
    add_h2(doc, "4.3. Báo cáo theo kênh Marketing (Website, Facebook, Zalo, TikTok…)")
    add_body(
        doc,
        "Khi chọn biểu đồ cột và nhóm theo trường Source (UTM), hệ thống thống kê giá trị cơ hội mang về từ Email Marketing, Facebook Ads, Google Search, Website Form và các kênh nhắn tin. Nhờ đó cửa hàng biết được kênh nào mang lại nhiều khách hàng tiềm năng chất lượng và phát hiện các hồ sơ nhập tay còn thiếu nguồn UTM để gắn nhãn tự động qua Form website ở phần tiếp theo.",
    )
    _fig(doc, "04_crm_bar_utm_source.png", 6, "Biểu đồ cột phân tích doanh thu kỳ vọng theo Nguồn kênh UTM")

    # --------------------------------------------------------------------------
    # 4.4. BÁO CÁO THEO LÝ DO THẤT BẠI
    # --------------------------------------------------------------------------
    add_h2(doc, "4.4. Báo cáo theo lý do thất bại")
    add_body(doc, "Lọc các cơ hội thất bại (Lost) và nhóm theo Lost Reason ở dạng Pie Chart cho thấy tỷ lệ các nguyên nhân mất khách trên thực tế:")
    for item in [
        "Giá cao hoặc vượt ngân sách dự kiến của khách hàng.",
        "Chưa đủ số lượng hàng sỉ hoặc thời gian giao chưa đáp ứng kịp tiến độ.",
        "Khách hàng lựa chọn sản phẩm từ đối thủ cạnh tranh.",
    ]:
        add_bullet(doc, dash_id, item)

    _fig(doc, "05_crm_pie_lost_reasons.png", 7, "Biểu đồ tròn phân tích tỷ lệ các Nguyên nhân thất bại (Lost Reasons)")

    add_body(
        doc,
        "Dựa trên số liệu lý do thất bại, đội ngũ kinh doanh điều chỉnh chính sách chiết khấu linh hoạt cho khách sỉ và lưu lại nhóm khách chưa chốt để chăm sóc lại khi có chương trình ưu đãi mới.",
    )
