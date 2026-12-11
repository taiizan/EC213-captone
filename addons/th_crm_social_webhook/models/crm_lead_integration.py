# -*- coding: utf-8 -*-
import base64
import hashlib
import hmac
import json
import logging
import re

from markupsafe import Markup, escape

from odoo import api, exceptions, fields, models
from odoo.http import request

_logger = logging.getLogger(__name__)


class CrmLeadWordPressIntegration(models.Model):
    """Mở rộng crm.lead để gắn lịch sử tương tác đa kênh và xử lý dữ liệu từ WordPress/WooCommerce."""

    _inherit = 'crm.lead'

    # Danh sách các lượt tương tác gắn với cơ hội hiện tại
    interaction_ids = fields.One2many(
        comodel_name='th.crm.interaction',
        inverse_name='lead_id',
        string='Lịch sử tương tác',
    )

    # Bộ đếm số lượt tương tác để hiển thị trên Smart Button ở đầu Form View
    interaction_count = fields.Integer(
        string='Số lượt tương tác',
        compute='_compute_interaction_count',
    )

    @api.depends('interaction_ids')
    def _compute_interaction_count(self):
        """Đếm số dòng trong interaction_ids của từng cơ hội."""
        for lead in self:
            lead.interaction_count = len(lead.interaction_ids)

    def action_view_interactions(self):
        """Mở danh sách lượt tương tác được lọc sẵn theo cơ hội đang xem."""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Lịch sử tương tác',
            'res_model': 'th.crm.interaction',
            'view_mode': 'list,form',
            'domain': [('lead_id', '=', self.id)],
            'context': {
                'default_lead_id': self.id,
                'default_user_id': self.user_id.id or self.env.uid,
            },
        }

    @api.model
    def _th_resolve_utm(self, source_name='', medium_name='', campaign_name=''):
        """Tìm hoặc tạo mới bản ghi UTM (Source, Medium, Campaign) theo tên."""
        source_id = False
        medium_id = False
        campaign_id = False

        src_clean = (source_name or '').strip()
        if src_clean:
            UtmSource = self.env['utm.source'].sudo()
            rec = UtmSource.search([('name', '=ilike', src_clean)], limit=1)
            if not rec:
                rec = UtmSource.create({'name': src_clean})
            source_id = rec.id

        med_clean = (medium_name or '').strip()
        if med_clean:
            UtmMedium = self.env['utm.medium'].sudo()
            rec = UtmMedium.search([('name', '=ilike', med_clean)], limit=1)
            if not rec:
                rec = UtmMedium.create({'name': med_clean})
            medium_id = rec.id

        camp_clean = (campaign_name or '').strip()
        if camp_clean:
            UtmCampaign = self.env['utm.campaign'].sudo()
            rec = UtmCampaign.search([('name', '=ilike', camp_clean)], limit=1)
            if not rec:
                rec = UtmCampaign.create({'name': camp_clean})
            campaign_id = rec.id

        return source_id, medium_id, campaign_id

    @api.model
    def _th_normalize_phone_tail(self, phone):
        """Lấy 9 chữ số cuối của số điện thoại để so khớp khách hàng cũ (bỏ +84/0 đầu)."""
        digits = re.sub(r'\D+', '', phone or '')
        if len(digits) >= 9:
            return digits[-9:]
        return digits

    @api.model
    def _th_find_or_create_partner(self, name, email='', phone='', street='', city=''):
        """Tìm khách hàng theo email/SĐT (chỉ đọc, không sửa dữ liệu cũ) hoặc tạo mới res.partner."""
        Partner = self.env['res.partner'].sudo()
        email_clean = (email or '').strip().lower()
        phone_clean = (phone or '').strip()
        phone_tail = self._th_normalize_phone_tail(phone_clean)

        if email_clean:
            existing = Partner.search([('email', '=ilike', email_clean)], limit=1)
            if existing:
                return existing

        if phone_tail and len(phone_tail) >= 9:
            existing = Partner.search(
                ['|', ('phone', 'ilike', phone_tail), ('mobile', 'ilike', phone_tail)],
                limit=1,
            )
            if existing:
                return existing

        partner_vals = {
            'name': (name or email_clean or phone_clean or 'Khách hàng Website').strip(),
            'email': email_clean or False,
            'phone': phone_clean or False,
            'street': (street or '').strip() or False,
            'city': (city or '').strip() or False,
            'customer_rank': 1,
            'is_company': False,
        }
        return Partner.create(partner_vals)

    @api.model
    def _th_default_team_and_stage(self):
        """Lấy đội kinh doanh Khách Lẻ và giai đoạn đầu tiên trong Pipeline làm giá trị mặc định."""
        Team = self.env['crm.team'].sudo()
        team = Team.search([('name', 'ilike', 'Khách Lẻ')], limit=1) or Team.search([], limit=1)
        Stage = self.env['crm.stage'].sudo()
        stage = Stage.search([], order='sequence asc, id asc', limit=1)
        return (team.id if team else False), (stage.id if stage else False)

    @api.model
    def th_create_wp_iframe_lead(self, vals):
        """Tạo cơ hội crm.lead từ biểu mẫu /lead-form-wp và tự động ghi 1 dòng lịch sử tương tác."""
        contact_name = (vals.get('contact_name') or '').strip()
        phone = (vals.get('phone') or '').strip()
        email_from = (vals.get('email_from') or '').strip()
        product_group = (vals.get('product_group') or '').strip()
        notes = (vals.get('description') or '').strip()
        utm_source = (vals.get('utm_source') or 'Website_WP').strip() or 'Website_WP'
        utm_medium = (vals.get('utm_medium') or 'iframe_consult').strip() or 'iframe_consult'
        utm_campaign = (vals.get('utm_campaign') or '').strip()

        source_id, medium_id, campaign_id = self._th_resolve_utm(
            utm_source, utm_medium, utm_campaign
        )
        partner = self._th_find_or_create_partner(
            name=contact_name, email=email_from, phone=phone
        )
        team_id, stage_id = self._th_default_team_and_stage()

        if contact_name.startswith('['):
            suffix = f'Tư vấn {product_group}' if product_group else 'Đăng ký tư vấn Website'
            lead_name = f'{contact_name} - {suffix}'
        elif product_group:
            lead_name = f'Tư vấn {product_group} - {contact_name}'
        else:
            lead_name = f'Đăng ký tư vấn Website - {contact_name}'

        desc_parts = [
            f'<p><strong>Nguồn tiếp nhận:</strong> Biểu mẫu nhúng WordPress (/lead-form-wp)</p>',
            f'<p><strong>UTM:</strong> source={escape(utm_source)} | medium={escape(utm_medium)}'
            + (f' | campaign={escape(utm_campaign)}' if utm_campaign else '')
            + '</p>',
        ]
        if product_group:
            desc_parts.append(f'<p><strong>Nhóm sản phẩm quan tâm:</strong> {escape(product_group)}</p>')
        if notes:
            desc_parts.append(f'<p><strong>Nội dung yêu cầu:</strong><br/>{escape(notes)}</p>')

        lead = self.sudo().create({
            'name': lead_name,
            'type': 'opportunity',
            'partner_id': partner.id,
            'contact_name': contact_name,
            'email_from': email_from or False,
            'phone': phone or False,
            'team_id': team_id,
            'stage_id': stage_id,
            'source_id': source_id,
            'medium_id': medium_id,
            'campaign_id': campaign_id,
            'description': Markup(''.join(desc_parts)),
        })

        # Tự động ghi nhận 1 lượt tương tác kênh Form Website ngay khi tạo cơ hội
        summary_text = f'Khách gửi yêu cầu tư vấn qua Form Website ({product_group or "Chung"}).'
        if notes:
            summary_text = f'{summary_text} Ghi chú: {notes}'
        self.env['th.crm.interaction'].sudo().create({
            'lead_id': lead.id,
            'channel': 'website_form',
            'interaction_date': fields.Datetime.now(),
            'user_id': lead.user_id.id or self.env.uid,
            'outcome': 'interested',
            'summary': summary_text,
        })

        _logger.info(
            'Created CRM Opportunity #%s (%s) from /lead-form-wp (partner=%s, utm=%s/%s)',
            lead.id, lead.name, partner.id, utm_source, utm_medium,
        )
        return lead

    @api.model
    def _th_verify_wc_signature(self, raw_body, signature_header, secret):
        """Kiểm tra chữ ký HMAC-SHA256 từ header X-WC-Webhook-Signature của WooCommerce."""
        if not secret or not signature_header:
            return False
        digest = hmac.new(secret.encode('utf-8'), raw_body, hashlib.sha256).digest()
        expected = base64.b64encode(digest).decode('ascii')
        return hmac.compare_digest(expected, signature_header.strip())

    @api.model
    def th_process_woo_order_webhook_from_request(self):
        """Điểm vào xử lý HTTP request từ Webhook WooCommerce (bỏ qua ping, kiểm tra chữ ký)."""
        if not request:
            return {'status': 'no_request'}

        headers = request.httprequest.headers
        raw_body = request.httprequest.get_data() or b''
        wc_event = (headers.get('X-WC-Webhook-Event') or '').strip().lower()
        wc_topic = (headers.get('X-WC-Webhook-Topic') or '').strip().lower()
        wc_sig = (headers.get('X-WC-Webhook-Signature') or '').strip()
        wc_delivery = (headers.get('X-WC-Webhook-Delivery-ID') or '').strip()
        th_token = (headers.get('X-TH-Webhook-Token') or '').strip()

        # 1. Xử lý gói tin Ping khi WooCommerce kiểm tra kết nối ban đầu
        if wc_event == 'ping':
            _logger.info('WooCommerce webhook ping received (event=ping, delivery=%s)', wc_delivery)
            return {'status': 'ping_ok'}

        try:
            payload = json.loads(raw_body.decode('utf-8')) if raw_body else {}
        except Exception:
            if b'webhook_id=' in raw_body or not raw_body.strip():
                _logger.info('WooCommerce webhook initial form ping received: %s', raw_body[:120])
                return {'status': 'ping_ok'}
            raise exceptions.ValidationError('Invalid JSON payload in WooCommerce webhook request.')

        if not isinstance(payload, dict) or not payload.get('id'):
            _logger.info('WooCommerce webhook empty/non-order payload ignored (topic=%s)', wc_topic)
            return {'status': 'ping_ok'}

        # 2. Xác thực khóa bí mật lưu trong System Parameters (không hardcode trong mã nguồn)
        secret = (
            self.env['ir.config_parameter'].sudo().get_param('th_crm.woo_webhook_secret') or ''
        ).strip()
        sig_verified = False
        if secret:
            if wc_sig and self._th_verify_wc_signature(raw_body, wc_sig, secret):
                sig_verified = True
            elif th_token and hmac.compare_digest(secret, th_token):
                sig_verified = True
            else:
                _logger.warning(
                    'Rejected WooCommerce webhook order #%s: invalid signature/token (delivery=%s)',
                    payload.get('id'), wc_delivery,
                )
                raise exceptions.AccessDenied('Invalid WooCommerce webhook signature or token.')

        return self.th_process_woo_order_webhook(
            payload,
            delivery_id=wc_delivery,
            signature_verified=sig_verified,
        )

    @api.model
    def th_process_woo_order_webhook(self, payload, delivery_id='', signature_verified=False):
        """Chuyển đổi JSON đơn hàng WooCommerce thành res.partner, crm.lead và 1 dòng tương tác."""
        if not isinstance(payload, dict) or not payload.get('id'):
            return {'status': 'ignored_empty'}

        order_id = payload.get('id')
        order_number = str(payload.get('number') or order_id).strip()
        order_tag = f'[WC-#{order_number}]'

        # Chống tạo trùng cơ hội nếu WooCommerce gửi lại cùng một mã đơn
        existing_lead = self.sudo().with_context(active_test=False).search(
            [('name', 'ilike', order_tag)], limit=1
        )
        if existing_lead:
            _logger.info('WooCommerce order %s already synced to crm.lead #%s', order_tag, existing_lead.id)
            return {
                'status': 'already_exists',
                'lead_id': existing_lead.id,
                'partner_id': existing_lead.partner_id.id if existing_lead.partner_id else False,
            }

        billing = payload.get('billing') or {}
        shipping = payload.get('shipping') or {}

        first_name = (billing.get('first_name') or shipping.get('first_name') or '').strip()
        last_name = (billing.get('last_name') or shipping.get('last_name') or '').strip()
        if first_name and last_name:
            if last_name.startswith('[DEMO-A48]') and first_name.startswith('[DEMO-A48]'):
                clean_first = first_name.replace('[DEMO-A48]', '').strip()
                customer_name = f'{last_name} {clean_first}'.strip()
            elif last_name.startswith('[DEMO-A48]'):
                customer_name = f'{last_name} {first_name}'.strip()
            else:
                customer_name = f'{first_name} {last_name}'.strip()
        else:
            customer_name = (first_name or last_name or 'Khách hàng WooCommerce').strip()

        email = (billing.get('email') or '').strip()
        phone = (billing.get('phone') or shipping.get('phone') or '').strip()
        address_parts = [
            (shipping.get('address_1') or billing.get('address_1') or '').strip(),
            (shipping.get('address_2') or billing.get('address_2') or '').strip(),
        ]
        street = ', '.join([p for p in address_parts if p])
        city = (shipping.get('city') or billing.get('city') or '').strip()

        currency = (payload.get('currency') or 'VND').strip()
        try:
            total_amount = float(payload.get('total') or 0.0)
        except (TypeError, ValueError):
            total_amount = 0.0
        total_fmt = f'{int(round(total_amount)):,}'.replace(',', '.') + f' {currency}'

        payment_title = (
            payload.get('payment_method_title')
            or payload.get('payment_method')
            or 'Thanh toán khi nhận hàng (COD)'
        ).strip()
        order_status = (payload.get('status') or 'processing').strip()
        customer_note = (payload.get('customer_note') or '').strip()

        partner = self._th_find_or_create_partner(
            name=customer_name,
            email=email,
            phone=phone,
            street=street,
            city=city,
        )
        source_id, medium_id, _ = self._th_resolve_utm('Website_WP', 'WooCommerce', '')
        team_id, stage_id = self._th_default_team_and_stage()

        has_demo_prefix = (
            '[DEMO-A48]' in customer_name
            or '[DEMO-A48]' in customer_note
            or '[DEMO-A48]' in street
        )
        if has_demo_prefix:
            clean_customer = customer_name.replace('[DEMO-A48]', '').strip()
            lead_name = f'[DEMO-A48] Đơn COD {order_tag} - {clean_customer or customer_name}'
        else:
            lead_name = f'Đơn COD {order_tag} - {customer_name}'

        line_items = payload.get('line_items') or []
        item_rows = []
        for item in line_items:
            sku = (item.get('sku') or 'N/A').strip()
            item_name = (item.get('name') or 'Sản phẩm').strip()
            qty = item.get('quantity') or 1
            try:
                line_total = float(item.get('total') or 0.0)
                line_fmt = f'{int(round(line_total)):,}'.replace(',', '.') + f' {currency}'
            except (TypeError, ValueError):
                line_fmt = str(item.get('total') or '0')
            item_rows.append(
                f'<li><code>{escape(sku)}</code> - {escape(item_name)} x <strong>{escape(str(qty))}</strong> ({escape(line_fmt)})</li>'
            )

        items_html = '<ul>' + ''.join(item_rows) + '</ul>' if item_rows else '<p>(Không có dòng sản phẩm)</p>'
        full_address = ', '.join([p for p in [street, city] if p]) or '(Chưa cung cấp)'

        desc_html = Markup(
            f'<p><strong>Đơn hàng WooCommerce:</strong> #{escape(order_number)} (ID: {escape(str(order_id))}) | Trạng thái: {escape(order_status)}</p>'
            f'<p><strong>Phương thức thanh toán:</strong> {escape(payment_title)}</p>'
            f'<p><strong>Tổng tiền COD:</strong> {escape(total_fmt)}</p>'
            f'<p><strong>Nguồn UTM:</strong> Website_WP / WooCommerce</p>'
            f'<p><strong>Danh sách sản phẩm:</strong></p>{items_html}'
            f'<p><strong>Địa chỉ giao hàng:</strong> {escape(full_address)}</p>'
            + (f'<p><strong>Ghi chú khách hàng:</strong> {escape(customer_note)}</p>' if customer_note else '')
            + f'<p><strong>Xác thực Webhook:</strong> '
            + ('Hợp lệ (HMAC-SHA256)' if signature_verified else 'Nội bộ')
            + (f' | Delivery ID: {escape(delivery_id)}' if delivery_id else '')
            + '</p>'
        )

        lead = self.sudo().create({
            'name': lead_name,
            'type': 'opportunity',
            'partner_id': partner.id,
            'contact_name': customer_name,
            'email_from': email or False,
            'phone': phone or False,
            'expected_revenue': total_amount,
            'team_id': team_id,
            'stage_id': stage_id,
            'source_id': source_id,
            'medium_id': medium_id,
            'description': desc_html,
        })

        # Tự động ghi nhận 1 lượt tương tác kênh WooCommerce COD khi nhận đơn hàng mới
        self.env['th.crm.interaction'].sudo().create({
            'lead_id': lead.id,
            'channel': 'woocommerce_cod',
            'interaction_date': fields.Datetime.now(),
            'user_id': lead.user_id.id or self.env.uid,
            'outcome': 'quoted',
            'summary': f'Tiếp nhận đơn hàng WooCommerce COD #{order_number} (tổng {total_fmt}).',
        })

        _logger.info(
            'Synced WooCommerce order %s -> crm.lead #%s (partner=%s, total=%s %s)',
            order_tag, lead.id, partner.id, total_amount, currency,
        )
        return {
            'status': 'created',
            'lead_id': lead.id,
            'partner_id': partner.id,
            'order_number': order_number,
        }

    @api.model
    def _th_handle_wp_form_webhook(self, payload=None):
        """Nhận JSON Form Liên Hệ WordPress từ Rule On webhook -> tạo crm.lead Source='Website WordPress' (A8a)."""
        if payload is None and request:
            raw = request.httprequest.get_data(as_text=True) or '{}'
            try:
                payload = json.loads(raw)
            except Exception:
                payload = dict(request.params or {})
        data = payload if isinstance(payload, dict) else {}
        contact_name = (data.get('name') or data.get('contact_name') or 'Khách hàng Website').strip()
        email = (data.get('email') or data.get('email_from') or '').strip().lower()
        phone = (data.get('phone') or '').strip()
        product_group = (data.get('product_group') or '').strip()
        description = (data.get('description') or data.get('message') or '').strip()

        # Tìm hoặc tạo khách hàng không trùng email (A8c)
        partner = self._th_find_or_create_partner(contact_name, email=email, phone=phone)
        source_id, medium_id, _ = self._th_resolve_utm(
            source_name='Website WordPress', medium_name='webhook_form'
        )

        # Phân luồng Sales Team theo nội dung hỏi mua sỉ hay lẻ
        Team = self.env['crm.team'].sudo()
        text_lower = f'{product_group} {description}'.lower()
        if 'sỉ' in text_lower or 'đại lý' in text_lower or 'b2b' in text_lower:
            team = Team.search([('name', 'ilike', 'Sỉ')], limit=1)
        else:
            team = Team.search([('name', 'ilike', 'Lẻ')], limit=1)
        if not team:
            team = Team.search([], limit=1)

        lead_title = f"[WP-Form] {product_group or 'Tư vấn trầm hương'} - {contact_name}"
        lead = self.sudo().create({
            'name': lead_title,
            'type': 'lead',
            'partner_id': partner.id,
            'contact_name': contact_name,
            'email_from': email or False,
            'phone': phone or False,
            'source_id': source_id,
            'medium_id': medium_id,
            'team_id': team.id if team else False,
            'description': description or 'Khách hàng gửi biểu mẫu tư vấn trên Website WordPress.',
        })
        self.env['th.crm.interaction'].sudo().create({
            'lead_id': lead.id,
            'channel': 'website_form',
            'interaction_date': fields.Datetime.now(),
            'user_id': lead.user_id.id or self.env.uid,
            'outcome': 'interested',
            'summary': f'Tiếp nhận Lead từ Form WordPress ({product_group or "Chung"}).',
        })
        _logger.info('Created crm.lead #%s from WP Form webhook (Source=Website WordPress)', lead.id)
        return lead
