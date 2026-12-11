# Sổ Tay Đề Xuất Khác Biệt `B10` — AI Agent Trầm Hương Thanh Hằng (Nhóm 06)

## 1. Pain Point Giải Quyết (Không trùng `B7`, `B8`, `B9`)
Tại Cửa hàng Trầm Hương Thanh Hằng (64 Cộng Hòa), sản phẩm trầm hương và gỗ quý mang tính tư vấn cá nhân hóa cao (Ngũ Hành, không gian sử dụng, ngân sách quà biếu) với `36` mã SKU khác nhau. Trước đây:
1. Nhân viên mới mất `15–20 phút` tra cứu danh mục sản phẩm để phối combo quà biếu phù hợp mệnh & ngân sách khách.
2. Nhóm trưởng phải mở từng cơ hội trên Pipeline để rà soát lịch hẹn quá hạn (`A9`) và lọc ra các cơ hội giá trị cao sắp đến hạn chốt.

## 2. Kiến Trúc Giải Pháp — 2 Nhân Viên Ảo (Multi-Agent) Nối Odoo 18 API
Thay vì viết quy tắc cứng đơn lẻ, Nhóm 06 xây dựng hệ thống gồm **2 AI Agent chuyên biệt** sử dụng chung lớp **Odoo Tools (`ai_agent/odoo_tools.py`)** kết nối qua External API (`XML-RPC` xác thực bằng `API Key`) và **Telegram Bot API**:

| Nhân viên ảo | File mã nguồn | Bộ Tool sử dụng | Đầu ra thực tế trên hệ thống |
| :--- | :--- | :--- | :--- |
| **Agent 1: `TuVanTramAgent`** (Chuyên viên Tư vấn Quà Trầm) | `ai_agent/agents.py` | `get_products_36()`, `create_consult_lead()` | Trích xuất mệnh Ngũ Hành + ngân sách từ câu hỏi tự nhiên, chọn Top 3 SKU thật từ Odoo 18, sinh lời tư vấn (Gemini 2.5 Flash hoặc Hybrid fallback), và tự động tạo `crm.lead` nguồn `AI Agent Tư Vấn` phân đúng Sales Team. |
| **Agent 2: `PipelineAuditorAgent`** (Trợ lý Kiểm toán Pipeline `A9`) | `ai_agent/agents.py` | `fetch_pipeline_metrics()`, `send_telegram_report()` | Quét toàn bộ `crm.lead`, `mail.activity`, `sale.order`, `res.partner`, chấm điểm sức khỏe `0–100`, liệt kê Top 3 cơ hội mở giá trị cao và bắn báo cáo tóm tắt vào nhóm Telegram `Thông Báo Đơn Won CRM`. |

## 3. Cách Chạy Demo Khi Quay Video `B11` & Bảo Vệ
1. Đảm bảo Docker Odoo (`odoo_crm_web`) đang chạy và `.env` đã có `ODOO_API_KEY`, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID` *(tùy chọn thêm `GEMINI_API_KEY` lấy miễn phí tại Google AI Studio để bật chế độ Gemini 2.5 Flash)*.
2. Bấm đúp **`ai_agent/MO_AI_AGENT_DEMO.bat`** (hoặc chạy `py -3 ai_agent/demo_web.py`) -> mở `http://127.0.0.1:8095`.
3. **Tab 1:** Nhập yêu cầu mẫu (vd: *"Mua quà biếu sếp nam mệnh Mộc, ngân sách 3 triệu"*) -> bấm **Tư vấn & Tạo Lead thẳng vào Odoo 18** -> mở link Lead vừa tạo trên `https://odoo.tramhuongthanhhang.me`.
4. **Tab 2:** Bấm **Quét & Gửi Báo cáo vào Nhóm Telegram** -> xem điểm sức khỏe `100/100` và tin nhắn báo cáo xuất hiện tức thì trên Telegram.

## 4. Bảng Đo Giá Trị KPI Trước / Sau (Dùng cho Báo cáo `B10c`)

| Chỉ số KPI | Trước khi dùng AI Agent | Sau khi dùng AI Agent (`B10`) | Giả định đo lường |
| :--- | :---: | :---: | :--- |
| Thời gian gợi ý combo quà trầm + ghi nhận Lead | `15–20 phút / khách` | `< 15 giây / khách` | Nhân viên mới tra cứu thủ công 36 SKU vs Agent quét API + chấm điểm tự động |
| Thời gian nhóm trưởng rà soát Pipeline sạch `A9` | `30 phút / tuần` | `< 5 giây / lần chạy` | Mở từng cơ hội kiểm tra Activity/Email trùng vs `PipelineAuditorAgent` quét toàn DB |
| Tỷ lệ cơ hội mở quên đặt lịch gọi kế tiếp | `~25%` (trước chuẩn hóa) | `0%` (`100%` có Activity) | Agent cảnh báo ngay về nhóm Telegram khi điểm sức khỏe `< 100` |
| Độ phủ tư vấn ngoài giờ hành chính (`18h–22h`) | `0%` (chờ sáng hôm sau) | `100%` ghi nhận kèm SKU gợi ý | Khách nhận ngay 3 gợi ý SKU + Lead phân sẵn về đúng Sales Team |
