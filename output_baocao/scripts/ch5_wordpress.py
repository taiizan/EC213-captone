# -*- coding: utf-8 -*-
"""
CHƯƠNG 5. TÍCH HỢP WORDPRESS VÀ WOOCOMMERCE (Tiêu chí A4.8)
Văn phong mộc mạc, ngắn gọn, dễ hiểu theo mẫu Nhóm 3 kết hợp /humanizer:
- Tổng quát, trực diện, không nhồi mã kỹ thuật / mã ID nội bộ, không gạch nối dài.
- Giữ đủ cấu trúc 5.1 -> 5.5 (gồm 5.2.1, 5.2.2, 5.2.3) và 16 ảnh minh chứng thật.
- Bỏ Bảng 5.1 (đối chiếu dữ liệu hệ thống).
"""

from report_core import (
    BASE_DIR,
    add_body,
    add_bullet,
    add_chapter_h1,
    add_figure_with_caption,
    add_h2,
    add_h3,
)

OUT_DIR = BASE_DIR / "output_baocao"
SHOT_DIR = OUT_DIR / "screenshots" / "chuong5"


def _fig(doc, fname, fig_num, title, width_cm=15.0):
    img_bytes = (SHOT_DIR / fname).read_bytes()
    add_figure_with_caption(
        doc,
        img_bytes,
        chapter_num=5,
        fig_num=fig_num,
        title=title,
        width_cm=width_cm,
    )


