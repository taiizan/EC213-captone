# Hướng Dẫn Sử Dụng Dashboard Tổng Hợp CRM & Sales (`B8.3`)

**Phạm vi:** Dành cho Ban Quản lý & Trưởng nhóm Kinh doanh cơ sở **Trầm Hương Thanh Hằng** theo dõi hiệu quả tiếp nhận đầu mối, tỷ lệ chốt đơn và doanh thu thực tế hằng tuần trên Odoo 18.

---

## 1. Cách mở Dashboard và Mẫu in Báo cáo PDF
- **Mở Dashboard tổng hợp:** Đăng nhập Odoo → chọn menu **`CRM -> Reporting -> Báo cáo Tương tác & Chuyển đổi -> Dashboard Tổng hợp KPI`**.
- **Xuất Mẫu in QWeb PDF (`B8.1`):** Vào **`CRM -> Reporting -> Báo cáo Tương tác & Chuyển đổi -> Hiệu quả theo Kênh tiếp cận`**, đánh dấu chọn các kênh (hoặc chọn tất cả) → bấm menu **`Print -> In Báo cáo Tổng hợp Kênh & Chuyển đổi (PDF)`** để tải file PDF có logo, bảng số liệu và dòng tổng cộng.

---

## 2. Ý nghĩa 4 chỉ số KPI chính (gắn mục tiêu B1)

| Thẻ KPI trên Dashboard | Công thức tính trực tiếp từ Odoo | Mục tiêu B1 theo dõi |
| :--- | :--- | :--- |
| **1. Tổng Cơ Hội (Pipeline)** | Tổng số bản ghi `crm.lead` (gồm cả đang mở, Won, Lost) trong kỳ lọc, kèm số lượng đã chốt `Won`. | Đo độ lớn phễu đầu mối tiếp nhận đa kênh. |
| **2. Tỷ Lệ Chốt Đơn (Win Rate)** | `(Số cơ hội Won ÷ Tổng cơ hội) × 100%`. | Mục tiêu B1: nâng tỷ lệ chốt đơn lên **`>= 25%`**. |
| **3. Doanh Thu Đơn Đã Xác Nhận** | Tổng `amount_total` của các đơn bán `sale.order` ở trạng thái Confirmed (`sale` / `done`). | Theo dõi doanh số thực tế mang về từ CRM. |
| **4. Tổng Lượt Tương Tác Đa Kênh** | Tổng số bản ghi `th.crm.interaction` ghi nhận qua 4 kênh (`Form Website`, `WooCommerce COD`, `Facebook`, `Cửa hàng / Hotline`). | Đo mật độ chăm sóc khách hàng của nhân viên tư vấn. |

---

## 3. Cách sử dụng 2 bộ lọc & đọc nhanh 2 biểu đồ
1. **Bộ lọc Thời gian (góc trên bên phải):** Chọn nhanh `Tất cả`, `30 ngày gần đây`, `90 ngày gần đây` hoặc `Trong năm nay` để đối chiếu xu hướng chuyển đổi theo chu kỳ bán hàng.
2. **Bộ lọc Đội Kinh Doanh:** Chọn riêng `Đội Kinh Doanh Sỉ & B2B` hoặc `Đội Tư Vấn Khách Lẻ & VIP` để đánh giá hiệu suất từng đội (hoặc giữ `Tất cả` khi họp giao ban toàn cửa hàng). Toàn bộ 4 thẻ KPI, biểu đồ cột và bảng kênh sẽ tự cập nhật tức thì mà không cần tải lại trang.
3. **Đọc 2 khối phân tích bên dưới:**
   - **Khối trái (`Doanh thu thực tế theo Đội Kinh Doanh`):** Thanh ngang đỏ thể hiện tỷ trọng doanh thu và số cơ hội/Won của từng đội, giúp điều phối lại nguồn khách sỉ hoặc khách lẻ kịp thời.
   - **Khối phải (`Hiệu quả chuyển đổi theo Kênh tiếp cận`):** So sánh trực tiếp số lượt tương tác, số cơ hội và tỷ lệ chốt (`%`) của 4 kênh để ưu tiên ngân sách marketing cho kênh có tỷ lệ chuyển đổi cao nhất.
