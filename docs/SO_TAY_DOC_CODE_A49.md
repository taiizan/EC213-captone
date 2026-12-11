# SỔ TAY ĐỌC CODE & SỬA NÓNG KHI BẢO VỆ (A4.9.1 & A4.9.2)

Tài liệu tóm tắt ngắn gọn cấu trúc 2 module `th_crm_social_webhook` (A4.9.1) và `th_crm_social_report` (A4.9.2) của Nhóm 06 trên Odoo 18 Community.

---

## 1. Cây thư mục 2 module (mỗi file 1 câu)

### Module A4.9.1: `addons/th_crm_social_webhook/`
- `__init__.py`: Nạp 2 gói con `models` và `controllers` khi Odoo khởi động module.
- `__manifest__.py`: Khai báo tên, phiên bản `18.0.1.1.0`, module phụ thuộc và danh sách file phân quyền/giao diện.
- `models/__init__.py`: Nạp 2 file model `th_crm_interaction.py` và `crm_lead_integration.py`.
- `models/th_crm_interaction.py`: Định nghĩa bảng mới `th.crm.interaction` lưu lịch sử tương tác đa kênh gắn với `crm.lead`.
- `models/crm_lead_integration.py`: Mở rộng `crm.lead` thêm Smart Button/Tab lịch sử tương tác và xử lý tạo Lead từ Form Website, Webhook WooCommerce.
- `controllers/__init__.py`: Nạp file controller HTTP `lead_form_wp.py`.
- `controllers/lead_form_wp.py`: Mở 3 đường dẫn HTTP công khai (`/lead-form-wp`, `/lead-form-wp/submit`, `/api/th/webhook/woo-order`).
- `security/ir.model.access.csv`: Cấp quyền đọc/ghi/tạo cho Nhân viên bán hàng và toàn quyền cho Quản lý bán hàng trên `th.crm.interaction`.
- `views/lead_form_wp_templates.xml`: Giao diện HTML/QWeb của biểu mẫu tư vấn nhúng vào trang Liên hệ WordPress.
- `views/th_crm_interaction_views.xml`: Định nghĩa List/Form/Search View, menu `Lịch sử tương tác` và gắn Smart Button + Tab lên Form `crm.lead`.
- `static/src/css/lead-form-wp.css`: Định dạng màu sắc và bố cục cho biểu mẫu `/lead-form-wp`.

### Module A4.9.2: `addons/th_crm_social_report/`
- `__init__.py`: Nạp gói con `models` của module báo cáo.
- `__manifest__.py`: Khai báo phụ thuộc `crm`, `th_crm_social_webhook` và danh sách file phân quyền/view báo cáo.
- `models/__init__.py`: Nạp 2 file SQL View báo cáo theo Kênh và theo Nhân viên.
- `models/th_crm_channel_report.py`: Tạo PostgreSQL View `th_crm_channel_report` tổng hợp tương tác, cơ hội, Won/Lost, tỷ lệ chốt và doanh thu kỳ vọng theo 4 kênh.
- `models/th_crm_salesperson_report.py`: Tạo PostgreSQL View `th_crm_salesperson_report` tổng hợp hiệu suất, tỷ lệ chốt và số tương tác TB/cơ hội theo từng nhân viên.
- `security/ir.model.access.csv`: Cấp quyền chỉ đọc (`1,0,0,0`) cho Nhân viên và Quản lý bán hàng trên 2 model báo cáo.
- `views/th_crm_channel_report_views.xml`: Định nghĩa 3 chế độ List (có `progressbar`), Pivot, Graph và Window Action cho báo cáo theo Kênh.
- `views/th_crm_salesperson_report_views.xml`: Định nghĩa 3 chế độ List (có `progressbar`), Pivot, Graph và Window Action cho báo cáo theo Nhân viên.
- `views/th_crm_report_menus.xml`: Đặt menu nhóm `Báo cáo Tương tác & Chuyển đổi` và 2 mục báo cáo con dưới `CRM -> Reporting`.

---

## 2. Sơ đồ mũi tên đường đi dữ liệu

