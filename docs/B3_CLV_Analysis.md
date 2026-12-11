# B3 · Phân tích Giá trị Vòng đời Khách hàng (CLV)

- **Nguồn dữ liệu:** Xuất trực tiếp từ Odoo 18 (`Sales › Orders`, lọc trạng thái `Sales Order` đã xác nhận), tổng **13 đơn bán** của **11 khách hàng** riêng biệt (kỳ 09/2026–12/2026).
- **File dữ liệu gốc đính kèm:** [B3_Sales_Orders_Export.csv](file:///c:/Users/NHAN%20TAI/odoo%20crm%20thanh%20h%E1%BA%B1ng/output_baocao/B3_Sales_Orders_Export.csv) và bảng tính [B3_CLV_KhachHang.xlsx](file:///c:/Users/NHAN%20TAI/odoo%20crm%20thanh%20h%E1%BA%B1ng/output_baocao/B3_CLV_KhachHang.xlsx).

## 1. Công thức và ý nghĩa từng tham số

$$CLV = AOV \times F \times M \times T$$

- **$AOV$ (Average Order Value — Giá trị đơn hàng trung bình):** $= \frac{\text{Tổng doanh thu của khách hàng}}{\text{Số đơn hàng}}$ (VNĐ/đơn).
- **$F$ (Purchase Frequency — Tần suất mua quy đổi/năm):** Số đơn thực tế trong 4 tháng quan sát (09–12/2026) nhân hệ số quy đổi năm ($\times 3$) để phản ánh mức mua hàng năm.
- **$M$ (Gross Profit Margin — Tỷ suất lợi nhuận gộp):** Lấy mức **35% (`0,35`)**, phản ánh biên lợi nhuận gộp đặc thù ngành bán lẻ & quà tặng trầm hương tự nhiên (trầm nụ, nhang trầm, vòng tay trầm).
- **$T$ (Customer Lifespan — Thời gian gắn bó kỳ vọng):** Lấy mốc **3 năm** cho nhóm khách hàng thưởng trầm định kỳ và đối tác quà tặng doanh nghiệp.

## 2. Bảng tính CLV chi tiết cho 11 khách hàng

| STT | Khách hàng | Loại | Số đơn | Tổng doanh thu (VNĐ) | AOV (VNĐ) | F (đơn/năm) | CLV (VNĐ) | Phân nhóm |
| :---: | :--- | :---: | :---: | ---: | ---: | :---: | ---: | :--- |
| 1 | Hệ thống Spa Thiền Việt | B2B/Công ty | 1 | 19.635.000 | 19.635.000 | 3 | **61.850.250** | Nhóm A |
| 2 | Phan Quốc Dũng | Cá nhân | 1 | 12.155.000 | 12.155.000 | 3 | **38.288.250** | Nhóm A |
| 3 | Công ty CP Thương Mại Á Đông | B2B/Công ty | 1 | 10.208.000 | 10.208.000 | 3 | **32.155.200** | Nhóm A |
| 4 | Võ Minh Khang | Cá nhân | 2 | 7.799.000 | 3.899.500 | 6 | **24.566.850** | Nhóm B |
| 5 | Nguyễn Minh Anh | B2B/Công ty | 1 | 6.600.000 | 6.600.000 | 3 | **20.790.000** | Nhóm B |
| 6 | Lý Gia Hưng | Cá nhân | 1 | 5.742.000 | 5.742.000 | 3 | **18.087.300** | Nhóm B |
| 7 | Nguyễn Ngọc Thảo Vy | Cá nhân | 1 | 4.950.000 | 4.950.000 | 3 | **15.592.500** | Nhóm B |
| 8 | Trần Thị Thu Hà | Cá nhân | 1 | 4.510.000 | 4.510.000 | 3 | **14.206.500** | Nhóm C |
| 9 | Cửa hàng Phong Thủy Minh Tâm | B2B/Công ty | 1 | 4.372.500 | 4.372.500 | 3 | **13.773.375** | Nhóm C |
| 10 | Đỗ Hoàng Yến | Cá nhân | 2 | 4.103.000 | 2.051.500 | 6 | **12.924.450** | Nhóm C |
| 11 | Trần Quốc Huy | B2B/Công ty | 1 | 1.287.000 | 1.287.000 | 3 | **4.054.050** | Nhóm C |

- **Tổng doanh thu đã xác nhận (11 khách hàng):** `81.361.500 VNĐ`.
- **Tổng giá trị vòng đời kỳ vọng (Total CLV 3 năm):** `256.288.725 VNĐ`.

## 3. Phân nhóm khách hàng theo CLV & Hành động đề xuất (`B3b`)

| Phân nhóm CLV | Ngưỡng CLV (3 năm) | Số lượng KH | Hành động chăm sóc & tăng doanh thu trên Odoo CRM |
| :--- | :--- | :---: | :--- |
| **Nhóm A — VIP / Kim Cương** | $\ge 30.000.000$ VNĐ | 3 | **Hành động 1:** Gắn tag `VIP` và phân Trưởng nhóm theo dõi (Follower) trực tiếp trên Odoo; gửi mẫu thử trầm cao cấp/chế tác theo yêu cầu trước mỗi dịp Tết & lễ lớn, kèm ưu đãi chiết khấu đơn sỉ 10–15% để giữ vững thời gian gắn bó $T \ge 3$ năm. |
| **Nhóm B — Tiềm năng / Vàng** | $15.000.000 \le \text{CLV} < 30.000.000$ VNĐ | 4 | **Hành động 2:** Tạo Automation Rule nhắc nhân viên kinh doanh gọi hỏi thăm & tạo cơ hội **Bán thêm / Bán chéo (Upsell)** (ví dụ khách mua vòng tay 108 hạt được gợi ý thêm hộp nhang trầm / lư đốt đồng) nhằm nâng $AOV$ thêm 20–30%. |
| **Nhóm C — Phổ thông / Bạc** | $< 15.000.000$ VNĐ | 4 | **Hành động 3:** CSKH lên lịch Activity tự động nhắc tái mua nhang trầm/trầm nụ sau 30–45 ngày kể từ khi giao hàng kèm mã ưu đãi đơn kế tiếp để tăng tần suất mua lặp lại $F$. |
