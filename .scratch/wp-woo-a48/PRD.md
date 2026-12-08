# PRD — Tích hợp Website WordPress / WooCommerce với Odoo 18 CRM (Tiêu chí A4.8)

## 1. Bối cảnh & Mục tiêu
Website chính thức hiện tại của **Cơ sở kinh doanh Trầm Hương Thanh Hằng** (`https://tramhuongthanhhang.com/`, bộ ảnh khảo sát lưu tại `.scratch/wp-woo-a48/reference/`) mới dừng ở dạng catalog trưng bày tĩnh: toàn bộ sản phẩm hiển thị nhãn `"Liên hệ"`, chưa có giỏ hàng đặt mua trực tuyến, và biểu mẫu *"Đăng Ký Tư Vấn Theo Yêu Cầu"* ở cuối trang chưa nối tự động vào hệ thống CRM.

Hạng mục `A4.8` xây dựng phiên bản Storefront `WordPress + WooCommerce` kế thừa đúng tinh thần nhận diện **Đỏ son `#CE160E` – Vàng sen `#D4A843` – Nền xám than trầm `#242220`** và bố cục thực tế của cửa hàng, đồng thời nâng cấp hoàn chỉnh **2 luồng tích hợp thời gian thực về Odoo 18 Community (`crm_thanhhang`)**:
1. **Luồng thu thập đầu mối tư vấn (`Lead Form <iframe>`):** Khối **"Đăng Ký Tư Vấn Theo Yêu Cầu"** nhúng trực tiếp biểu mẫu `/lead-form-wp` từ Odoo 18 (ẩn Header/Footer), tự động tạo bản ghi `crm.lead` kèm tham số nguồn `UTM` ngay khi khách bấm đăng ký.
2. **Luồng thương mại điện tử (`WooCommerce COD -> Odoo Webhook`):** Hiển thị `6` mã SKU tiêu biểu trích xuất `READ-ONLY` từ `36` SKU trên `crm_thanhhang` kèm **giá giả định mô phỏng** và nút **Thêm vào giỏ**; khi khách đặt đơn `COD` (`VND`), WooCommerce tự động bắn Webhook `Order created` về Odoo 18 để tạo/cập nhật `res.partner` và sinh cơ hội / đơn hàng tương ứng.

## 2. Cấu trúc Trang & Bố cục Bám sát Website Thực tế (`DESIGN.md` v2.0)

### 2.1. Sơ đồ Khối Trang chủ & Điều hướng (Đã tinh lọc từ `tramhuongthanhhang.com`)
1. **Topbar + Sticky Header gọn sạch:**
   - **Topbar:** Logo huy hiệu tròn đỏ–vàng sen (`logo_tramhuong_thanhhang.png`), thanh tìm kiếm sản phẩm dáng pill, địa chỉ showroom `64 Cộng Hòa` (Tân Bình / P. Tân Sơn Nhất, TP.HCM), Hotline tư vấn và nút **Giỏ hàng WooCommerce** có badge số lượng.
   - **Thanh điều hướng chính (4 mục + Giỏ hàng):** `Trang chủ` – `Sản phẩm` – `Về chúng tôi` – `Liên hệ` (gộp gọn các danh mục lẻ trên thanh menu cũ vào bộ lọc nhóm hàng của mục *Sản phẩm*).
2. **Hero Banner:**
   - Tái hiện bố cục đặc trưng của cửa hàng: ảnh không gian tủ gỗ trưng bày trầm hương thật bên trái kết hợp vế thông điệp nền kem ấm `#FAF5EC` bên phải (*"Trầm Hương Thanh Hằng – Tinh hoa trầm Việt, giá trị vượt thời gian"*, địa chỉ `64 Cộng Hòa`, hotline và khung giờ mở cửa).
3. **Khối Sản phẩm Nổi bật & Danh mục Trầm Hương (WooCommerce):**
   - Giới thiệu nhất quán hệ sinh thái **7 nhóm sản phẩm trầm hương & gỗ quý** của cửa hàng và trưng bày **`6` SKU tiêu biểu (`SP-...`)** lấy `READ-ONLY` từ `crm_thanhhang`.
   - Mỗi thẻ sản phẩm ảnh vuông `1:1` trên nền tối `#1B1918` gắn badge mã `SP-...` (`ui-monospace`), giá bán `VND` (*ghi chú rõ giá giả định mô phỏng phục vụ đồ án*) và nút **`Thêm vào giỏ`** màu đỏ son `#CE160E` phục vụ đặt hàng `COD`.
4. **Khối Giới thiệu Thương hiệu ("Về chúng tôi"):**
   - Bố cục 2 cột (nội dung giới thiệu các dòng chuỗi vòng trầm/gỗ quý, nhang trầm sạch, lư xông, tượng & cảnh trầm phong thủy bên trái + ảnh cửa hàng thực tế bên phải).
   - **Loại bỏ hoàn toàn mục *"Tin tức nổi bật"*:** Cắt bỏ dứt điểm khối bài viết tin tức rời rạc của web cũ để dẫn dắt thẳng người xem từ phần Giới thiệu thương hiệu xuống biểu mẫu Đăng ký tư vấn.