```text
[1. Nguồn bên ngoài / Nhân viên]
  ├── Khách gửi Form WordPress (/lead-form-wp) ──> controllers/lead_form_wp.py (L94)
  │                                                      │
  │                                                      v
  │                                       crm.lead.th_create_wp_iframe_lead()
  │                                          ├── Tạo crm.lead mới
  │                                          └── Tự tạo 1 dòng th.crm.interaction (channel='website_form')
  │
  ├── Khách đặt đơn COD WooCommerce ──────────> /api/th/webhook/woo-order (L169)
  │                                                      │
  │                                                      v
  │                                       crm.lead.th_process_woo_order_webhook()
  │                                          ├── Kiểm tra HMAC-SHA256 & chống trùng mã đơn
  │                                          ├── Tạo res.partner + crm.lead mới
  │                                          └── Tự tạo 1 dòng th.crm.interaction (channel='woocommerce_cod')
  │
  └── Nhân viên nhập tay (Facebook / Hotline) ─> Tab "Lịch sử tương tác" trên crm.lead
                                                         │
                                                         v
                                          [2. Bảng PostgreSQL: th_crm_interaction]
                                                         │
                                    JOIN với crm_lead & crm_stage trong SQL View (_auto = False)
                                     ┌───────────────────┴───────────────────┐
                                     v                                       v
                     [th_crm_channel_report]                   [th_crm_salesperson_report]
                                     │                                       │
                                     v                                       v
                         [3. Giao diện Odoo 18: List (progressbar) / Pivot / Graph]
```

---

## 3. Giải thích từng hàm và SQL View kèm số dòng thực tế

### A. Trong `addons/th_crm_social_webhook/models/th_crm_interaction.py`
- `class ThCrmInteraction` (`L5–L68`): Khai báo bảng `th.crm.interaction` với 6 trường (`lead_id`, `channel`, `interaction_date`, `user_id`, `summary`, `outcome`).
- `_compute_display_name()` (`L70–L76`): Ghép tên kênh và tên cơ hội thành chuỗi `[Kênh] Tên cơ hội` để hiển thị rõ ràng trên tiêu đề Form View.

### B. Trong `addons/th_crm_social_webhook/models/crm_lead_integration.py`
- `_compute_interaction_count()` (`L36–L39`): Đếm số dòng trong `interaction_ids` để hiện con số trên Smart Button ở đầu form cơ hội.
- `action_view_interactions()` (`L41–L54`): Mở màn hình danh sách `th.crm.interaction` đã lọc sẵn theo `lead_id` hiện tại khi bấm Smart Button.
- `_th_resolve_utm()` (`L57–L87`): Tìm hoặc tạo mới bản ghi UTM Source/Medium/Campaign theo tên để gắn nguồn cho cơ hội.
- `_th_normalize_phone_tail()` (`L90–L95`): Lấy 9 số cuối của số điện thoại để so khớp khách hàng cũ (tránh lệch đầu `0` và `+84`).
- `_th_find_or_create_partner()` (`L98–L127`): Tìm khách hàng cũ theo email/SĐT (chỉ đọc, không sửa dữ liệu gốc) hoặc tạo mới `res.partner`.
- `_th_default_team_and_stage()` (`L130–L136`): Lấy sẵn Đội Khách Lẻ và giai đoạn đầu tiên (`Mới tiếp nhận`) cho cơ hội mới.
- `th_create_wp_iframe_lead()` (`L139–L209`): Tạo `crm.lead` từ Form WordPress và tự tạo 1 dòng `th.crm.interaction` ở `L193–L203`.
- `_th_verify_wc_signature()` (`L212–L218`): Kiểm tra chữ ký bảo mật `HMAC-SHA256` từ header `X-WC-Webhook-Signature` của WooCommerce.
- `th_process_woo_order_webhook_from_request()` (`L221–L272`): Đọc HTTP request, bỏ qua gói tin `ping`, kiểm tra secret lưu trong System Parameters rồi chuyển sang hàm xử lý đơn hàng.
- `th_process_woo_order_webhook()` (`L275–L423`): Chống tạo trùng đơn (`[WC-#...]`), tạo `res.partner` + `crm.lead`, và tự tạo 1 dòng `th.crm.interaction` ở `L404–L412`.

