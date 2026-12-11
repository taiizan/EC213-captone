# -*- coding: utf-8 -*-
"""Script idempotent nạp 38 bản ghi lịch sử tương tác mẫu (th.crm.interaction)
phân bổ lên 21 cơ hội gốc [CH-001]..[CH-021] (đủ 4 kênh, 4 nhân viên tư vấn Nhóm 06).

Chạy bên trong container Odoo 18 bằng lệnh:
  docker exec -i odoo_crm_web sh -c 'odoo shell -c /etc/odoo/odoo.conf --db_host="$HOST" --db_user="$USER" --db_password="$PASSWORD" -d crm_thanhhang --no-http' < .scratch/a49/seed_interactions.py
"""

# Bảng ánh xạ email nhân viên -> user_id
USERS = {}
for login in (
    '24521546@gm.uit.edu.vn',  # La Vi Nhân Tài
    '24520038@gm.uit.edu.vn',  # Chu Huỳnh Khánh An
    '24521383@gm.uit.edu.vn',  # Ngụy Trọng Phúc
    '24520499@gm.uit.edu.vn',  # Nguyễn Chí Hiếu
):
    u = env['res.users'].sudo().search([('login', '=', login)], limit=1)
    if not u:
        raise RuntimeError(f'Không tìm thấy tài khoản {login}')
    USERS[login] = u.id

U_TAI = USERS['24521546@gm.uit.edu.vn']
U_AN = USERS['24520038@gm.uit.edu.vn']
U_PHUC = USERS['24521383@gm.uit.edu.vn']
U_HIEU = USERS['24520499@gm.uit.edu.vn']

