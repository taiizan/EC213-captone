# -*- coding: utf-8 -*-
from odoo import api, fields, models


class ThCrmInteraction(models.Model):
    """Lưu lịch sử từng lượt tương tác đa kênh gắn với một cơ hội (crm.lead)."""

    _name = 'th.crm.interaction'
    _description = 'Lịch sử tương tác đa kênh'
    _order = 'interaction_date desc, id desc'

    # Liên kết nhiều-một về cơ hội kinh doanh gốc; xóa cơ hội sẽ tự xóa lịch sử đi kèm
    lead_id = fields.Many2one(
        comodel_name='crm.lead',
        string='Cơ hội / Đầu mối',
        required=True,
        ondelete='cascade',
        index=True,
    )

    # 4 kênh tiếp cận thực tế của Trầm Hương Thanh Hằng (không dùng Zalo OA)
    channel = fields.Selection(
        selection=[
            ('website_form', 'Form Website'),
            ('woocommerce_cod', 'Đơn hàng WooCommerce COD'),
            ('facebook', 'Fanpage Facebook'),
            ('store_hotline', 'Cửa hàng / Hotline'),
        ],
        string='Kênh tiếp cận',
        required=True,
        default='website_form',
        index=True,
    )

    # Thời điểm ghi nhận lượt tương tác, mặc định là thời điểm hiện tại
    interaction_date = fields.Datetime(
        string='Thời điểm tương tác',
        required=True,
        default=fields.Datetime.now,
    )

    # Nhân viên tư vấn thực hiện hoặc tiếp nhận lượt tương tác
    user_id = fields.Many2one(
        comodel_name='res.users',
        string='Nhân viên phụ trách',
        default=lambda self: self.env.user,
        index=True,
    )

    # Ghi chú ngắn gọn nội dung khách hỏi hoặc trao đổi
    summary = fields.Text(
        string='Nội dung tóm tắt',
        required=True,
    )

    # Kết quả sau lượt tương tác để nhân viên biết bước chăm sóc tiếp theo
    outcome = fields.Selection(
        selection=[
            ('interested', 'Quan tâm'),
            ('need_followup', 'Cần chăm sóc thêm'),
            ('quoted', 'Đã gửi báo giá'),
            ('no_response', 'Chưa phản hồi'),
        ],
        string='Kết quả',
        required=True,
        default='interested',
    )

    @api.depends('channel', 'lead_id.name')
    def _compute_display_name(self):
        """Tạo tên hiển thị ngắn gọn dạng '[Kênh] Tên cơ hội' trên giao diện Odoo."""
        channel_labels = dict(self._fields['channel'].selection)
        for rec in self:
            label = channel_labels.get(rec.channel, rec.channel or '')
            lead_name = rec.lead_id.name or 'Chưa gắn cơ hội'
            rec.display_name = f'[{label}] {lead_name}'