### C. Trong `addons/th_crm_social_webhook/controllers/lead_form_wp.py`
- `_get_form_secret()`, `_generate_form_token()`, `_verify_form_token()` (`L24–L50`): Tạo và kiểm tra token HMAC có hạn 2 giờ chống gửi form giả mạo.
- `_apply_iframe_headers()` (`L53–L59`): Gắn header `Content-Security-Policy: frame-ancestors` để chỉ cho phép website WordPress nhúng iframe.
- `lead_form_wp_get()` (`L70–L82`): Trả về trang HTML biểu mẫu tư vấn khi WordPress tải iframe.
- `lead_form_wp_submit()` (`L94–L158`): Kiểm tra bẫy spam honeypot, kiểm tra định dạng email/token rồi gọi `th_create_wp_iframe_lead()`.
- `woo_order_webhook_endpoint()` (`L169–L180`): Nhận HTTP POST từ WooCommerce và trả mã JSON `200/400/401/500`.

### D. Trong `addons/th_crm_social_report/models/`
- `th_crm_channel_report.py -> init()` (`L31–L80`):
  - CTE `channel_leads` (`L37–L53`): Dùng `SELECT DISTINCT i.channel, l.id` để mỗi cơ hội chỉ tính 1 lần doanh thu kỳ vọng trên mỗi kênh, tránh cộng trùng.
  - CTE `channel_interactions` (`L55–L60`): Đếm tổng số dòng tương tác (`COUNT(id)`) của từng kênh.
  - Câu `SELECT` cuối (`L62–L77`): Ghép 2 bảng tạm, tính `win_rate = ROUND((won / lead_count) * 100, 2)` và cộng `expected_revenue`.
- `th_crm_salesperson_report.py -> init()` (`L25–L79`):
  - CTE `user_leads` (`L31–L47`): Lấy danh sách cơ hội duy nhất mà từng nhân viên (`user_id`) đã tham gia tương tác.
  - CTE `user_interactions` (`L49–L55`): Đếm tổng lượt tương tác của từng nhân viên.
  - Câu `SELECT` cuối (`L57–L76`): Tính `win_rate` và `avg_interactions_per_lead = ROUND(interaction_count / lead_count, 2)`.

---

## 4. 6 tình huống "Thầy kêu sửa nóng khi bảo vệ"

> **Lệnh upgrade dùng chung sau khi sửa file (chạy tại thư mục gốc đồ án):**
> - Sửa module A4.9.1:
>   `docker exec odoo_crm_web sh -c 'odoo -c /etc/odoo/odoo.conf --db_host="$HOST" --db_user="$USER" --db_password="$PASSWORD" -d crm_thanhhang -u th_crm_social_webhook --stop-after-init' ; docker restart odoo_crm_web`
> - Sửa module A4.9.2 (hoặc sửa cả 2):
>   `docker exec odoo_crm_web sh -c 'odoo -c /etc/odoo/odoo.conf --db_host="$HOST" --db_user="$USER" --db_password="$PASSWORD" -d crm_thanhhang -u th_crm_social_webhook,th_crm_social_report --stop-after-init' ; docker restart odoo_crm_web`

### Tình huống 1: Thêm kênh mới (ví dụ: TikTok Shop)
1. Mở `addons/th_crm_social_webhook/models/th_crm_interaction.py` -> dòng `L23–L28`: thêm `('tiktok', 'TikTok Shop'),` vào `selection=[...]`.
2. Mở `addons/th_crm_social_report/models/th_crm_channel_report.py` -> dòng `L15–L20`: thêm `('tiktok', 'TikTok Shop'),` tương tự để báo cáo nhận đúng nhãn tiếng Việt.
3. Mở `addons/th_crm_social_webhook/views/th_crm_interaction_views.xml` -> dòng `L61–L64`: thêm 1 dòng `<filter name="filter_tiktok" string="TikTok Shop" domain="[('channel', '=', 'tiktok')]"/>`.
4. Chạy lệnh upgrade cả 2 module (`-u th_crm_social_webhook,th_crm_social_report`) và restart Odoo.

### Tình huống 2: Đổi màu badge hoặc đổi nhãn cột trên màn hình danh sách
1. Đổi nhãn cột (ví dụ đổi `Tỷ lệ chốt (%)` thành `Tỷ lệ chuyển đổi (%)`):
   - Mở `addons/th_crm_social_report/models/th_crm_channel_report.py` -> dòng `L28`: sửa `string='Tỷ lệ chuyển đổi (%)'`.
