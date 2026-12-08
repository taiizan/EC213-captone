# Issue 01 — Dựng Hạ tầng Docker WordPress + WooCommerce & Nạp 6 SKU Tiêu biểu

## 1. Mục tiêu
Khởi tạo môi trường `WordPress + MariaDB` chạy độc lập hoàn toàn với hệ thống Docker Odoo 18 hiện hữu, thiết lập cửa hàng `WooCommerce` chuẩn tiền tệ `VND` với phương thức thanh toán `COD`, và đồng bộ ban đầu `6` mã sản phẩm trầm hương tiêu biểu (đọc `READ-ONLY` từ cơ sở dữ liệu `crm_thanhhang`).

## 2. Tài liệu Tham chiếu
- `CONTEXT.md` (Mục 2, 3, 4 — phạm vi thương mại thuần túy, đơn giá giả định mô phỏng, hạ tầng tách rời).
- `.env.example` (biến môi trường `WP_DB_PASSWORD`, `ODOO_URL`, `ODOO_DB`, `ODOO_API_KEY`).

## 3. Các Bước Thực hiện Chi tiết
1. **Tạo `docker-compose.wp.yml` ở thư mục gốc:**
   - Định nghĩa 2 service riêng biệt (`wp_db` dùng image `mariadb:10.11` và `wordpress` dùng image `wordpress:latest` mở cổng `8080:80`).
   - Nạp mật khẩu cơ sở dữ liệu qua biến môi trường `${WP_DB_PASSWORD}` từ `.env` (tuyệt đối không hardcode mật khẩu vào `docker-compose.wp.yml`).
   - Đặt tên container và volume riêng (`th_wp_app`, `th_wp_db`, `th_wp_data`, `th_wp_db_data`), **tuyệt đối không chỉnh sửa `docker-compose.yml` của Odoo 18**.
2. **Cài đặt & Cấu hình Cơ bản WordPress + WooCommerce:**
   - Khởi chạy `docker compose -f docker-compose.wp.yml up -d` và hoàn tất thiết lập site `Trầm Hương Thanh Hằng` (ngôn ngữ Tiếng Việt, múi giờ `Asia/Ho_Chi_Minh`, đường dẫn tĩnh dạng `/%postname%/`).
   - Cài đặt và kích hoạt plugin `WooCommerce`.
   - Cấu hình địa chỉ cửa hàng `64 Cộng Hòa, Phường 4, Quận Tân Bình, TP.HCM`, đơn vị tiền tệ `VND` (`₫`, vị trí ký hiệu bên phải, `0` chữ số thập phân).
   - Bật duy nhất phương thức thanh toán **Trả tiền mặt khi nhận hàng (`COD`)**; tắt các phương thức chuyển khoản/thanh toán trực tuyến không thuộc phạm vi.
3. **Trích xuất `READ-ONLY` & Nạp 6 SKU Tiêu biểu:**
   - Dùng script đọc `READ-ONLY` (`search_read`, không gọi `create`/`write`/`unlink` lên Odoo) lấy `6` SKU có sẵn hình ảnh và giá bán mô phỏng từ `product.template` trên `crm_thanhhang` (đại diện các nhóm: chuỗi vòng trầm, nhang trầm, lư xông, tượng/cảnh trầm).
   - Tạo 6 sản phẩm thương mại đơn giản (`Simple Product`) trên WooCommerce giữ nguyên đúng mã `SKU` (`SP-...`), tên sản phẩm, danh mục, hình ảnh và giá bán mô phỏng (kèm dòng ghi chú *Giá giả định mô phỏng phục vụ đồ án*).

## 4. Ràng buộc An toàn
- Không đụng chạm container `odoo_crm_web` và `odoo_crm_db`.
- Không cài thêm plugin thanh toán QR hay plugin hãng vận chuyển ngoài phạm vi.

## 5. Tiêu chí Nghiệm thu (Acceptance Criteria)
- [ ] `docker compose -f docker-compose.wp.yml ps` hiển thị cả 2 container WordPress và MariaDB ở trạng thái `Up` tại `http://localhost:8080`.
- [ ] Container Odoo 18 (`odoo_crm_web`, `odoo_crm_db`) vẫn hoạt động bình thường, `0` lệnh ghi nào được gửi vào `crm_thanhhang`.
- [ ] WooCommerce hiển thị đúng `6` sản phẩm có mã `SP-...`, ảnh thật, giá định dạng `₫` (`VND`) và cho phép chọn thanh toán `COD` ở bước Checkout.
