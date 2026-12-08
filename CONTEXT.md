# CONTEXT.md — Ngữ cảnh Dự án & Rào chắn Phạm vi (Nhóm 06)

## 1. Định danh Học thuật & Nhóm Thực hiện
- **Trường / Khoa:** Trường Đại học Công nghệ Thông tin – ĐHQG TP.HCM (UIT) | Khoa Hệ thống Thông tin.
- **Môn học / Mã lớp:** Quản trị Quan hệ Khách hàng và Nhà cung cấp (CRM) – Lớp `EC213.R12`.
- **Giảng viên hướng dẫn:** `ThS. Văn Đức Sơn Hà`.
- **Nhóm thực hiện:** **Nhóm 06** (4 thành viên):
  1. `La Vi Nhân Tài` (`24521546`) — Nhóm trưởng / Admin (`24521546@gm.uit.edu.vn`, Ban Quản lí & Điều hành, API `crm.lead`). *Viết đúng `La Vi`, không dấu ngã.*
  2. `Nguyễn Chí Hiếu` (`24520499`) — Thành viên (`24520499@gm.uit.edu.vn`, Phòng Marketing, API `product.template`).
  3. `Chu Huỳnh Khánh An` (`24520038`) — Thành viên (`24520038@gm.uit.edu.vn`, Phòng Chăm sóc khách hàng, API `res.partner`).
  4. `Ngụy Trọng Phúc` (`24521383`) — Thành viên (`24521383@gm.uit.edu.vn`, Phòng Kinh Doanh, API `sale.order`).
- _Avoid:_ Sai dấu thanh họ tên thành viên (`La Vi Nhân Tài`), nhầm mã lớp `EC213.Q12`, tên nhóm cũ hoặc tên riêng từ tài liệu mẫu.

## 2. Nghiệp vụ Cốt lõi & Phạm vi Dữ liệu (`crm_thanhhang`)
- **Đơn vị triển khai:** Cơ sở kinh doanh **Trầm Hương Thanh Hằng**.
- **Mô hình kinh doanh:** **Thương mại thuần túy** phân phối **7 nhóm sản phẩm trầm hương & gỗ quý**:
  - Chuỗi vòng trầm hương & gỗ quý (gỗ sưa, gỗ tử đàn); Nhang trầm hương & đàn hương; Lư xông trầm (gốm, đồng/hợp kim, điện); Tượng gỗ trầm; Cảnh gỗ trầm trưng bày; Trầm hút thuốc; Phụ kiện thưởng trầm.
- **Bộ dữ liệu chuẩn đang vận hành trên Odoo 18 (`crm_thanhhang`):**
  - `36` mã sản phẩm (`SP-...`) thuộc `11` danh mục con `TH - ...` với `6` đơn vị tính (`Chuỗi`, `Cái`, `Gói`, `Hộp`, `Món`, `Tượng`).
  - `18` khách hàng (`KH-001` đến `KH-018`) chia theo 3 phân khúc: `Khách sỉ / Đại lý`, `Khách lẻ VIP`, `Khách lẻ`.
  - `21` cơ hội kinh doanh (`[CH-001]` đến `[CH-021]`: `18` cơ hội đang mở/đã chốt, `3` cơ hội thất bại có gắn `Lost Reason`).
  - `7` báo giá / đơn bán (`sale.order`), `23` hoạt động tư vấn (`mail.activity`), `2` Sales Teams (`Đội Kinh Doanh Sỉ & B2B`, `Đội Tư Vấn Khách Lẻ & VIP`).
  - `5` giai đoạn Pipeline chuẩn: `Mới tiếp nhận` -> `Đang tư vấn` -> `Đã gửi báo giá` -> `Thương lượng` -> `Chốt đơn`.
- _Avoid:_ Manufacturing, MRP, BOM, gia công xâu chuỗi, đặt cọc, tạm ứng.

## 3. Kênh Bán hàng Hiện có & Chính sách Đơn giá
- **Danh sách 3 kênh bán hàng hiện có:**
  1. **Cửa hàng trực tiếp:** Showroom `64 Cộng Hòa, Phường 4, Quận Tân Bình, TP. Hồ Chí Minh` (Hotline `0824.656.747`).
  2. **Website:** Cửa hàng trực tuyến `WordPress / WooCommerce` tích hợp hai chiều về Odoo 18 CRM (tiêu chí `A4.8`).
  3. **Facebook:** Fanpage thương hiệu thu thập đầu mối tư vấn gắn tham số nguồn chiến dịch `UTM` mô phỏng.
- _Avoid:_ Đưa các mạng xã hội video ngắn chưa triển khai hoặc Zalo OA vào danh sách kênh bán hàng hiện có.
- **Quy ước đơn giá bắt buộc:**
  - Website thực tế của Trầm Hương Thanh Hằng hiện để giá sản phẩm ở trạng thái `"Liên hệ"`.
  - Toàn bộ giá bán, giá vốn và định mức chi phí (`ABC`, `CAC`) trên Odoo & WooCommerce là **giá giả định mô phỏng phục vụ đồ án**.

## 4. Kiến trúc Công nghệ & Chuẩn Tích hợp
- **Hệ thống CRM lõi:**
  - `Odoo 18 Community` (`LGPL-3`), vận hành trên `Docker Compose` (`odoo:18.0` + `PostgreSQL 16`), cơ sở dữ liệu `crm_thanhhang`.
  - Công khai qua `Cloudflare Named Tunnel HTTPS` tại địa chỉ `https://odoo.tramhuongthanhhang.me` (`web.base.url.freeze = True`).
  - Gửi báo giá & thông báo qua `Gmail SMTP` (`smtp.gmail.com:465`, SSL) dùng `App Password`.
- **Hệ thống Website tích hợp (`A4.8`):**
  - `WordPress + WooCommerce` đóng gói riêng trong `docker-compose.wp.yml` (cổng `8080` + `MariaDB`, tách rời Docker Odoo).
  - Thanh toán tiền mặt khi nhận hàng (`COD`, tiền tệ `VND`), nhúng `<iframe>` trang `/lead-form-wp` của Odoo và bắn Webhook `Order created`.
- **Chuẩn API & Webhook Odoo 18 Community (`A4.7` & `A4.9`):**
  - Tra cứu cấu trúc Model/Field qua `Developer Mode` (`Settings -> Technical -> Database Structure -> Models`, `View Metadata`) + tài liệu External API.
  - Giao tiếp qua `JSON-RPC` (`POST /jsonrpc`) hoặc `XML-RPC` (`/xmlrpc/2/common`, `/xmlrpc/2/object`) xác thực bằng `API Key`.
  - Xử lý Webhook bằng `Automation Rules` (`On webhook`, bật `Log Calls`) kết hợp HTTP Controller trong `addons/` xác thực `X-TH-Webhook-Token`.
- _Avoid:_ Odoo 19 /doc, /json/2/, Go storefront, cổng thanh toán tự động bên thứ ba, API hãng giao vận bên thứ ba, Cloudflare R2, Nginx, Certbot, Outlook, Entra.

## 5. Chuẩn Báo cáo Học thuật & Bảo mật
- Toàn bộ tài liệu `.docx` tuân thủ `.agent/skills/uit-crm-style/SKILL.md`: khổ A4, font `Times New Roman` 13pt, nền trắng sạch, đánh số trang từ Chương 1.
- Biến nhạy cảm chỉ khai báo khuôn mẫu rỗng tại `.env.example`; tuyệt đối không commit `.env` hoặc để lộ khóa thật trên ảnh chụp màn hình.