2. Đổi màu badge kênh (các lớp màu có sẵn của Odoo: `decoration-info`, `decoration-success`, `decoration-primary`, `decoration-warning`, `decoration-danger`):
   - Mở `addons/th_crm_social_report/views/th_crm_channel_report_views.xml` -> dòng `L9–L13`: đổi ví dụ `decoration-primary` thành `decoration-danger`.
3. Chạy lệnh upgrade `-u th_crm_social_report` và restart Odoo.

### Tình huống 3: Thêm trường ghi chú mới (ví dụ: `next_action`) vào bảng `th.crm.interaction`
1. Mở `addons/th_crm_social_webhook/models/th_crm_interaction.py` -> ngay sau dòng `L53` (sau `summary`), thêm:
   `next_action = fields.Char(string='Hành động tiếp theo')`
2. Mở `addons/th_crm_social_webhook/views/th_crm_interaction_views.xml`:
   - Sau dòng `L21` (trong List View) thêm `<field name="next_action"/>`.
   - Sau dòng `L46` (trong Form View) thêm `<field name="next_action"/>`.
   - Sau dòng `L124` (trong Tab của `crm.lead`) thêm `<field name="next_action"/>`.
3. Chạy lệnh upgrade `-u th_crm_social_webhook` và restart Odoo.

### Tình huống 4: Đổi công thức tính `win_rate` (ví dụ: tính trên tổng cơ hội đã đóng `Won / (Won + Lost)` thay vì `Won / Tổng cơ hội`)
1. Mở `addons/th_crm_social_report/models/th_crm_channel_report.py` -> dòng `L68–L72`, sửa thành:
   ```sql
   CASE
       WHEN (COALESCE(SUM(cl.is_won_flag), 0) + COALESCE(SUM(cl.is_lost_flag), 0)) > 0 THEN
           ROUND((SUM(cl.is_won_flag)::numeric / (SUM(cl.is_won_flag) + SUM(cl.is_lost_flag))::numeric) * 100, 2)
       ELSE 0
   END AS win_rate,
   ```
2. (Nếu thầy yêu cầu sửa luôn bên báo cáo nhân viên) Mở `addons/th_crm_social_report/models/th_crm_salesperson_report.py` -> dòng `L63–L67` sửa tương tự.
3. Chạy lệnh upgrade `-u th_crm_social_report` và restart Odoo (SQL View sẽ tự động chạy lại `CREATE OR REPLACE VIEW`).

### Tình huống 5: Thêm cột `Doanh thu kỳ vọng` vào Báo cáo Hiệu suất theo Nhân viên
1. Mở `addons/th_crm_social_report/models/th_crm_salesperson_report.py`:
   - Sau dòng `L23`: thêm `expected_revenue = fields.Float(string='Doanh thu kỳ vọng (VND)', readonly=True)`.
   - Trong CTE `user_leads` (sau dòng `L35`): thêm `COALESCE(l.expected_revenue, 0) AS expected_revenue,`.
   - Trong câu `SELECT` cuối (sau dòng `L72`): thêm `, COALESCE(SUM(ul.expected_revenue), 0) AS expected_revenue`.
2. Mở `addons/th_crm_social_report/views/th_crm_salesperson_report_views.xml`:
   - Sau dòng `L15` (List View): thêm `<field name="expected_revenue" sum="Tổng doanh thu kỳ vọng"/>`.
   - Sau dòng `L32` (Pivot View): thêm `<field name="expected_revenue" type="measure"/>`.
3. Chạy lệnh upgrade `-u th_crm_social_report` và restart Odoo.

### Tình huống 6: Đổi loại biểu đồ mặc định (từ Biểu đồ cột `bar` sang Biểu đồ tròn `pie` hoặc đường `line`)
1. Mở `addons/th_crm_social_report/views/th_crm_channel_report_views.xml` -> dòng `L46`: đổi `<graph ... type="bar">` thành `type="pie"` (hoặc `type="line"`).
2. Tương tự cho báo cáo nhân viên tại `addons/th_crm_social_report/views/th_crm_salesperson_report_views.xml` -> dòng `L42`.
3. Chạy lệnh upgrade `-u th_crm_social_report` và restart Odoo, sau đó bấm `F5` tải lại trình duyệt.
