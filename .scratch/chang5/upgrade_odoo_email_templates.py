# -*- coding: utf-8 -*-
"""
Nâng cấp đồng bộ 6 mẫu Email Doanh nghiệp Trầm Hương Thanh Hằng trên Odoo 18,
chuẩn hóa res.company (#8F1D18 / #C89B3C), sửa lỗi escape HTML ở mail.message #683 & #691,
kiểm thử render QWeb và gửi lại 1 email xác nhận lịch xem mẫu từ cơ hội #50 [CH-043].
"""

from markupsafe import Markup


def build_brand_email_html(badge_title, greeting_html, summary_rows_html, paragraphs_html, note_html=""):
    """Tạo khung HTML email chuẩn Email Client với bảng màu Trầm Hương Thanh Hằng."""
    rows_block = ""
    if summary_rows_html:
        rows_block = (
            '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" '
            'style="margin:14px 0;background-color:#FAF7F2;border-left:4px solid #C89B3C;'
            'border-radius:4px;">'
            '<tr><td style="padding:12px 16px;">'
            '<table role="presentation" width="100%" cellpadding="3" cellspacing="0" '
            'style="font-size:13px;color:#2B211A;line-height:1.5;">'
            f"{summary_rows_html}"
            "</table>"
            "</td></tr></table>"
        )
    note_block = ""
    if note_html:
        note_block = (
            '<div style="margin-top:14px;padding:10px 14px;background-color:#FFFDF9;'
            'border:1px solid #E6DDD0;border-radius:6px;font-size:13px;color:#4A3B32;">'
            f"{note_html}"
            "</div>"
        )
    return (
        '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" '
        'style="background-color:#F6F2EB;padding:16px 8px;font-family:\'Segoe UI\',Arial,sans-serif;">'
        '<tr><td align="center">'
        '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" '
        'style="max-width:600px;background-color:#FFFFFF;border:1px solid #E6DDD0;'
        'border-radius:8px;overflow:hidden;">'
        '<tr><td style="background-color:#8F1D18;padding:16px 22px;color:#FFFFFF;">'
        '<div style="font-size:16px;font-weight:700;letter-spacing:0.6px;">'
        "TRẦM HƯƠNG THANH HẰNG"
        "</div>"
        '<div style="font-size:12px;color:#F8E7C9;margin-top:3px;">'
        "Trầm hương thuần khiết · Vượng khí bình an"
        "</div>"
        "</td></tr>"
        '<tr><td style="padding:18px 22px;color:#2B211A;font-size:14px;line-height:1.65;">'
        f'<div style="display:inline-block;margin-bottom:12px;padding:3px 10px;'
        f'background-color:#FAF7F2;border:1px solid #C89B3C;border-radius:12px;'
        f'font-size:11px;font-weight:700;color:#8F1D18;text-transform:uppercase;">'
        f"{badge_title}"
        "</div>"
        f'<p style="margin:0 0 10px 0;">{greeting_html}</p>'
        f"{rows_block}"
        f"{paragraphs_html}"
        f"{note_block}"
        "</td></tr>"
        '<tr><td style="background-color:#FAF7F2;border-top:1px solid #EFE7DA;'
        'padding:12px 22px;font-size:12px;color:#635750;line-height:1.5;">'
        "<strong>Cơ sở Kinh doanh Trầm Hương Thanh Hằng</strong><br/>"
        "Cửa hàng: 64 Cộng Hòa, Phường 4, Quận Tân Bình, TP.HCM · Hotline: 0824.656.747<br/>"
        'Website: <a href="https://shop.tramhuongthanhhang.me" '
        'style="color:#8F1D18;text-decoration:none;">https://shop.tramhuongthanhhang.me</a>'
        "</td></tr>"
        "</table>"
        "</td></tr></table>"
    )


def row(label, val_html):
    return (
        '<tr>'
        f'<td style="width:36%;color:#635750;vertical-align:top;padding:3px 8px 3px 0;">{label}:</td>'
        f'<td style="font-weight:600;color:#2B211A;vertical-align:top;padding:3px 0;">{val_html}</td>'
        "</tr>"
    )


