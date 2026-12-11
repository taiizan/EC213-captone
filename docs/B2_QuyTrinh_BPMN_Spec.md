# Đặc tả Quy trình Nghiệp vụ BPMN (`B2` — Đề 2026)

- **File BPMN chuẩn Camunda Modeler:** [Nhom06_QuyTrinh_TuVanBanHang.bpmn](file:///c:/Users/NHAN%20TAI/odoo%20crm%20thanh%20h%E1%BA%B1ng/output_baocao/Nhom06_QuyTrinh_TuVanBanHang.bpmn)
- **Mở trên Camunda Modeler Desktop (`B2a`):** Mở file `.bpmn` trên bằng **Camunda Modeler** -> chọn `File > Export as image...` -> lưu thành PNG để chèn vào mục `B2` trong báo cáo `Nhom06_Report.docx`.
- **Cấu trúc:**
  - **2 Pool:** `Khách hàng` (Pool ngoài) và `Trầm Hương Thanh Hằng (Odoo 18 CRM)` (Pool doanh nghiệp).
  - **3 Lane khớp bộ phận `A1c` trên DB:** `Phòng Marketing`, `Phòng Kinh Doanh`, `Phòng Chăm sóc khách hàng`.
  - **2 Gateway phân nhánh (`Có` / `Không`):**
    1. `Khách hàng có tiềm năng?` (T03 Lost Lead vs T04 Báo giá)
    2. `Khách hàng đồng ý chốt đơn?` (T06 Lost & Hẹn liên hệ lại 30 ngày vs T07 Xác nhận đơn & Won)
  - **5 Message Flow:** Gửi nhu cầu -> Nhận báo giá -> Phản hồi chốt/từ chối -> Nhận hóa đơn thanh toán -> Nhận hướng dẫn bảo quản trầm.

---

## Bảng mô tả 10 Task (`B2d`)

| Mã task | Tên task | Bộ phận / Người thực hiện | Đầu vào | Đầu ra | Màn hình / App Odoo sử dụng |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **T01** | Tiếp nhận và phân loại Lead | Phòng Marketing | Form WordPress, email alias hoặc tin nhắn tư vấn từ Khách hàng | Bản ghi Lead mới gắn nguồn (`Source`), tag sản phẩm và Sales Team | `CRM › Leads` |
| **T02** | Sàng lọc và chuyển đổi cơ hội | Phòng Kinh Doanh | Lead hợp lệ kèm thông tin liên hệ và nhu cầu sơ bộ | Hoạt động gọi sàng lọc (`Call`) và quyết định tiềm năng khách hàng | `CRM › Leads › Convert to Opportunity` |
| **T03** | Lưu hồ sơ và đánh dấu Lost Lead | Phòng Kinh Doanh | Lead chưa có nhu cầu hoặc thông tin không khả thi *(nhánh Không)* | Lead được đánh dấu `Lost` kèm `Lost Reason` để lưu kho dữ liệu | `CRM › Leads › Lost` |
| **T04** | Tư vấn mẫu trầm và gửi báo giá | Phòng Kinh Doanh | Cơ hội tiềm năng *(nhánh Có)* và danh mục 36 SKU trầm hương | Báo giá (`Quotation`) gửi qua email cho Khách hàng | `CRM › Pipeline › New Quotation` / `Sales › Orders` |
| **T05** | Tiếp nhận phản hồi và thương lượng | Phòng Kinh Doanh | Phản hồi từ Khách hàng qua email / Chatter / cuộc hẹn tư vấn | Ghi chú thương lượng (`Log note`) và kéo cơ hội qua các giai đoạn | `CRM › Pipeline` (Kanban & Chatter) |
| **T06** | Đánh dấu Lost và lên lịch tái tiếp cận | Phòng Kinh Doanh | Khách hàng từ chối báo giá *(nhánh Không)* | Cơ hội chuyển `Lost` kèm `Lost Reason`; nếu khôi phục (`Restore`) sẽ hẹn gọi lại sau 30 ngày | `CRM › Pipeline › Lost / Restore` & `Schedule Activity` |
| **T07** | Xác nhận đơn bán và đánh dấu Won | Phòng Kinh Doanh | Khách hàng đồng ý chốt đơn *(nhánh Có)* | Đơn bán (`Sales Order`) xác nhận và cơ hội chuyển `Chốt đơn (Won)`, bắn webhook n8n chúc mừng Telegram | `Sales › Orders › Confirm` & `CRM › Pipeline (Won)` |
| **T08** | Xuất hóa đơn và ghi nhận thanh toán | Phòng Kinh Doanh / Thu ngân | Đơn bán đã xác nhận (`Sale Order`) | Hóa đơn (`Invoice`) trạng thái `Posted` và xác nhận thanh toán (`Paid` / `In Payment`) | `Invoicing / Sales › Create Invoice › Register Payment` |
| **T09** | Bàn giao hàng và gửi hướng dẫn bảo quản | Phòng Chăm sóc khách hàng | Đơn hàng đã thanh toán | Sản phẩm giao đến khách + email hướng dẫn bảo quản trầm tự nhiên (tránh ẩm mốc, giữ hương) | `Project (Helpdesk - Chăm sóc sau bán)` & Chatter |
| **T10** | Lên lịch chăm sóc và nhắc tái mua | Phòng Chăm sóc khách hàng | Đơn hàng hoàn tất bàn giao | Activity chăm sóc sau 7 ngày & nhắc tái mua nhang trầm sau 30–45 ngày | `CRM › Activity` & `Project › Tasks` |

---

## Hướng dẫn chạy 2 nhánh Gateway trên Odoo để chụp ảnh (`B2e–g`)

- **Nhánh 1 (Nhánh Có — Won đến CSKH):** Dùng **1 khách hàng + 1 cơ hội thực tế** đi trọn `T01 → T02 → T04 → T05 → T07 → T08 → T09 → T10`, chụp ảnh từng màn hình Odoo (thấy thanh URL `https://odoo.tramhuongthanhhang.me` + tên user đang đăng nhập), đánh nhãn `T01`, `T02`, `T04`, `T05`, `T07`, `T08`, `T09`, `T10`.
- **Nhánh 2 (Nhánh Không — Lost & Tái tiếp cận):** Chụp bổ sung màn hình `T03` (Lead bấm `Lost` có lý do) và `T06` (Cơ hội có báo giá nhưng khách từ chối -> `Lost` kèm lý do thất bại).
- **Bảng tên bản ghi đối chiếu (`B2g`):** Ghi rõ tên Lead, Cơ hội Won, Báo giá/Đơn bán Won, Hóa đơn, Task CSKH và Cơ hội Lost vào cuối mục `B2` để GV tra trực tiếp trên database.
