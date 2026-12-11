# -*- coding: utf-8 -*-
import json
import logging
from odoo import api, models
from odoo.http import request

_logger = logging.getLogger(__name__)


class SaleOrderWooWebhook(models.Model):
    """Xử lý Webhook đơn hàng WooCommerce để tạo đơn bán sale.order chuẩn tiêu chí A8b/A8c."""

    _inherit = 'sale.order'

    @api.model
    def _th_handle_woo_order_webhook(self, payload=None):
        """Nhận JSON đơn hàng WooCommerce từ Automation Rule On webhook và tạo sale.order."""
        if payload is None and request:
            raw = request.httprequest.get_data(as_text=True) or '{}'
            try:
                payload = json.loads(raw)
            except Exception:
                payload = {}
        data = payload if isinstance(payload, dict) else {}
        order_id = str(data.get('id') or data.get('number') or '').strip()
        if not order_id:
            _logger.warning('WooCommerce webhook thiếu id/number: %s', data)
            return self.env['sale.order']

        # Mã tham chiếu khách hàng bắt buộc dạng WC-<số đơn WooCommerce> (tiêu chí A8b)
        ref = f'WC-{order_id}'
        existing = self.sudo().search([('client_order_ref', '=', ref)], limit=1)
        if existing:
            return existing

        billing = data.get('billing') or {}
        full_name = ' '.join(
            p for p in [(billing.get('first_name') or '').strip(), (billing.get('last_name') or '').strip()] if p
        ) or 'Khách hàng WooCommerce'
        email = (billing.get('email') or '').strip().lower()
        phone = (billing.get('phone') or '').strip()
        street = (billing.get('address_1') or '').strip()
        city = (billing.get('city') or '').strip()

        # Tìm/tạo khách hàng dùng chung helper dedupe email để đảm bảo 0 trùng lặp (A8c)
        partner = self.env['crm.lead'].sudo()._th_find_or_create_partner(
            full_name, email=email, phone=phone, street=street, city=city
        )

        # Khớp dòng sản phẩm theo Internal Reference = SKU (default_code)
        Product = self.env['product.product'].sudo()
        order_lines = []
        for item in (data.get('line_items') or []):
            sku = (item.get('sku') or '').strip()
            qty = float(item.get('quantity') or 1)
            prod = Product.search([('default_code', '=ilike', sku)], limit=1) if sku else False
            if not prod and item.get('name'):
                prod = Product.search([('name', 'ilike', item.get('name'))], limit=1)
            if not prod:
                continue
            price = float(item.get('price') or prod.lst_price or 0.0)
            order_lines.append((0, 0, {
                'product_id': prod.id,
                'name': prod.display_name,
                'product_uom_qty': qty,
                'price_unit': price,
            }))

        # Mặc định gắn Đội Tư Vấn Khách Lẻ & VIP (id=4) hoặc đội đầu tiên
        Team = self.env['crm.team'].sudo()
        team = Team.search([('name', 'ilike', 'Lẻ')], limit=1) or Team.search([], limit=1)
        payment_title = (data.get('payment_method_title') or data.get('payment_method') or 'COD').strip()

        order = self.sudo().create({
            'partner_id': partner.id,
            'client_order_ref': ref,
            'origin': ref,
            'team_id': team.id if team else False,
            'note': f'Đơn hàng đồng bộ từ WooCommerce ({ref}) · Thanh toán: {payment_title}',
            'order_line': order_lines,
        })
        _logger.info('Created sale.order %s (%s) from WooCommerce webhook (%d lines)', order.name, ref, len(order_lines))
        return order