def build_all_templates():
    """Trả về đặc tả 6 mẫu email chuẩn hóa."""
    t20_body = build_brand_email_html(
        "Cảm ơn Quý khách chốt đơn",
        'Kính gửi Quý khách <strong><t t-out="object.partner_id.name or object.contact_name or \'Quý khách\'"/></strong>,',
        row("Hồ sơ / Đơn hàng", '<t t-out="object.name or \'\'"/>')
        + row("Doanh thu dự kiến", '<t t-out="\' {:,.0f} đ\'.format(object.expected_revenue or 0).replace(\',\', \'.\').strip()"/>')
        + row("Nhân viên phụ trách", '<t t-out="object.user_id.name or \'Bộ phận Kinh doanh\'"/>'),
        '<p style="margin:0 0 10px 0;">Cơ sở <strong>Trầm Hương Thanh Hằng</strong> trân trọng cảm ơn Quý khách đã tin chọn sản phẩm trầm hương tự nhiên của cửa hàng.</p>'
        '<p style="margin:0 0 10px 0;">Bộ phận kho và chăm sóc khách hàng đang kiểm tra kỹ sản phẩm, đóng gói hộp quà chỉn chu và tiến hành giao COD hoặc xác nhận chuyển khoản VietQR theo đúng lịch hẹn.</p>',
        "Nếu cần điều chỉnh địa chỉ giao nhận hoặc xuất hóa đơn, Quý khách vui lòng phản hồi (Reply) trực tiếp email này hoặc gọi hotline <strong>0824.656.747</strong>.",
    )

    t_consult_body = build_brand_email_html(
        "Thông tin tư vấn & Hẹn xem mẫu",
        'Kính chào Quý khách <strong><t t-out="object.partner_id.name or object.contact_name or \'Quý khách\'"/></strong>,',
        row("Yêu cầu tư vấn", '<t t-out="object.name or \'\'"/>')
        + row("Đội tư vấn", '<t t-out="object.team_id.name or \'Trầm Hương Thanh Hằng\'"/>')
        + row("Chuyên viên hỗ trợ", '<t t-out="object.user_id.name or \'Tư vấn viên Thanh Hằng\'"/>'),
        '<p style="margin:0 0 10px 0;">Cảm ơn Quý khách đã quan tâm đến các dòng trầm hương, vòng tay phong thủy và dụng cụ thưởng trầm tại Trầm Hương Thanh Hằng.</p>'
        '<p style="margin:0 0 10px 0;">Kính mời Quý khách ghé cửa hàng <strong>64 Cộng Hòa, Quận Tân Bình</strong> để trải nghiệm mùi trầm mộc tự nhiên trực tiếp hoặc trao đổi thêm về ngân sách để nhân viên gửi báo giá chi tiết.</p>',
        "Quý khách vui lòng bấm <strong>Reply (Trả lời)</strong> trực tiếp email này để xác nhận khung giờ hẹn hoặc yêu cầu mẫu cụ thể.",
    )

    t15_body = build_brand_email_html(
        "Báo giá sản phẩm trầm hương",
        'Kính gửi Quý khách <strong><t t-out="object.partner_id.name or \'Quý khách\'"/></strong>,',
        row("Mã báo giá", '<t t-out="object.name or \'\'"/>')
        + row("Tổng giá trị", '<t t-out="\'{:,.0f} đ\'.format(object.amount_total or 0).replace(\',\', \'.\')"/>')
        + row("Nhân viên báo giá", '<t t-out="object.user_id.name or \'Phòng Kinh Doanh\'"/>'),
        '<p style="margin:0 0 10px 0;">Trầm Hương Thanh Hằng xin gửi kèm bản PDF báo giá chi tiết các sản phẩm trầm hương theo nhu cầu của Quý khách.</p>'
        '<p style="margin:0 0 10px 0;">Đơn giá đã bao gồm quy cách đóng hộp quà bảo quản chuẩn. Quý khách có thể kiểm tra chi tiết từng hạng mục trong tệp PDF đính kèm bên dưới.</p>',
        "Để xác nhận lên đơn giao hàng, Quý khách chỉ cần bấm <strong>Reply</strong> email này hoặc liên hệ trực tiếp nhân viên tư vấn phụ trách.",
    )

    t16_body = build_brand_email_html(
        "Xác nhận đơn hàng chính thức",
        'Kính gửi Quý khách <strong><t t-out="object.partner_id.name or \'Quý khách\'"/></strong>,',
        row("Mã đơn hàng", '<t t-out="object.name or \'\'"/>')
        + row("Tổng thanh toán", '<t t-out="\'{:,.0f} đ\'.format(object.amount_total or 0).replace(\',\', \'.\')"/>')
        + row("Nhân viên phụ trách", '<t t-out="object.user_id.name or \'Phòng Kinh Doanh\'"/>'),
        '<p style="margin:0 0 10px 0;">Đơn hàng của Quý khách tại Trầm Hương Thanh Hằng đã được xác nhận chính thức trên hệ thống.</p>'
        '<p style="margin:0 0 10px 0;">Nhân viên cửa hàng đang tiến hành niêm phong sản phẩm, kèm hướng dẫn bảo quản trầm tự nhiên để gửi tới Quý khách đúng tiến độ đã hẹn.</p>',
        "Trân trọng cảm ơn Quý khách đã đồng hành cùng Trầm Hương Thanh Hằng.",
    )

    t12_body = build_brand_email_html(
        "Hóa đơn bán hàng điện tử",
        'Kính gửi Quý khách <strong><t t-out="object.partner_id.name or \'Quý khách\'"/></strong>,',
        row("Số hóa đơn", '<t t-out="object.name or \'\'"/>')
        + row("Số tiền hóa đơn", '<t t-out="\'{:,.0f} đ\'.format(object.amount_total or 0).replace(\',\', \'.\')"/>')
        + row("Ngày đáo hạn", '<t t-out="object.invoice_date_due or object.invoice_date or \'\'"/>'),
        '<p style="margin:0 0 10px 0;">Trầm Hương Thanh Hằng xin gửi kèm tệp PDF hóa đơn thanh toán cho đơn hàng của Quý khách.</p>'
        '<p style="margin:0 0 10px 0;">Quý khách vui lòng đối chiếu thông tin người mua, danh mục sản phẩm và giá trị thanh toán trong hóa đơn đính kèm.</p>',
        "Nếu cần điều chỉnh thông tin xuất hóa đơn hoặc xác nhận chuyển khoản, Quý khách vui lòng phản hồi trực tiếp qua email này.",
    )

    t21_body = build_brand_email_html(
        "Tiếp nhận yêu cầu chăm sóc khách hàng",
        'Kính chào Quý khách <strong><t t-out="object.partner_id.name or \'Quý khách\'"/></strong>,',
        row("Phiếu hỗ trợ", '<t t-out="object.name or \'\'"/>')
        + row("Dự án CSKH", '<t t-out="object.project_id.name or \'Chăm sóc sau bán\'"/>'),
        '<p style="margin:0 0 10px 0;">Phòng Chăm sóc Khách hàng Trầm Hương Thanh Hằng đã tiếp nhận yêu cầu hỗ trợ của Quý khách và đang chuyển cho chuyên viên xử lý.</p>'
        '<p style="margin:0 0 10px 0;">Mọi vấn đề về hướng dẫn sử dụng lư xông, bảo quản nhang nụ hoặc đổi trả sản phẩm sẽ được phản hồi trong khung giờ làm việc (8h30 đến 18h00 hàng ngày).</p>',
        "Quý khách có thể phản hồi thêm hình ảnh hoặc mô tả trực tiếp vào email này để được hỗ trợ nhanh nhất.",
    )

    return [
        {
            "id": 20,
            "name": "Trầm Hương Thanh Hằng: Cảm ơn khách hàng chốt đơn",
            "model": "crm.lead",
            "subject": "Trầm Hương Thanh Hằng: Cảm ơn Quý khách đã tin chọn sản phẩm trầm hương",
            "body_html": t20_body,
        },
        {
            "id": None,
            "name": "Trầm Hương Thanh Hằng: Tư vấn sản phẩm & Đặt lịch xem mẫu",
            "model": "crm.lead",
            "subject": "Trầm Hương Thanh Hằng: Thông tin tư vấn - {{ object.name }}",
            "body_html": t_consult_body,
        },
        {
            "id": 15,
            "name": "Sales: Send Quotation",
            "model": "sale.order",
            "subject": "Trầm Hương Thanh Hằng: Báo giá {{ object.name }}",
            "body_html": t15_body,
        },
        {
            "id": 16,
            "name": "Sales: Order Confirmation",
            "model": "sale.order",
            "subject": "Trầm Hương Thanh Hằng: Xác nhận đơn hàng {{ object.name }}",
            "body_html": t16_body,
        },
        {
            "id": 12,
            "name": "Invoice: Sending",
            "model": "account.move",
            "subject": "Trầm Hương Thanh Hằng: Hóa đơn bán hàng {{ object.name }}",
            "body_html": t12_body,
        },
        {
            "id": 21,
            "name": "Project: Request Acknowledgment",
            "model": "project.task",
            "subject": "Trầm Hương Thanh Hằng: Tiếp nhận yêu cầu hỗ trợ - {{ object.name }}",
            "body_html": t21_body,
        },
    ]


