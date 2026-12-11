# -*- coding: utf-8 -*-
import hashlib
import hmac
import logging
import re
import time

from odoo import exceptions, http
from odoo.http import request

_logger = logging.getLogger(__name__)

# Chỉ cho phép nhúng iframe /lead-form-wp từ đúng tên miền shop WordPress và localhost
ALLOWED_FRAME_ANCESTORS = (
    "frame-ancestors 'self' http://localhost:8080 http://127.0.0.1:8080 https://shop.tramhuongthanhhang.me"
)
TOKEN_TTL_SECONDS = 7200  # Thời hạn token biểu mẫu là 2 giờ
EMAIL_RE = re.compile(r'^[^@\s]+@[^@\s]+\.[^@\s]+$')


class ThLeadFormAndWebhookController(http.Controller):
    """Controller phục vụ biểu mẫu nhúng /lead-form-wp và endpoint Webhook WooCommerce."""

    def _get_form_secret(self):
        """Lấy khóa bí mật của database để ký token chống gửi form giả mạo."""
        return (
            request.env['ir.config_parameter'].sudo().get_param('database.secret')
            or 'th-lead-form-wp-secret'
        )

    def _generate_form_token(self):
        """Sinh token dạng '<timestamp>.<chữ ký HMAC>' gắn vào biểu mẫu HTML."""
        ts = str(int(time.time()))
        secret = self._get_form_secret().encode('utf-8')
        sig = hmac.new(secret, f'lead-form-wp:{ts}'.encode('utf-8'), hashlib.sha256).hexdigest()
        return f'{ts}.{sig}'

    def _verify_form_token(self, token):
        """Kiểm tra token biểu mẫu còn hạn và đúng chữ ký HMAC."""
        if not token or '.' not in token:
            return False
        ts_str, sig = token.split('.', 1)
        if not ts_str.isdigit():
            return False
        ts = int(ts_str)
        now = int(time.time())
        if now - ts > TOKEN_TTL_SECONDS or ts - now > 300:
            return False
        secret = self._get_form_secret().encode('utf-8')
        expected = hmac.new(secret, f'lead-form-wp:{ts_str}'.encode('utf-8'), hashlib.sha256).hexdigest()
        return hmac.compare_digest(expected, sig)

    def _apply_iframe_headers(self, response):
        """Gắn header CSP frame-ancestors để WordPress nhúng được iframe /lead-form-wp."""
        response.headers.pop('X-Frame-Options', None)
        response.headers['Content-Security-Policy'] = ALLOWED_FRAME_ANCESTORS
        response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'
        response.headers['X-Content-Type-Options'] = 'nosniff'
        return response

    @http.route(
        ['/lead-form-wp'],
        type='http',
        auth='public',
        website=True,
        methods=['GET'],
        csrf=False,
        save_session=False,
    )
    def lead_form_wp_get(self, **kwargs):
        """Hiển thị trang biểu mẫu đăng ký tư vấn để nhúng vào trang Liên hệ WordPress."""
        qcontext = {
            'submitted': False,
            'error_msg': '',
            'created_lead_name': '',
            'th_form_token': self._generate_form_token(),
            'utm_source': (kwargs.get('utm_source') or 'Website WordPress').strip(),
            'utm_medium': (kwargs.get('utm_medium') or 'iframe_consult').strip(),
            'utm_campaign': (kwargs.get('utm_campaign') or '').strip(),
            'form_values': {},
        }
        response = request.render('th_crm_social_webhook.th_lead_form_wp_template', qcontext)
        return self._apply_iframe_headers(response)

    @http.route(
        ['/lead-form-wp/submit'],
        type='http',
        auth='public',
        website=True,
        methods=['POST'],
        csrf=False,
        save_session=False,
    )
    def lead_form_wp_submit(self, **post):
        """Nhận dữ liệu POST từ biểu mẫu, kiểm tra hợp lệ và tạo crm.lead + lịch sử tương tác."""
        utm_source = (post.get('utm_source') or 'Website WordPress').strip() or 'Website WordPress'
        utm_medium = (post.get('utm_medium') or 'iframe_consult').strip() or 'iframe_consult'
        utm_campaign = (post.get('utm_campaign') or '').strip()

        form_values = {
            'contact_name': (post.get('contact_name') or '').strip(),
            'phone': (post.get('phone') or '').strip(),
            'email_from': (post.get('email_from') or '').strip(),
            'product_group': (post.get('product_group') or '').strip(),
            'description': (post.get('description') or '').strip(),
        }

        # Bẫy honeypot chặn bot tự động điền trường ẩn
        if (post.get('website_url_hp') or '').strip():
            qcontext = {
                'submitted': True,
                'error_msg': '',
                'created_lead_name': '',
                'th_form_token': self._generate_form_token(),
                'utm_source': utm_source,
                'utm_medium': utm_medium,
                'utm_campaign': utm_campaign,
                'form_values': {},
            }
            response = request.render('th_crm_social_webhook.th_lead_form_wp_template', qcontext)
            return self._apply_iframe_headers(response)

        error_msg = ''
        if not self._verify_form_token(post.get('th_form_token')):
            error_msg = 'Phiên biểu mẫu đã hết hạn. Vui lòng thử gửi lại.'
        elif not form_values['contact_name'] or not form_values['phone'] or not form_values['email_from']:
            error_msg = 'Vui lòng điền đầy đủ Họ và tên, Số điện thoại và Email.'
        elif not EMAIL_RE.match(form_values['email_from']):
            error_msg = 'Địa chỉ Email chưa đúng định dạng. Vui lòng kiểm tra lại.'

        submitted = False
        created_lead_name = ''
        if not error_msg:
            try:
                lead = request.env['crm.lead'].sudo().th_create_wp_iframe_lead({
                    **form_values,
                    'utm_source': utm_source,
                    'utm_medium': utm_medium,
                    'utm_campaign': utm_campaign,
                })
                submitted = True
                created_lead_name = lead.name
                form_values = {}
            except Exception as exc:
                _logger.exception('Failed to create crm.lead from /lead-form-wp/submit: %s', exc)
                error_msg = 'Không thể ghi nhận yêu cầu lúc này. Quý khách vui lòng thử lại sau.'

        qcontext = {
            'submitted': submitted,
            'error_msg': error_msg,
            'created_lead_name': created_lead_name,
            'th_form_token': self._generate_form_token(),
            'utm_source': utm_source,
            'utm_medium': utm_medium,
            'utm_campaign': utm_campaign,
            'form_values': form_values,
        }
        response = request.render('th_crm_social_webhook.th_lead_form_wp_template', qcontext)
        return self._apply_iframe_headers(response)

    @http.route(
        ['/api/th/webhook/woo-order'],
        type='http',
        auth='public',
        methods=['POST'],
        csrf=False,
        save_session=False,
    )
    def woo_order_webhook_endpoint(self, **kwargs):
        """Endpoint HTTP nhận Webhook đơn hàng mới từ WooCommerce và trả JSON kết quả."""
        try:
            result = request.env['crm.lead'].sudo().th_process_woo_order_webhook_from_request()
            return request.make_json_response(result, status=200)
        except exceptions.AccessDenied as exc:
            return request.make_json_response({'status': 'unauthorized', 'error': str(exc)}, status=401)
        except exceptions.ValidationError as exc:
            return request.make_json_response({'status': 'bad_request', 'error': str(exc)}, status=400)
        except Exception as exc:
            _logger.exception('Error in /api/th/webhook/woo-order: %s', exc)
            return request.make_json_response({'status': 'error', 'error': 'Internal server error'}, status=500)
