# -*- coding: utf-8 -*-
"""
CHƯƠNG 2. CÀI ĐẶT VÀ CẤU HÌNH ODOO (Tiêu chí A4.2.1 & A4.2.2)
Bám sát 1-1 cấu trúc mục lục Report-Nhom3.docx (2.1 -> 2.10):
- Đầy đủ ảnh chụp thao tác từng bước (35 ảnh từ output_baocao/screenshots/chuong2/).
- Bỏ hoàn toàn các bảng dữ liệu kiểm kê rườm rà (chỉ giữ 1 bảng 2 cột mô tả 5 Stages ở 2.8.2 giống Nhóm 3).
- Văn phong /humanizer mộc mạc, tự nhiên, dùng '->' cho đường dẫn, không lạm dụng bôi đậm hay gạch nối.
"""

from docx.enum.text import WD_ALIGN_PARAGRAPH

from report_core import (
    BASE_DIR,
    add_body,
    add_bullet,
    add_chapter_h1,
    add_code_block,
    add_figure_with_caption,
    add_h2,
    add_h3,
    add_h4,
    add_minimal_table,
)

OUT_DIR = BASE_DIR / "output_baocao"
SHOT_DIR = OUT_DIR / "screenshots" / "chuong2"
COMPOSE_FILE = BASE_DIR / "docker-compose.yml"


def _fig(doc, fname, fig_num, title, width_cm=15.0):
    img_bytes = (SHOT_DIR / fname).read_bytes()
    add_figure_with_caption(doc, img_bytes, chapter_num=2, fig_num=fig_num, title=title, width_cm=width_cm)


def _add_pros_cons(doc, bullet_id, dash_id, pros, cons):
    add_bullet(doc, bullet_id, "Ưu điểm", space_after=2)
    for item in pros:
        add_bullet(doc, dash_id, item, space_after=3)
    add_bullet(doc, bullet_id, "Nhược điểm", space_after=2)
    for item in cons:
        add_bullet(doc, dash_id, item, space_after=3)