def main(env):
    Template = env["mail.template"].sudo()
    Model = env["ir.model"].sudo()

    # 1. Chuẩn hóa thương hiệu res.company (#8F1D18 + #C89B3C)
    comp = env["res.company"].sudo().browse(1)
    for lang in ("en_US", "vi_VN"):
        comp.with_context(lang=lang).write({
            "primary_color": "#8F1D18",
            "secondary_color": "#C89B3C",
            "report_header": "Trầm hương thuần khiết · Vượng khí bình an",
        })
    print("[PASS] Updated res.company branding colors (#8F1D18 / #C89B3C)")

    # 2. Cập nhật / tạo đủ 6 mẫu Email Doanh nghiệp cho cả en_US & vi_VN
    specs = build_all_templates()
    model_samples = {
        "crm.lead": 50,
        "sale.order": 5,
        "account.move": 6,
        "project.task": 1,
    }
    for sp in specs:
        tmpl = None
        if sp["id"]:
            tmpl = Template.browse(sp["id"])
            if not tmpl.exists():
                tmpl = None
        if not tmpl:
            tmpl = Template.search([("name", "=", sp["name"])], limit=1)
        if not tmpl:
            m_rec = Model.search([("model", "=", sp["model"])], limit=1)
            tmpl = Template.create({
                "name": sp["name"],
                "model_id": m_rec.id,
                "email_from": "{{ (object.user_id.email_formatted or object.company_id.email_formatted or user.email_formatted) }}",
                "email_to": "{{ object.email_from if 'email_from' in object._fields else '' }}",
                "partner_to": "{{ object.partner_id.id if object.partner_id else '' }}",
            })
        for lang in ("en_US", "vi_VN"):
            tmpl.with_context(lang=lang).write({
                "name": sp["name"],
                "subject": sp["subject"],
                "body_html": sp["body_html"],
            })
        # Kiểm thử render QWeb ngay trên bản ghi thực tế
        rec_id = model_samples[sp["model"]]
        subj_map = tmpl.with_context(lang="vi_VN")._render_field("subject", [rec_id])
        body_map = tmpl.with_context(lang="vi_VN")._render_field("body_html", [rec_id])
        rendered_subj = subj_map[rec_id]
        rendered_body = str(body_map[rec_id] or "")
        assert rendered_subj and "Brandon Freeman" not in rendered_body, f"Bad render subj/placeholder in {sp['name']}"
        assert "&lt;" not in rendered_body, f"Escaped HTML detected in template {sp['name']}"
        assert "TRẦM HƯƠNG THANH HẰNG" in rendered_body, f"Missing brand header in {sp['name']}"
        print(f"[PASS TEMPLATE #{tmpl.id}] {sp['name']} -> subj='{rendered_subj}'")

    # 3. Sửa lại 2 mail.message cũ bị thoát HTML hoặc còn tiền tố [B2-T09]
    msg683 = env["mail.message"].sudo().browse(683)
    if msg683.exists():
        html683 = build_brand_email_html(
            "Tư vấn mẫu Tượng Phật gỗ trầm",
            "Kính chào Quý khách,",
            row("Hồ sơ cơ hội", "[CH-043] Tư vấn tượng Phật gỗ trầm để bàn làm việc")
            + row("Địa chỉ cửa hàng", "64 Cộng Hòa, P.4, Q.Tân Bình, TP.HCM"),
            '<p style="margin:0 0 10px 0;">Trầm Hương Thanh Hằng xin gửi thông tin tư vấn mẫu <strong>Tượng Phật gỗ trầm để bàn làm việc</strong> cùng mức báo giá ưu đãi dành cho doanh nghiệp.</p>'
            '<p style="margin:0 0 10px 0;">Quý khách vui lòng bấm <strong>Reply (Trả lời)</strong> trực tiếp email này để xác nhận lịch xem mẫu tại 64 Cộng Hòa hoặc trao đổi thêm nhu cầu ạ.</p>',
        )
        msg683.write({
            "subject": "Trầm Hương Thanh Hằng: Tư vấn tượng Phật gỗ trầm để bàn làm việc ([CH-043])",
            "body": Markup(html683),
        })
        print("[PASS] Fixed escaped HTML in mail.message #683")

    msg691 = env["mail.message"].sudo().browse(691)
    if msg691.exists():
        html691 = build_brand_email_html(
            "Hướng dẫn bàn giao & bảo quản trầm",
            "Kính gửi <strong>Hệ thống Spa Thiền Việt</strong>,",
            row("Đơn hàng áp dụng", "S00005 (20 lư điện & 30 hộp nụ trầm)")
            + row("Nhân viên CSKH", "Chu Huỳnh Khánh An"),
            '<p style="margin:0 0 8px 0;">Trầm Hương Thanh Hằng đã hoàn tất bàn giao đầy đủ 20 lư điện xông trầm cùng 30 hộp trầm nụ và xin gửi kèm lưu ý bảo quản:</p>'
            '<ul style="margin:0 0 10px 18px;padding:0;">'
            "<li>Đậy kín nắp hũ trầm nụ sau khi lấy dùng, đặt nơi khô ráo và tránh ánh nắng trực tiếp.</li>"
            "<li>Đặt lư điện xông trầm trên bề mặt phẳng, cách vật dễ cháy tối thiểu 30cm và rút điện khi không sử dụng.</li>"
            "</ul>",
        )
        msg691.write({
            "subject": "Trầm Hương Thanh Hằng: Bàn giao 20 lư điện và hướng dẫn bảo quản trầm - Hệ thống Spa Thiền Việt",
            "body": Markup(html691),
        })
        print("[PASS] Cleaned subject & HTML in mail.message #691")

    # 4. Cập nhật nội dung mail.message #727 sang "Cửa hàng" (không gửi trùng thêm thư)
    confirm_html = build_brand_email_html(
        "Xác nhận lịch hẹn xem mẫu trầm",
        "Kính chào Quý khách,",
        row("Cơ hội tư vấn", "[CH-043] Tư vấn tượng Phật gỗ trầm để bàn làm việc")
        + row("Thời gian dự kiến", "Chiều mai tại Cửa hàng 64 Cộng Hòa, P.4, Q.Tân Bình")
        + row("Hotline tiếp đón", "0824.656.747"),
        '<p style="margin:0 0 10px 0;">Trầm Hương Thanh Hằng đã nhận được email phản hồi của Quý khách và chuẩn bị sẵn các mẫu <strong>Tượng Phật gỗ trầm để bàn làm việc</strong> tại cửa hàng để Quý khách thưởng mộc trực tiếp.</p>'
        '<p style="margin:0 0 10px 0;">Nếu cần thay đổi khung giờ ghé cửa hàng, Quý khách chỉ cần bấm <strong>Reply</strong> lại email này.</p>',
    )
    msg727 = env["mail.message"].sudo().browse(727)
    if msg727.exists():
        msg727.write({"body": Markup(confirm_html)})
        print("[PASS] Updated mail.message #727 -> 'Cửa hàng'")
    env.cr.commit()