# 38 lượt tương tác thực tế phân bổ trên 21 cơ hội gốc [CH-001]..[CH-021]
# Cấu trúc tuple: (mã_CH, channel, interaction_date, user_id, outcome, summary)
SEED_ROWS = [
    # [CH-001] Võ Minh Khang - vòng trầm bọc vàng 18K (Đang mở - Mới tiếp nhận)
    ('[CH-001]', 'facebook', '2026-11-30 09:15:00', U_HIEU, 'interested',
     'Khách nhắn Fanpage hỏi vòng trầm tốc kiến bọc vàng 18K size 12mm cho nam.'),
    ('[CH-001]', 'store_hotline', '2026-12-01 14:20:00', U_TAI, 'need_followup',
     'Gọi điện tư vấn độ chìm nước và hẹn khách ghé cửa hàng 64 Cộng Hòa xem trực tiếp.'),

    # [CH-002] Cửa hàng Minh Tâm - 50 hộp nhang trầm (Đang mở - Mới tiếp nhận)
    ('[CH-002]', 'website_form', '2026-11-30 10:05:00', U_HIEU, 'interested',
     'Khách gửi Form Website hỏi bảng giá sỉ 50 hộp nhang trầm không tăm.'),
    ('[CH-002]', 'store_hotline', '2026-12-01 16:00:00', U_PHUC, 'quoted',
     'Gọi xác nhận số lượng nhập đợt đầu và gửi bảng chiết khấu đại lý qua email.'),

    # [CH-003] Thảo Vy - lư điện xông trầm (Đang mở - Mới tiếp nhận)
    ('[CH-003]', 'facebook', '2026-11-30 11:30:00', U_HIEU, 'interested',
     'Khách bình luận bài viết Fanpage hỏi mẫu lư điện hẹn giờ đặt phòng khách.'),
    ('[CH-003]', 'woocommerce_cod', '2026-12-02 09:40:00', U_HIEU, 'need_followup',
     'Khách xem mẫu lư điện trên shop WooCommerce và hỏi thêm chính sách bảo hành.'),

    # [CH-004] Trà Đạo Tĩnh Tâm - nhang nụ & lư gốm định kỳ (Đang tư vấn)
    ('[CH-004]', 'website_form', '2026-11-30 13:45:00', U_HIEU, 'interested',
     'Quán trà đạo đăng ký Form Website tìm nguồn cung nhang nụ trầm hàng tháng.'),
    ('[CH-004]', 'store_hotline', '2026-12-02 15:10:00', U_TAI, 'quoted',
     'Tư vấn qua hotline gói giao định kỳ 2 lần/tháng kèm ưu đãi lư gốm trưng bày.'),

    # [CH-005] Thu Hà - cây cảnh gỗ trầm 28cm (Đang tư vấn)
    ('[CH-005]', 'facebook', '2026-11-30 15:20:00', U_HIEU, 'interested',
     'Khách nhắn tin Fanpage xin ảnh thật góc cận cảnh cây cảnh gỗ trầm 28cm.'),
    ('[CH-005]', 'store_hotline', '2026-12-03 10:15:00', U_AN, 'need_followup',
     'Gọi trao đổi thêm về hộp quà gỗ tặng khai trương, khách hẹn cuối tuần chốt.'),

    # [CH-006] Quốc Dũng - combo trầm hút thuốc & lư xe hơi (Đang tư vấn)
    ('[CH-006]', 'woocommerce_cod', '2026-11-30 16:30:00', U_HIEU, 'interested',
     'Khách đặt câu hỏi từ trang sản phẩm combo trầm hút thuốc và lư xông xe hơi.'),
    ('[CH-006]', 'facebook', '2026-12-02 18:05:00', U_HIEU, 'no_response',
     'Gửi hướng dẫn sử dụng tăm trầm qua inbox Fanpage, khách đã xem chưa phản hồi.'),

    # [CH-007] Quà Tặng An Khang - 100 hộp nhang quà Tết (Đang tư vấn)
    ('[CH-007]', 'website_form', '2026-11-30 17:10:00', U_HIEU, 'interested',
     'Doanh nghiệp gửi Form Website khảo sát 100 hộp nhang trầm làm quà Tết đối tác.'),
    ('[CH-007]', 'store_hotline', '2026-12-03 14:30:00', U_TAI, 'quoted',
     'Trao đổi qua hotline về tiến độ đóng gói hộp quà và gửi báo giá sơ bộ.'),

    # [CH-008] Nguyễn Minh Anh - Đơn sỉ 40 hộp nhang & 5 lư gốm (Won)
    ('[CH-008]', 'store_hotline', '2026-12-01 08:50:00', U_PHUC, 'interested',
     'Khách sỉ gọi trực tiếp hotline đặt 40 hộp nhang trầm và 5 lư gốm men ngọc.'),
    ('[CH-008]', 'website_form', '2026-12-01 11:20:00', U_PHUC, 'quoted',
     'Xác nhận đơn sỉ kèm bảng giá và lịch giao hàng trong 24 giờ tại TP.HCM.'),

    # [CH-009] Võ Minh Khang - Combo quà biếu Cảnh gỗ trầm & Nhang (Won)
    ('[CH-009]', 'facebook', '2026-12-01 09:30:00', U_PHUC, 'interested',
     'Khách VIP nhắn Fanpage chọn combo quà biếu đối tác gồm cảnh gỗ trầm và nhang.'),
    ('[CH-009]', 'woocommerce_cod', '2026-12-02 10:45:00', U_TAI, 'quoted',
     'Khách đặt nhanh đơn COD trên WooCommerce để giao tận văn phòng quận 1.'),

    # [CH-010] Spa Thiền Việt - 20 lư điện & 30 hộp nụ trầm (Won)
    ('[CH-010]', 'website_form', '2026-12-01 10:15:00', U_PHUC, 'interested',
     'Quản lý Spa gửi Form Website yêu cầu báo giá 20 lư điện và 30 hộp nụ trầm.'),
    ('[CH-010]', 'store_hotline', '2026-12-02 14:00:00', U_PHUC, 'quoted',
     'Gọi chốt mẫu lư điện phù hợp phòng trị liệu và hoàn tất đơn hàng.'),

    # [CH-011] Đỗ Hoàng Yến - Vòng tay 10mm & Chuỗi 108 hạt (Won)
    ('[CH-011]', 'facebook', '2026-12-01 13:20:00', U_PHUC, 'interested',
     'Khách hỏi size chuỗi 108 hạt 6mm và vòng tay trầm 10mm qua Fanpage.'),
    ('[CH-011]', 'woocommerce_cod', '2026-12-01 19:10:00', U_AN, 'quoted',
     'Khách chốt đơn COD qua WooCommerce, nhân viên gọi xác nhận size cổ tay 15cm.'),

    # [CH-012] Cửa hàng Minh Tâm - Báo giá 15 vòng gỗ sưa & trầm (Đã gửi báo giá)
    ('[CH-012]', 'website_form', '2026-12-01 14:40:00', U_PHUC, 'quoted',
     'Nhận danh sách 15 mã vòng gỗ sưa đỏ và vòng trầm qua Form Website, đã gửi báo giá.'),
    ('[CH-012]', 'store_hotline', '2026-12-04 09:30:00', U_TAI, 'need_followup',
     'Gọi nhắc kiểm tra báo giá, khách đang cân đối tỷ lệ vòng gỗ sưa 12mm và 14mm.'),

    # [CH-013] Bùi Tấn Phát - Tượng Phật & Vòng bọc vàng (Thương lượng)
    ('[CH-013]', 'store_hotline', '2026-12-01 15:50:00', U_PHUC, 'interested',
     'Khách ghé cửa hàng 64 Cộng Hòa xem trực tiếp Tượng Phật gỗ trầm và vòng bọc vàng.'),
    ('[CH-013]', 'facebook', '2026-12-04 16:20:00', U_TAI, 'quoted',
     'Gửi lại ảnh giấy kiểm định chất gỗ và báo giá ưu đãi gói mua kèm qua Fanpage.'),

    # [CH-014] Công ty CP TM Á Đông - Đơn sỉ Nụ trầm xuất khẩu (Lost)
    ('[CH-014]', 'website_form', '2026-12-01 16:10:00', U_PHUC, 'quoted',
     'Khách gửi yêu cầu số lượng lớn nụ trầm xuất khẩu qua Form Website, đã gửi báo giá.'),
    ('[CH-014]', 'store_hotline', '2026-12-05 11:00:00', U_PHUC, 'no_response',
     'Gọi thương lượng nhưng khách báo vượt ngân sách mục tiêu nên tạm ngưng.'),

    # [CH-015] Spa Thiền Việt - Đặt gấp 30 hộp quà (Lost)
    ('[CH-015]', 'facebook', '2026-12-01 17:00:00', U_PHUC, 'need_followup',
     'Khách nhắn Fanpage cần gấp 30 hộp quà sự kiện giao trong 24 giờ.'),
    ('[CH-015]', 'store_hotline', '2026-12-02 08:30:00', U_PHUC, 'no_response',
     'Báo lại không kịp tiến độ in thiệp riêng nên khách chọn phương án khác.'),

    # [CH-016] Võ Thanh Thảo - Trầm hút thuốc lẻ (Lost)
    ('[CH-016]', 'facebook', '2026-12-01 19:45:00', U_PHUC, 'interested',
     'Khách nhắn hỏi mua lẻ 1 hộp trầm hút thuốc và phí giao hàng ngoại thành.'),
    ('[CH-016]', 'woocommerce_cod', '2026-12-03 13:15:00', U_AN, 'no_response',
     'Khách bỏ giỏ hàng trên WooCommerce, gọi xác nhận 2 lần nhưng không nghe máy.'),

    # [CH-017] Trần Quốc Huy - Mua lại định kỳ nhang trầm (Won)
    ('[CH-017]', 'woocommerce_cod', '2026-12-01 09:00:00', U_AN, 'quoted',
     'Khách cũ đặt lại đơn COD 12 hộp nhang trầm định kỳ trên cửa hàng WooCommerce.'),
    ('[CH-017]', 'store_hotline', '2026-12-02 10:00:00', U_AN, 'quoted',
     'CSKH gọi xác nhận địa chỉ giao và áp dụng mức ưu đãi khách hàng thân thiết.'),

    # [CH-018] Đặng Gia Bảo - Upsell Tượng Phật gỗ trầm 15cm (Thương lượng)
    ('[CH-018]', 'facebook', '2026-12-01 10:40:00', U_AN, 'interested',
     'Giới thiệu mẫu Tượng Phật gỗ trầm 15cm mới về cho khách VIP qua tin nhắn Fanpage.'),
    ('[CH-018]', 'store_hotline', '2026-12-05 15:25:00', U_TAI, 'quoted',
     'Tư vấn cách đặt tượng và gửi báo giá trọn bộ kèm đế gỗ.'),

    # [CH-019] Lý Gia Hưng - Hỏi thêm 2 vòng gỗ sưa quà tặng (Đã gửi báo giá)
    ('[CH-019]', 'website_form', '2026-12-01 13:05:00', U_AN, 'quoted',
     'Khách cũ điền Form Website hỏi thêm 2 vòng gỗ sưa đỏ làm quà sinh nhật.'),

    # [CH-020] Lê Ngọc Mai - CSKH sau mua & chào lô nhang mới (Đang tư vấn)
    ('[CH-020]', 'woocommerce_cod', '2026-12-01 15:10:00', U_AN, 'need_followup',
     'CSKH hỏi thăm trải nghiệm đơn hàng COD trước và gửi thông tin lô nhang trầm mới.'),

    # [CH-021] Phạm Hoàng Nam - Tái đặt hàng đại lý đợt 2 (Đã gửi báo giá)
    ('[CH-021]', 'website_form', '2026-12-01 16:40:00', U_AN, 'quoted',
     'Đại lý gửi danh sách tái nhập hàng đợt 2 qua Form Website và nhận báo giá mới.'),
    ('[CH-021]', 'store_hotline', '2026-12-06 09:20:00', U_AN, 'need_followup',
     'Gọi thống nhất lịch giao đợt 2, khách hẹn xác nhận số lượng cuối vào đầu tuần.'),
]

Interaction = env['th.crm.interaction'].sudo()
Lead = env['crm.lead'].sudo().with_context(active_test=False)

created = 0
skipped = 0
for code, channel, dt_str, uid, outcome, summary in SEED_ROWS:
    lead = Lead.search([('name', 'ilike', code)], limit=1)
    if not lead:
        raise RuntimeError(f'Không tìm thấy cơ hội chứa mã {code}')
    existing = Interaction.search([
        ('lead_id', '=', lead.id),
        ('channel', '=', channel),
        ('interaction_date', '=', dt_str),
        ('summary', '=', summary),
    ], limit=1)
    if existing:
        skipped += 1
        continue
    Interaction.create({
        'lead_id': lead.id,
        'channel': channel,
        'interaction_date': dt_str,
        'user_id': uid,
        'outcome': outcome,
        'summary': summary,
    })
    created += 1

env.cr.commit()
print(f'SEED_DONE created={created} skipped={skipped} total_in_db={Interaction.search_count([])}')