def build_ch2_setup(doc, ctx):
    """Xây dựng toàn bộ CHƯƠNG 2. CÀI ĐẶT VÀ CẤU HÌNH ODOO (2.1 -> 2.10)."""
    dash_id = ctx["dash_num_id"]
    bullet_id = ctx["bullet_num_id"]

    add_chapter_h1(doc, "CHƯƠNG 2. CÀI ĐẶT VÀ CẤU HÌNH ODOO", is_first_in_section=False)

    # --------------------------------------------------------------------------
    # 2.1. HÌNH THỨC TRIỂN KHAI ODOO
    # --------------------------------------------------------------------------
    add_h2(doc, "2.1. Hình thức triển khai Odoo")

    add_h3(doc, "2.1.1. Odoo Online (SaaS)")
    add_body(
        doc,
        "Dịch vụ SaaS (Software-as-a-Service) do Odoo trực tiếp vận hành trên hạ tầng đám mây, truy cập qua trình duyệt mà không cần cài đặt. Gói One App Free miễn phí cho một ứng dụng đầu tiên, nhưng khi sử dụng từ ứng dụng thứ hai trở đi phải trả phí hằng tháng theo số người dùng và số phân hệ.",
    )
    _add_pros_cons(
        doc,
        bullet_id,
        dash_id,
        pros=[
            "Không cần quản lý máy chủ vì Odoo đảm nhận phần lưu trữ, bảo trì, sao lưu và nâng cấp phiên bản.",
            "Đăng ký và khởi tạo nhanh qua trình duyệt, không đòi hỏi kỹ năng quản trị hệ thống.",
            "Phù hợp với mô hình nhỏ hoặc thử nghiệm một nghiệp vụ đơn lẻ qua gói miễn phí một ứng dụng.",
        ],
        cons=[
            "Chỉ cho phép chỉnh sửa giao diện qua Odoo Studio, không cài được module Python viết riêng.",
            "Chi phí bản quyền tăng nhanh khi doanh nghiệp sử dụng nhiều phân hệ và nhiều tài khoản.",
            "Không truy cập trực tiếp được vào cơ sở dữ liệu PostgreSQL để tích hợp sâu hoặc đọc dữ liệu ngoài.",
        ],
    )

    add_h3(doc, "2.1.2. Odoo.sh (PaaS)")
    add_body(
        doc,
        "Odoo.sh kết hợp nền tảng quản lý đám mây của Odoo với GitHub để đội ngũ phát triển kiểm thử và triển khai module tùy biến trên môi trường riêng.",
    )
    _add_pros_cons(
        doc,
        bullet_id,
        dash_id,
        pros=[
            "Cung cấp môi trường tách biệt cho từng doanh nghiệp trên hạ tầng đám mây.",
            "Cho phép cài đặt module viết riêng, tích hợp GitHub staging và xem log thời gian thực.",
            "Không giới hạn số ứng dụng và thuận tiện mở rộng tài nguyên khi lượng truy cập tăng.",
        ],
        cons=[
            "Bắt buộc mua bản quyền Odoo Enterprise và trả thêm phí thuê hạ tầng Odoo.sh.",
            "Hạn chế quyền can thiệp trực tiếp vào hệ điều hành và cơ sở dữ liệu ở mức thấp.",
            "Module tùy biến có thể phát sinh lỗi khi Odoo cập nhật định kỳ phiên bản mới.",
        ],
    )

    add_h3(doc, "2.1.3. Odoo on-premises – Lựa chọn cho đồ án")
    add_body(
        doc,
        "Hình thức on-premises cài đặt Odoo trên máy chủ do nhóm tự quản lý, cho phép sử dụng miễn phí bản Odoo 18 Community mã nguồn mở để chủ động cấu hình, kết nối Webhook và lập trình module mở rộng.",
    )
    _add_pros_cons(
        doc,
        bullet_id,
        dash_id,
        pros=[
            "Toàn quyền kiểm soát mã nguồn, cơ sở dữ liệu PostgreSQL 16 (crm_thanhhang) và thư mục ./addons.",
            "Chi phí bản quyền phần mềm bằng 0 đồng và không giới hạn số lượng người dùng hay phân hệ.",
            "Chủ động kết nối tên miền HTTPS riêng qua Cloudflare Tunnel để nhận Webhook và gọi API.",
            "Dễ dàng sao lưu cơ sở dữ liệu định kỳ hoặc di chuyển sang máy chủ khác khi cần.",
        ],
        cons=[
            "Đòi hỏi thành viên nắm kiến thức về Docker, PostgreSQL và cấu hình mạng.",
            "Tự chịu trách nhiệm cập nhật bản vá bảo mật và xử lý sự cố vận hành máy chủ.",
        ],
    )

    # --------------------------------------------------------------------------
    # 2.2. CÀI ĐẶT ODOO ON-PREMISES
    # --------------------------------------------------------------------------
    add_h2(doc, "2.2. Cài đặt Odoo on-premises")

    add_h3(doc, "2.2.1. Tổng quan")
    add_h4(doc, "2.2.1.1. Docker là gì?")
    add_body(
        doc,
        "Docker là nền tảng đóng gói, phân phối và chạy ứng dụng một cách nhất quán bằng cách đặt mã nguồn cùng môi trường phụ thuộc vào các gói container tiêu chuẩn.",
    )

    add_h4(doc, "2.2.1.2. Container là gì?")
    add_body(
        doc,
        "Container là gói phần mềm gọn nhẹ chứa đầy đủ thành phần cần thiết để chạy một ứng dụng như mã chương trình, thư viện và cấu hình, giúp ứng dụng hoạt động giống nhau trên mọi máy tính.",
    )

    add_h4(doc, "2.2.1.3. PostgreSQL là gì?")
    add_body(
        doc,
        "PostgreSQL là hệ quản trị cơ sở dữ liệu quan hệ đối tượng (ORDBMS) mã nguồn mở miễn phí, lưu trữ toàn bộ dữ liệu bảng SQL và cấu trúc JSON của Odoo như danh bạ, sản phẩm, cơ hội và đơn hàng.",
    )

    add_h3(doc, "2.2.2. Cài đặt Odoo Community bằng Docker")
    add_body(doc, [
        ("Bước 1: ", True, False),
        "Truy cập trang chủ Docker Desktop tại https://www.docker.com/products/docker-desktop/ và tải bản cài đặt phù hợp với hệ điều hành Windows (Hình 2.1).",
    ])
    _fig(doc, "s01_docker_homepage.png", 1, "Trang chủ tải Docker Desktop")

    add_body(doc, [
        ("Bước 2: ", True, False),
        "Mở Docker Desktop để khởi chạy Docker Engine cục bộ và kiểm tra thông tin image chính thức của Odoo trên Docker Hub (Hình 2.2).",
    ])
    _fig(doc, "s02_docker_desktop_ui.png", 2, "Trang thông tin Docker image chính thức của Odoo (phiên bản 18.0)")

    add_body(doc, [
        ("Bước 3: ", True, False),
        "Mở Command Prompt trên máy, kiểm tra image odoo:18.0 và postgres:16 rồi khởi tạo hai container qua lệnh Docker Compose (Hình 2.3):",
    ])
    _fig(doc, "s03_win_run_cmd.png", 3, "Chạy lệnh khởi tạo container Odoo 18 và PostgreSQL 16 trên Command Prompt")

    add_body(doc, [
        ("Bước 4: ", True, False),
        "Truy cập giao diện khởi tạo cơ sở dữ liệu lần đầu trên trình duyệt tại đường dẫn /web/database/manager và chọn Create Database để tạo cơ sở dữ liệu crm_thanhhang (Hình 2.4).",
    ])
    _fig(doc, "s04_odoo_db_setup.png", 4, "Giao diện khởi tạo cơ sở dữ liệu lần đầu của Odoo 18")

    add_h3(doc, "2.2.3. Triển khai Odoo Community trên tên miền riêng của doanh nghiệp")
    add_h4(doc, "2.2.3.1. Cloudflare là gì?")
    add_body(
        doc,
        "Cloudflare là dịch vụ DNS và mạng phân phối nội dung hỗ trợ phân giải tên miền, bảo vệ lưu lượng truy cập và cung cấp lớp mã hóa HTTPS cho hệ thống web.",
    )

    add_h4(doc, "2.2.3.2. Cloudflare Tunnel và chứng chỉ SSL là gì?")
    add_body(
        doc,
        "SSL là chứng chỉ số giúp mã hóa dữ liệu truyền giữa trình duyệt và máy chủ theo giao thức HTTPS. Trong đồ án này, dịch vụ Cloudflare Named Tunnel (Cloudflared) tạo kết nối bảo mật từ cổng nội bộ 8069 ra tên miền https://odoo.tramhuongthanhhang.me mà không cần mở cổng router hay cấu hình Nginx và Certbot rời.",
    )

    add_h4(doc, "2.2.3.3. Triển khai tên miền riêng và SSL trên hệ thống Odoo")
    add_body(
        doc,
        "Hệ thống bật chế độ chạy sau proxy ngược (proxy_mode) và cố định tham số web.base.url về địa chỉ HTTPS nhằm giữ đúng liên kết khi gửi email và nhận Webhook.",
    )
    compose_txt = COMPOSE_FILE.read_text(encoding="utf-8")
    add_code_block(doc, compose_txt, title="Tệp docker-compose.yml triển khai các container:")

    add_body(doc, [
        ("Bước 1: ", True, False),
        "Chạy lệnh docker compose up -d, kiểm tra trạng thái dịch vụ Cloudflared đang hoạt động và xác nhận endpoint JSON-RPC phản hồi phiên bản Odoo 18.0 (Hình 2.5).",
    ])
    _fig(doc, "01_docker_tunnel_status.png", 5, "Kết quả kiểm tra container Docker, dịch vụ Cloudflared và phản hồi JSON-RPC")

    add_body(doc, [
        ("Bước 2: ", True, False),
        "Truy cập https://odoo.tramhuongthanhhang.me trên Chrome, bấm vào biểu tượng ổ khóa thanh địa chỉ kiểm tra chứng chỉ SSL hợp lệ (Hình 2.6) và mở trang thông tin công ty trên giao diện HTTPS (Hình 2.7).",
    ])
    _fig(doc, "02_ssl_connection_secure.png", 6, "Chứng chỉ SSL hợp lệ trên tên miền https://odoo.tramhuongthanhhang.me")
    _fig(doc, "03_https_company_overview.png", 7, "Giao diện hồ sơ doanh nghiệp trên hệ thống Odoo 18 HTTPS")

    # --------------------------------------------------------------------------
    # 2.3. ĐƠN VỊ TIỀN TỆ, NGÔN NGỮ
    # --------------------------------------------------------------------------
    add_h2(doc, "2.3. Đơn vị tiền tệ, ngôn ngữ")

    add_h3(doc, "2.3.1. Đơn vị tiền tệ")
    add_body(
        doc,
        "Khi khởi tạo cơ sở dữ liệu với quốc gia Việt Nam, Odoo cấu hình sẵn đồng VND. Để kiểm tra hoặc đổi đơn vị tiền tệ mặc định, thực hiện các bước sau:",
    )
    add_body(doc, [
        ("Bước 1: ", True, False),
        "Vào Settings -> Users & Companies -> Companies để mở danh sách doanh nghiệp (Hình 2.8).",
    ])
    _fig(doc, "s08_companies_list.png", 8, "Giao diện chọn doanh nghiệp trong mục Companies")

    add_body(doc, [
        ("Bước 2: ", True, False),
        "Chọn hồ sơ Trầm Hương Thanh Hằng, tại mục Currency chọn đơn vị tiền tệ VND (Hình 2.9).",
    ])
    _fig(doc, "s09_company_currency_dropdown.png", 9, "Giao diện chọn đơn vị tiền tệ VND cho doanh nghiệp")

    add_h3(doc, "2.3.2. Cài đặt ngôn ngữ")
    add_body(doc, "Để kích hoạt gói tiếng Việt và đồng bộ múi giờ Việt Nam cho giao diện Odoo:")
    add_body(doc, [
        ("Bước 1: ", True, False),
        "Vào Settings -> General Settings -> Developer Tools, chọn Activate the developer mode (Hình 2.10).",
    ])
    _fig(doc, "s10_activate_dev_mode.png", 10, "Giao diện kích hoạt chế độ Developer Mode")

    add_body(doc, [
        ("Bước 2: ", True, False),
        "Vào Settings -> Translations -> Languages, kích hoạt ngôn ngữ Vietnamese / Tiếng Việt song song với English (US) để chuyển đổi linh hoạt khi thao tác (Hình 2.11). Đồng thời vào thẻ Preferences của từng tài khoản chọn múi giờ Asia/Ho_Chi_Minh (Hình 2.12).",
    ])
    _fig(doc, "06_languages_vi_en.png", 11, "Danh sách ngôn ngữ English (US) và Vietnamese / Tiếng Việt đã kích hoạt")
    _fig(doc, "05_timezone_asia_hcm.png", 12, "Thiết lập múi giờ Asia/Ho_Chi_Minh trên thẻ Preferences")

    # --------------------------------------------------------------------------
    # 2.4. NGƯỜI DÙNG, PHÒNG BAN VÀ PHÂN QUYỀN
    # --------------------------------------------------------------------------
    add_h2(doc, "2.4. Người dùng, phòng ban và phân quyền")

    add_h3(doc, "2.4.1. Người dùng")
    add_body(doc, "Để tạo tài khoản người dùng mới, vào Settings -> Users & Companies -> Users và chọn New (Hình 2.13).")
    _fig(doc, "s12_user_new_form.png", 13, "Giao diện thêm người dùng mới")

    add_body(doc, "Sau khi lưu đủ 4 tài khoản thành viên nhóm, danh sách người dùng ở trạng thái Confirmed hiển thị như Hình 2.14.")
    _fig(doc, "07_users_list_4_members.png", 14, "Danh sách 4 tài khoản thành viên nội bộ trên Odoo 18")

    add_body(doc, "Quản trị viên bấm nút Create Employee trên hồ sơ người dùng để tạo nhân viên liên kết một với một vào phân hệ Employees (Hình 2.15).")
    _fig(doc, "s14_user_employee_link.png", 15, "Liên kết tài khoản người dùng với hồ sơ nhân viên (Employee)")

    add_h3(doc, "2.4.2. Phòng ban")
    add_body(doc, "Hệ thống khai báo đầy đủ cơ cấu phòng ban của cửa hàng như Hình 2.16.")
    _fig(doc, "08_departments_kanban.png", 16, "Sơ đồ các phòng ban trên phân hệ Employees")

    add_body(doc, "Để thêm phòng ban mới, vào Employees -> Departments -> New, điền tên bộ phận, phòng ban cấp trên và người quản lý (Hình 2.17).")
    _fig(doc, "s16_department_new_form.png", 17, "Giao diện tạo phòng ban mới")

    add_body(doc, "Để gán nhân viên vào phòng ban, mở hồ sơ nhân viên trong Employees và chọn phòng ban tương ứng tại trường Department (Hình 2.18).")
    _fig(doc, "s17_employee_assign_dept.png", 18, "Giao diện chọn phòng ban cho nhân viên")

    add_h3(doc, "2.4.3. Phân quyền")
    add_body(doc, "Để phân quyền truy cập, vào Settings -> Users & Companies -> Users và mở hồ sơ người dùng cần thiết lập:")
    add_bullet(doc, dash_id, "Mỗi phân hệ có các cấp quyền phù hợp với vai trò vận hành (như Administrator cho quản trị viên, User: All Documents cho nhân viên kinh doanh và Marketing, hoặc Billing cho nhân sự phụ trách hóa đơn), tránh cấp dư quyền Settings hay Employees (Hình 2.19).")
    _fig(doc, "09_user_rbac_least_privilege.png", 19, "Giao diện phân quyền người dùng theo nguyên tắc quyền tối thiểu")

    add_bullet(doc, dash_id, "Khi bật Developer Mode và vào Settings -> Users & Companies -> Groups, quản trị viên xem được các nhóm quyền chi tiết cùng danh sách Access Rights và Record Rules theo từng model (Hình 2.20).")
    _fig(doc, "10_groups_record_rules.png", 20, "Giao diện kiểm tra Groups và Record Rules")

    # --------------------------------------------------------------------------
    # 2.5. THAY ĐỔI AVATAR
    # --------------------------------------------------------------------------
    add_h2(doc, "2.5. Thay đổi avatar")
    add_body(
        doc,
        "Để đổi ảnh đại diện tài khoản, bấm vào biểu tượng người dùng ở góc trên bên phải, mở mục My Profile / Preferences, rê chuột lên khung ảnh đại diện để chọn biểu tượng chỉnh sửa và tải ảnh lên (Hình 2.21).",
    )
    _fig(doc, "11_admin_my_profile_avatar_tz.png", 21, "Giao diện cập nhật Avatar và thông tin cá nhân trong Preferences")

    # --------------------------------------------------------------------------
    # 2.6. CẤU HÌNH GỬI MAIL
    # --------------------------------------------------------------------------
    add_h2(doc, "2.6. Cấu hình gửi mail")
    add_body(
        doc,
        "Cửa hàng sử dụng Gmail kết hợp giao thức SMTP bảo mật SSL/TLS để gửi báo giá PDF và thông báo tự động từ Odoo CRM.",
    )

    add_h3(doc, "2.6.1. Tạo mật khẩu ứng dụng Google (App Password)")
    add_body(
        doc,
        "Truy cập phần quản lý tài khoản Google, bật xác minh 2 bước (2-Step Verification) rồi tạo một App Password 16 ký tự dùng riêng cho kết nối SMTP của Odoo (Hình 2.22).",
    )
    _fig(doc, "s21_google_app_password_guide.png", 22, "Hướng dẫn thiết lập mật khẩu ứng dụng (App Password) trên tài khoản Google")

    add_h3(doc, "2.6.2. Tích hợp vào Odoo")
    add_body(doc, [
        ("Bước 1: ", True, False),
        "Vào Settings -> General Settings -> Emails, tích chọn Use Custom Email Servers để mở cấu hình máy chủ gửi thư riêng (Hình 2.23).",
    ])
    _fig(doc, "s22_odoo_custom_email_servers.png", 23, "Giao diện kích hoạt Use Custom Email Servers trong Settings")

    add_body(doc, [
        ("Bước 2: ", True, False),
        "Vào Outgoing Email Servers -> New, điền thông tin máy chủ Gmail SMTP với các trường (Hình 2.24):",
    ])
    for k, v in [
        ("Name: ", "Tên cấu hình máy chủ thư đi (Gmail SMTP - Trầm Hương Thanh Hằng)."),
        ("Connection Encryption: ", "SSL/TLS."),
        ("SMTP Server & Port: ", "smtp.gmail.com, cổng 465."),
        ("Username & Password: ", "Email tài khoản và App Password 16 ký tự (đã che bảo mật trên ảnh)."),
    ]:
        add_bullet(doc, dash_id, k + v)
    _fig(doc, "s23_outgoing_mail_server_form.png", 24, "Biểu mẫu cấu hình Outgoing Mail Server cho Gmail SMTP")

    add_body(doc, [
        ("Bước 3: ", True, False),
        "Lưu cấu hình và bấm Test Connection; hệ thống hiển thị thông báo Connection Test Successful! xác nhận kết nối thành công (Hình 2.25).",
    ])
    _fig(doc, "12_gmail_smtp_test_success.png", 25, "Kiểm thử kết nối Gmail SMTP thành công (Connection Test Successful!)")

    # --------------------------------------------------------------------------
    # 2.7. CẤU HÌNH SALES TEAM
    # --------------------------------------------------------------------------
    add_h2(doc, "2.7. Cấu hình Sales Team")
    add_body(doc, "Trong Odoo, để quản lý luồng bán hàng tách biệt theo từng nhóm phụ trách, nhóm tạo 2 đội kinh doanh trên phân hệ CRM:")
    add_body(doc, [
        ("Bước 1: ", True, False),
        "Vào CRM -> Configuration -> Sales Teams, chọn New để thêm đội bán hàng (Hình 2.26).",
    ])
    _fig(doc, "13_sales_teams_overview.png", 26, "Danh sách Sales Teams đã cấu hình trên Odoo CRM")

    add_body(doc, [
        ("Bước 2: ", True, False),
        "Điền các trường thông tin chi tiết cho từng đội (Hình 2.27):",
    ])
    for item in [
        "Sales Team: Tên đội kinh doanh (Đội Kinh Doanh Sỉ & B2B và Đội Tư Vấn Khách Lẻ & VIP).",
        "Team Leader: Trưởng nhóm phụ trách điều phối công việc.",
        "Email Alias: Địa chỉ email đại diện để nhận Lead tự động gửi về đội.",
        "Accept Emails From: Phạm vi người gửi được tiếp nhận email tạo Lead (chọn Everyone).",
        "Members: Thành viên tham gia đội (bật Multi Teams trong Settings để một nhân sự có thể thuộc nhiều đội).",
    ]:
        add_bullet(doc, dash_id, item)
    _fig(doc, "s26_sales_team_form.png", 27, "Giao diện cấu hình chi tiết một Sales Team")

    add_body(doc, "Khi cần tùy chỉnh riêng các cột giai đoạn (Stage) trong Pipeline cho từng Sales Team:")
    add_body(doc, [
        ("Bước 1: ", True, False),
        "Vào CRM -> Sales -> Teams và chọn đội cần điều chỉnh (Hình 2.28).",
    ])
    _fig(doc, "s27_crm_sales_teams_cards.png", 28, "Giao diện chọn đội trong CRM -> Sales -> Teams")

    add_body(doc, [
        ("Bước 2: ", True, False),
        "Tại giao diện Pipeline của đội, chọn biểu tượng bánh răng cạnh tên cột rồi bấm Edit để chỉnh sửa tên Stage, cờ Is Won Stage? hoặc gán giới hạn cho một Sales Team cụ thể (Hình 2.29).",
    ])
    _fig(doc, "s28_edit_stage_modal.png", 29, "Hộp thoại Edit Stage để tùy chỉnh giai đoạn Pipeline")

    # --------------------------------------------------------------------------
    # 2.8. CẤU HÌNH PIPELINE, LEADS
    # --------------------------------------------------------------------------
    add_h2(doc, "2.8. Cấu hình pipeline, leads")
    add_body(doc, "Cấu hình Pipeline giúp chuẩn hóa các bước theo dõi từ lúc khách hàng để lại thông tin đến khi chốt đơn trên CRM.")

    add_h3(doc, "2.8.1. Kích hoạt và Phân loại Leads (Khách hàng Tiềm năng)")
    add_body(doc, "Thiết lập này tách riêng danh sách đầu mối thô (Leads) để đội ngũ sàng lọc trước khi chuyển thành Cơ hội (Opportunities).")
    add_body(doc, [
        ("Bước 1: ", True, False),
        "Vào CRM -> Configuration -> Settings.",
    ])
    add_body(doc, [
        ("Bước 2: ", True, False),
        "Tích chọn mục Leads (và Multi Teams) rồi lưu lại (Hình 2.30).",
    ])
    _fig(doc, "14_crm_settings_leads_enabled.png", 30, "Giao diện bật tùy chọn Leads trong CRM Settings")

    add_body(doc, [
        ("Mục đích: ", True, False),
        "Sau khi bật Leads, thanh menu CRM xuất hiện mục Leads riêng (Hình 2.31) để bộ phận tiếp nhận làm sạch dữ liệu rồi mới chuyển những khách có nhu cầu thực sang Pipeline tư vấn chuyên sâu.",
    ])
    _fig(doc, "s30_crm_leads_menu.png", 31, "Giao diện danh sách Leads sau khi kích hoạt")

    add_h3(doc, "2.8.2. Định nghĩa các Giai đoạn (Stages) trong Pipeline")
    add_body(doc, "Đường dẫn thiết lập: vào CRM -> Configuration -> Stages (Hình 2.32), nhấn New để tạo 5 giai đoạn theo trình tự tư vấn của cửa hàng:")
    _fig(doc, "15_pipeline_5_stages.png", 32, "Danh sách 5 giai đoạn Pipeline trên Odoo 18 CRM")

    add_minimal_table(
        doc,
        caption="Bảng 2.1. Mô tả 5 giai đoạn trong Pipeline CRM của Trầm Hương Thanh Hằng",
        headers=["Tên Giai đoạn (Stage Name)", "Mô tả Tương ứng với Nghiệp vụ"],
        rows=[
            ["Mới tiếp nhận", "Tiếp nhận thông tin đầu mối từ Website, Facebook, Zalo hoặc trực tiếp tại cửa hàng."],
            ["Đang tư vấn", "Liên hệ tìm hiểu nhu cầu (mua dùng, biếu tặng hay nhập sỉ), gợi ý dòng trầm và mức giá phù hợp."],
            ["Đã gửi báo giá", "Lập báo giá (Quotation) trên Odoo Sales kèm mức giá mô phỏng và gửi file PDF qua email cho khách."],
            ["Thương lượng", "Trao đổi lại về số lượng, mức chiết khấu sỉ hoặc phương án quà tặng đi kèm."],
            ["Chốt đơn", "Khách đồng ý mua hàng, đánh dấu giai đoạn thắng (Is Won Stage) để chuyển sang xác nhận đơn bán hàng và lập hóa đơn."],
        ],
        col_widths_dxa=[2800, 6271],
        col_aligns=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.JUSTIFY],
        font_size=11.0,
    )

    add_body(doc, "Bảng Kanban Pipeline hoàn chỉnh với 5 cột giai đoạn hiển thị như Hình 2.33.")
    _fig(doc, "20_crm_pipeline_kanban_5_cols.png", 33, "Giao diện Pipeline 5 giai đoạn sau khi cấu hình")

    add_body(doc, "Cách ghi nhận kết quả ở cuối Pipeline:")
    add_bullet(doc, bullet_id, "Trạng thái Thắng (Won): Đánh dấu tùy chọn Is Won Stage trên cột Chốt đơn hoặc bấm nút Won để hệ thống ghi nhận cơ hội thành công.")
    add_bullet(doc, bullet_id, "Trạng thái Thất bại (Lost): Bấm nút Lost trên hồ sơ cơ hội để đóng hồ sơ và bắt buộc chọn nguyên nhân mất đơn.")

    # --------------------------------------------------------------------------
    # 2.9. CẤU HÌNH NGUYÊN NHÂN THẤT BẠI
    # --------------------------------------------------------------------------
    add_h2(doc, "2.9. Cấu hình nguyên nhân thất bại")
    add_body(
        doc,
        "Để cấu hình danh mục nguyên nhân thất bại, vào CRM -> Configuration -> Lost Reasons và nhấn New để thêm các lý do tiếng Việt như Giá cao / Vượt ngân sách, Không đủ số lượng hàng sỉ / Thời gian giao lâu, hoặc Khách chọn đối thủ (Hình 2.34).",
    )
    _fig(doc, "16_lost_reasons_list.png", 34, "Giao diện danh sách Lost Reasons trên Odoo CRM")

    # --------------------------------------------------------------------------
    # 2.10. THAY ĐỔI LAYOUT CỦA TÀI LIỆU
    # --------------------------------------------------------------------------
    add_h2(doc, "2.10. Thay đổi layout của tài liệu")
    add_body(
        doc,
        "Để chỉnh sửa mẫu in chung cho báo giá và hóa đơn, vào Settings -> General Settings -> Business Documents -> Configure Document Layout và cập nhật các thông tin (Hình 2.35):",
    )
    for item in [
        "Layout: Kiểu trình bày tài liệu (chọn mẫu Bold).",
        "Background: Màu nền trang in (giữ nền trắng sạch).",
        "Text: Phông chữ hiển thị hỗ trợ tiếng Việt.",
        "Logo: Logo nhận diện của Trầm Hương Thanh Hằng.",
        "Colors: Bộ màu chủ đạo đồng bộ với nhận diện cửa hàng.",
        "Address: Địa chỉ liên hệ hiển thị ở phần đầu trang.",
        "Tagline: Khẩu hiệu ngắn dưới tên doanh nghiệp.",
        "Footer: Thông tin hotline, email và mã số thuế ở chân trang.",
        "Paper format: Khổ giấy in chuẩn A4.",
    ]:
        add_bullet(doc, dash_id, item)
    _fig(doc, "17_document_layout_bold.png", 35, "Giao diện Configure Document Layout áp dụng cho báo giá và hóa đơn")