def build_ch5_wordpress_webhook(doc, ctx):
    """Xây dựng toàn bộ CHƯƠNG 5. TÍCH HỢP WORDPRESS VÀ WOOCOMMERCE (5.1 -> 5.5)."""
    dash_id = ctx["dash_num_id"]
    bullet_id = ctx["bullet_num_id"]

    add_chapter_h1(doc, "CHƯƠNG 5. TÍCH HỢP WORDPRESS VÀ WOOCOMMERCE", is_first_in_section=False)

    # --------------------------------------------------------------------------
    # 5.1. TỔNG QUAN
    # --------------------------------------------------------------------------
    add_h2(doc, "5.1. Tổng quan")
    add_body(
        doc,
        "WordPress là hệ thống quản lý nội dung mã nguồn mở phổ biến, giúp xây dựng website giới thiệu sản phẩm và quản lý bài viết dễ dàng. Khi cài thêm tiện ích WooCommerce, website có thêm đầy đủ chức năng giỏ hàng, quản lý danh mục sản phẩm và đặt hàng trực tuyến.",
    )
    add_body(
        doc,
        "Trong đồ án này, nhóm xây dựng cửa hàng trực tuyến của Trầm Hương Thanh Hằng tại địa chỉ https://shop.tramhuongthanhhang.me và kết nối hai chiều với Odoo 18 tại https://odoo.tramhuongthanhhang.me. Dữ liệu được đồng bộ theo hai luồng chính: thu thập yêu cầu tư vấn qua biểu mẫu nhúng vào trang Liên hệ và tự động chuyển đơn đặt hàng từ WooCommerce về phân hệ CRM.",
    )

    # --------------------------------------------------------------------------
    # 5.2. KHỞI TẠO WEBSITE BÁN HÀNG BẰNG WORDPRESS VÀ WOOCOMMERCE
    # --------------------------------------------------------------------------
    add_h2(doc, "5.2. Khởi tạo Website bán hàng bằng WordPress và WooCommerce")
    add_body(
        doc,
        "Để triển khai website WordPress và WooCommerce phục vụ tích hợp với Odoo, có thể chọn một trong hai cách:",
    )
    add_bullet(
        doc,
        bullet_id,
        "Thuê dịch vụ lưu trữ web (Hosting) bên ngoài và cài đặt trực tiếp trên máy chủ dùng chung.",
    )
    add_bullet(
        doc,
        bullet_id,
        "Chạy WordPress bằng Docker tách biệt trên máy chủ cục bộ rồi kết nối ra Internet qua Cloudflare Tunnel (Lựa chọn của nhóm).",
    )

    # 5.2.1
    add_h3(doc, "5.2.1. Dựng hạ tầng container Docker và thiết kế giao diện cửa hàng")
    add_body(doc, [
        ("Bước 1: ", True, False),
        "Khởi tạo cụm container WordPress và cơ sở dữ liệu MariaDB bằng Docker Compose, chạy độc lập với cụm Odoo 18 và PostgreSQL. Kiểm tra trên cửa sổ dòng lệnh để đảm bảo cả 4 container cùng dịch vụ Cloudflared đều hoạt động ổn định.",
    ])
    _fig(
        doc,
        "ch5_01_docker_wp_running.png",
        1,
        "Trạng thái 4 container Docker, dịch vụ Cloudflared và kiểm tra kết nối HTTPS",
    )

    add_body(doc, [
        ("Bước 2: ", True, False),
        "Thiết kế giao diện cửa hàng nền sáng trên Figma cho cả màn hình máy tính và điện thoại, sau đó áp dụng lên WordPress để hiển thị rõ thông tin cửa hàng, danh mục sản phẩm và khung đăng ký tư vấn.",
    ])
    _fig(
        doc,
        "ch5_02_figma_design_v3.png",
        2,
        "Giao diện cửa hàng được thiết kế trên Figma",
    )

    # 5.2.2
    add_h3(doc, "5.2.2. Kết nối tên miền riêng shop.tramhuongthanhhang.me qua Cloudflare Tunnel và cấu hình HTTPS")
    add_body(doc, [
        ("Bước 1: ", True, False),
        "Trên bảng điều khiển Cloudflare Tunnel, thêm tên miền phụ shop.tramhuongthanhhang.me trỏ về dịch vụ WordPress đang chạy cục bộ. Khi lưu, Cloudflare tự động tạo bản ghi DNS tương ứng để tên miền có thể truy cập công khai.",
    ])
    add_body(doc, [
        ("Bước 2: ", True, False),
        "Bật chế độ nhận diện giao thức HTTPS và cập nhật địa chỉ trang web trong cấu hình Docker của WordPress sang https://shop.tramhuongthanhhang.me. Cách làm này giúp website tải toàn bộ hình ảnh và giao diện qua kết nối an toàn, tránh lỗi chuyển hướng lặp lại.",
    ])
    add_body(doc, [
        ("Bước 3: ", True, False),
        "Truy cập https://shop.tramhuongthanhhang.me trên trình duyệt để kiểm tra biểu tượng ổ khóa bảo mật SSL hợp lệ và xác nhận các trang chính đều phản hồi bình thường.",
    ])
    _fig(
        doc,
        "ch5_03_wp_https_ssl_verify.png",
        3,
        "Kiểm tra chứng chỉ SSL và kết nối HTTPS tại https://shop.tramhuongthanhhang.me",
    )

    # 5.2.3
    add_h3(doc, "5.2.3. Cấu hình WooCommerce và đồng bộ đầy đủ 36 mã sản phẩm")
    add_body(doc, [
        ("Bước 1: ", True, False),
        "Đăng nhập trang quản trị WordPress (WP-Admin), vào WooCommerce -> Cài đặt để thiết lập các thông tin cơ bản cho cửa hàng:",
    ])
    for item in [
        "Loại tiền tệ: Chọn Đồng Việt Nam (VND) và đặt số chữ số thập phân bằng 0.",
        "Địa chỉ cửa hàng: Nhập địa chỉ cửa hàng tại 64 Cộng Hòa, Quận Tân Bình, TP. Hồ Chí Minh.",
        "Phương thức thanh toán: Bật hình thức trả tiền mặt khi nhận hàng (COD).",
    ]:
        add_bullet(doc, dash_id, item)
    _fig(
        doc,
        "ch5_03_woo_settings_vnd_cod.png",
        4,
        "Cấu hình đơn vị tiền tệ VND và thanh toán COD trong WooCommerce",
    )

    add_body(doc, [
        ("Bước 2: ", True, False),
        "Vào mục Sản phẩm trong WP-Admin để tạo đủ 7 nhóm hàng trầm hương và đồng bộ toàn bộ 36 mã sản phẩm kèm hình ảnh từ danh mục của cửa hàng. Vì website thực tế của Trầm Hương Thanh Hằng hiện để giá Liên hệ, toàn bộ mức giá hiển thị trên WooCommerce là giá giả định mô phỏng phục vụ đồ án.",
    ])
    _fig(
        doc,
        "ch5_04_woo_products_36sku.png",
        5,
        "Danh sách 36 sản phẩm và 7 danh mục hàng hóa trong quản trị WooCommerce",
    )
    _fig(
        doc,
        "ch5_05_wp_trangchu_v3.png",
        6,
        "Giao diện Trang chủ cửa hàng tại https://shop.tramhuongthanhhang.me/",
    )
    _fig(
        doc,
        "ch5_06_wp_sanpham_mobile.png",
        7,
        "Giao diện Trang Sản phẩm với bộ lọc 7 nhóm hàng trên máy tính và điện thoại",
    )

    # --------------------------------------------------------------------------
    # 5.3. TẠO LEAD FORM TRÊN ODOO 18 VÀ NHÚNG IFRAME VÀO WORDPRESS
    # --------------------------------------------------------------------------
    add_h2(doc, "5.3. Tạo Lead Form trên Odoo 18 và nhúng iFrame vào WordPress")
    add_body(
        doc,
        "Có hai cách phổ biến để tạo biểu mẫu thu thập khách hàng tiềm năng từ WordPress về Odoo:",
    )
    add_bullet(
        doc,
        bullet_id,
        "Tạo biểu mẫu bằng plugin trên WordPress rồi kết nối gửi dữ liệu sang Odoo.",
    )
    add_bullet(
        doc,
        bullet_id,
        "Tạo trang biểu mẫu trực tiếp trên Odoo 18 rồi nhúng khung iframe vào WordPress (Lựa chọn của nhóm).",
    )

    add_body(doc, [
        ("Bước 1: ", True, False),
        "Truy cập Odoo 18, vào mục Apps, tìm và kích hoạt module tích hợp do nhóm xây dựng.",
    ])
    _fig(
        doc,
        "ch5_07_odoo_module_installed.png",
        8,
        "Module tích hợp đã được cài đặt trên Odoo 18",
    )

    add_body(doc, [
        ("Bước 2: ", True, False),
        "Mở trang biểu mẫu tư vấn tại https://odoo.tramhuongthanhhang.me/lead-form-wp. Trang đã ẩn thanh tiêu đề và chân trang mặc định của Odoo để gọn gàng khi nhúng, gồm các thông tin cơ bản khách hàng cần điền:",
    ])
    for item in [
        "Họ và tên: Tên người cần tư vấn.",
        "Số điện thoại và Email: Thông tin liên hệ để nhân viên phản hồi.",
        "Nhóm sản phẩm quan tâm: Chọn một trong 7 nhóm hàng của cửa hàng.",
        "Nội dung cần tư vấn: Ghi chú thêm về nhu cầu hoặc ngân sách dự kiến.",
    ]:
        add_bullet(doc, dash_id, item)
    _fig(
        doc,
        "ch5_08_odoo_leadform_standalone.png",
        9,
        "Giao diện trang biểu mẫu tư vấn chạy độc lập trên Odoo 18",
    )

    add_body(doc, [
        ("Bước 3: ", True, False),
        "Gắn khung iframe chứa đường dẫn biểu mẫu vào trang Liên hệ tại https://shop.tramhuongthanhhang.me/lien-he/ và khu vực tư vấn ở cuối trang chủ. Khung nhúng tự điều chỉnh chiều cao theo nội dung để người dùng thao tác thuận tiện.",
    ])
    _fig(
        doc,
        "ch5_09_wp_lienhe_iframe.png",
        10,
        "Trang Liên hệ trên WordPress sau khi nhúng biểu mẫu tư vấn từ Odoo 18",
    )

    add_body(doc, [
        ("Bước 4: ", True, False),
        "Điền thử thông tin khách hàng trên trang Liên hệ và bấm gửi. Quay lại phân hệ CRM của Odoo 18, hệ thống đã tự động tạo một cơ hội mới kèm thông tin liên hệ và nguồn từ Website.",
    ])
    _fig(
        doc,
        "ch5_10_odoo_lead_iframe.png",
        11,
        "Cơ hội mới được tạo tự động trên Odoo 18 CRM từ biểu mẫu nhúng",
    )

    # --------------------------------------------------------------------------
    # 5.4. TÍCH HỢP WEBHOOK ĐƠN HÀNG WOOCOMMERCE VỀ ODOO 18 CRM
    # --------------------------------------------------------------------------
    add_h2(doc, "5.4. Tích hợp Webhook đơn hàng WooCommerce về Odoo 18 CRM")
    add_body(
        doc,
        "Để đưa đơn hàng đặt mua từ WooCommerce về Odoo 18, nhóm chọn cách dùng Webhook sự kiện khi có đơn hàng mới thay vì chạy tác vụ quét định kỳ. Khi khách hoàn tất đặt hàng, thông tin được đẩy sang Odoo ngay lập tức.",
    )

    add_body(doc, [
        ("Bước 1: ", True, False),
        "Bật Developer Mode trên Odoo 18, vào Settings -> Technical -> Automation -> Automation Rules, chọn New và điền các thông tin sau:",
    ])
    for item in [
        "Name: Đặt tên cho quy tắc nhận đơn hàng từ WooCommerce.",
        "Model: Chọn Lead/Opportunity để tạo cơ hội kinh doanh mới.",
        "Trigger: Chọn On webhook để hệ thống sinh đường dẫn nhận dữ liệu.",
        "Log Calls: Bật tùy chọn ghi nhật ký để kiểm tra các lần gọi Webhook.",
        "Target Record: Chọn một bản ghi mẫu để hệ thống kích hoạt quy tắc khi tạo dữ liệu mới.",
        "Actions To Do: Chọn Execute Code để xử lý dữ liệu đơn hàng gửi về.",
    ]:
        add_bullet(doc, dash_id, item)
    _fig(
        doc,
        "ch5_11_odoo_automation_rule.png",
        12,
        "Cấu hình Automation Rule nhận Webhook đơn hàng trên Odoo 18",
    )

    add_body(doc, [
        ("Bước 2: ", True, False),
        "Vào WP-Admin -> WooCommerce -> Cài đặt -> Nâng cao -> Webhooks -> Thêm webhook và điền các thông tin kết nối:",
    ])
    for item in [
        "Tên: Đặt tên gợi nhớ cho Webhook gửi sang Odoo.",
        "Trạng thái: Chọn Hoạt động (Active).",
        "Chủ đề: Chọn sự kiện Đã tạo đơn hàng (Order created).",
        "URL nhận dữ liệu: Dán đường dẫn Webhook vừa tạo từ Odoo 18.",
        "Bí mật: Nhập khóa bí mật dùng chung giữa hai hệ thống để xác thực gói tin.",
    ]:
        add_bullet(doc, dash_id, item)
    _fig(
        doc,
        "ch5_12_woo_webhook_config.png",
        13,
        "Cấu hình Webhook sự kiện tạo đơn hàng trong WooCommerce",
    )

    add_body(doc, [
        ("Bước 3: ", True, False),
        "Sau khi lưu cấu hình, WooCommerce tự động gửi gói tin kiểm tra kết nối sang Odoo. Quản trị viên có thể bấm vào mục Logs trên Automation Rule để xem lại lịch sử các gói tin đã nhận thành công.",
    ])
    _fig(
        doc,
        "ch5_13_odoo_webhook_logs.png",
        14,
        "Nhật ký Webhook Logs ghi nhận các gói tin đã nhận thành công trên Odoo 18",
    )

    # --------------------------------------------------------------------------
    # 5.5. KẾT QUẢ KIỂM THỬ TRÊN HỆ THỐNG
    # --------------------------------------------------------------------------
    add_h2(doc, "5.5. Kết quả kiểm thử trên hệ thống")
    add_body(
        doc,
        "Nhóm thử đặt mua một sản phẩm trên cửa hàng WordPress và chọn thanh toán tiền mặt khi nhận hàng (COD). Ngay sau khi xác nhận, đơn hàng xuất hiện trong mục quản lý đơn hàng của WooCommerce với đầy đủ thông tin sản phẩm, số lượng và tổng tiền.",
    )
    _fig(
        doc,
        "ch5_14_woo_order_cod_38.png",
        15,
        "Chi tiết đơn hàng COD vừa đặt trong quản trị WooCommerce",
    )

    add_body(
        doc,
        "Cùng lúc đó, Odoo 18 nhận tín hiệu Webhook và tự động tạo hồ sơ khách hàng cùng cơ hội mới trong Pipeline CRM. Toàn bộ thông tin người mua, danh sách mặt hàng, giá trị đơn hàng và địa chỉ giao nhận đều được ghi nhận đầy đủ để nhân viên kinh doanh tiếp tục theo dõi và xác nhận với khách.",
    )
    _fig(
        doc,
        "ch5_15_odoo_lead_woo_order.png",
        16,
        "Cơ hội mới được đồng bộ tự động từ đơn hàng WooCommerce sang Odoo 18 CRM",
    )