5. **Khối "Đăng Ký Tư Vấn Theo Yêu Cầu" (Nhúng `<iframe>` Lead Form Odoo 18):**
   - Đặt ngay phía trên Footer (và xuất hiện tại trang *Liên hệ*), đóng trong khung viền đỏ họa tiết góc truyền thống như web thật (`04_consult_footer.png`).
   - Nhúng `<iframe src="https://odoo.tramhuongthanhhang.me/lead-form-wp?utm_source=Website_WP&utm_medium=iframe_consult">` với 3 ô hàng đầu (`Họ và tên`, `Số điện thoại`, `Email`), dòng chọn nhóm hàng / `Nội dung` tư vấn ở hàng dưới và nút đỏ son **`ĐĂNG KÝ TƯ VẤN`** gửi thẳng dữ liệu vào `crm.lead` trên Odoo 18.
6. **Footer 3 Cột với Giờ Làm việc Thật:**
   - **Cột trái (`Thông tin liên hệ`):** Địa chỉ `64 Cộng Hòa, TP.HCM`, thông tin điện thoại/email liên hệ đồng bộ với hồ sơ hệ thống và **giờ làm việc thực tế của cửa hàng**:
     - `Thứ 2 - Thứ 6: 9h - 18h`
     - `Thứ 7 - Chủ nhật: 9h - 17h`
   - **Cột giữa:** Tên thương hiệu `CỬA HÀNG TRẦM HƯƠNG THANH HẰNG` và dòng bản quyền.
   - **Cột phải:** Lối tắt 7 nhóm hàng trầm hương & kết nối Fanpage Facebook chính thức (loại bỏ mục *Chính sách hỗ trợ* để trống của web cũ).

## 3. Kiến trúc Kết nối Kỹ thuật & Ràng buộc (Guardrails)
- **Hạ tầng tách biệt (`docker-compose.wp.yml`):** `WordPress` + `WooCommerce` + `MariaDB` chạy ở cổng `8080`, độc lập hoàn toàn với `docker-compose.yml` của Odoo 18 (`https://odoo.tramhuongthanhhang.me`).
- **Bảo toàn dữ liệu gốc (`crm_thanhhang`):** Chỉ truy vấn `READ-ONLY` khi đồng bộ 6 SKU mẫu sang WooCommerce; giữ nguyên vẹn `36` SKU, `18` khách hàng, `21` cơ hội và `7` báo giá gốc.
- **Phạm vi thương mại & thanh toán:** Thương mại thuần túy, đơn giá giả định mô phỏng bằng đồng `VND`, thanh toán duy nhất bằng `COD` (không dùng cổng thanh toán tự động hay API hãng giao vận bên thứ ba, không đặt cọc/tạm ứng).
- **Định danh kiểm thử:** Mọi bản ghi kiểm thử E2E mang tiền tố `[DEMO-A48]` và được xử lý sạch sẽ theo quy chuẩn trước khi chốt báo cáo.

## 4. Danh sách 4 Issues Thực thi Tuần tự
| Thứ tự | File Issue | Mục tiêu bàn giao chính |
| :---: | :--- | :--- |
| `01` | `issues/01-wp-woo-docker-setup.md` | Dựng `docker-compose.wp.yml` (WP + MariaDB cổng `8080`), cấu hình WooCommerce `VND` + `COD`, nạp 6 SKU tiêu biểu (kèm ảnh & danh mục từ 7 nhóm hàng) đọc `READ-ONLY` từ `crm_thanhhang`. |
| `02` | `issues/02-wp-ui-from-figma.md` | Vẽ Figma qua Figma MCP theo `DESIGN.md` v2.0 (tông Đỏ son `#CE160E` – Vàng sen `#D4A843` – Xám than `#242220`) và dựng giao diện WordPress (`Topbar + Header 4 mục + Giỏ hàng`, `Hero`, `Sản phẩm nổi bật`, `Giới thiệu`, `Khung Đăng ký tư vấn`, `Footer giờ làm việc thật`, bỏ *Tin tức nổi bật*). |
| `03` | `issues/03-odoo-leadform-iframe-and-woo-webhook.md` | Tạo trang `/lead-form-wp` trên Odoo 18 ẩn Header/Footer (style tiệp khung tối *"Đăng Ký Tư Vấn Theo Yêu Cầu"*), gỡ `X-Frame-Options` để nhúng `<iframe>`; cấu hình Webhook Odoo 18 hứng đơn `Order created` từ WooCommerce. |
| `04` | `issues/04-e2e-verify-and-chapter5.md` | Kiểm thử E2E 1 Lead qua `<iframe>` + 1 đơn `COD` WooCommerce (`[DEMO-A48]`), chụp minh chứng vào `output_baocao/screenshots/chuong5/`, viết Chương 5 theo `uit-crm-style` và xuất lại `output_baocao/Report - Nhóm 06.docx`. |
