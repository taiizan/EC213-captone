# -*- coding: utf-8 -*-
from datetime import timedelta
from odoo import api, fields, models, tools


class ThCrmChannelReport(models.Model):
    """Báo cáo SQL View tổng hợp hiệu quả chuyển đổi theo từng Kênh tiếp cận."""

    _name = 'th.crm.channel.report'
    _description = 'Báo cáo Hiệu quả theo Kênh tiếp cận'
    _auto = False  # Không tạo bảng vật lý; dữ liệu lấy trực tiếp từ PostgreSQL View
    _order = 'interaction_count desc'

    # 4 kênh tiếp cận thực tế giống hệt model th.crm.interaction
    channel = fields.Selection(
        selection=[
            ('website_form', 'Form Website'),
            ('woocommerce_cod', 'Đơn hàng WooCommerce COD'),
            ('facebook', 'Fanpage Facebook'),
            ('store_hotline', 'Cửa hàng / Hotline'),
        ],
        string='Kênh tiếp cận',
        readonly=True,
    )
    interaction_count = fields.Integer(string='Tổng lượt tương tác', readonly=True)
    lead_count = fields.Integer(string='Tổng cơ hội', readonly=True)
    won_count = fields.Integer(string='Cơ hội Won', readonly=True)
    lost_count = fields.Integer(string='Cơ hội Lost', readonly=True)
    win_rate = fields.Float(string='Tỷ lệ chốt (%)', readonly=True, aggregator='avg')
    expected_revenue = fields.Float(string='Doanh thu kỳ vọng (VND)', readonly=True)

    def init(self):
        """Khởi tạo hoặc cập nhật SQL View th_crm_channel_report khi cài đặt/nâng cấp module."""
        tools.drop_view_if_exists(self.env.cr, self._table)
        self.env.cr.execute(f"""
            CREATE OR REPLACE VIEW {self._table} AS (
                WITH channel_leads AS (
                    SELECT DISTINCT
                        i.channel,
                        l.id AS lead_id,
                        COALESCE(l.expected_revenue, 0) AS expected_revenue,
                        CASE WHEN s.is_won IS TRUE AND l.active IS TRUE THEN 1 ELSE 0 END AS is_won_flag,
                        CASE WHEN l.active IS FALSE AND COALESCE(l.probability, 0) = 0 THEN 1 ELSE 0 END AS is_lost_flag
                    FROM th_crm_interaction i
                    JOIN crm_lead l ON l.id = i.lead_id
                    LEFT JOIN crm_stage s ON s.id = l.stage_id
                ),
                channel_interactions AS (
                    SELECT channel, COUNT(id) AS interaction_count
                    FROM th_crm_interaction
                    GROUP BY channel
                )
                SELECT
                    ROW_NUMBER() OVER (ORDER BY ci.channel) AS id,
                    ci.channel AS channel,
                    ci.interaction_count AS interaction_count,
                    COUNT(cl.lead_id) AS lead_count,
                    COALESCE(SUM(cl.is_won_flag), 0) AS won_count,
                    COALESCE(SUM(cl.is_lost_flag), 0) AS lost_count,
                    CASE
                        WHEN COUNT(cl.lead_id) > 0 THEN
                            ROUND((SUM(cl.is_won_flag)::numeric / COUNT(cl.lead_id)::numeric) * 100, 2)
                        ELSE 0
                    END AS win_rate,
                    COALESCE(SUM(cl.expected_revenue), 0) AS expected_revenue
                FROM channel_interactions ci
                LEFT JOIN channel_leads cl ON cl.channel = ci.channel
                GROUP BY ci.channel, ci.interaction_count
            )
        """)

    @api.model
    def get_dashboard_data(self, period='all', team_id=False):
        """Tổng hợp 4 KPI + biểu đồ Đội KD + Kênh tiếp cận cho Dashboard B8.2 theo bộ lọc Thời gian & Sales Team."""
        now = fields.Datetime.now()
        date_from = False
        if period == '30d':
            date_from = now - timedelta(days=30)
        elif period == '90d':
            date_from = now - timedelta(days=90)
        elif period == 'year':
            date_from = now.replace(month=1, day=1, hour=0, minute=0, second=0)

        # 1. Lọc cơ hội & đơn bán theo bộ lọc Thời gian và Đội Kinh Doanh
        lead_dom = []
        order_dom = [('state', 'in', ['sale', 'done'])]
        inter_dom = []
        if date_from:
            lead_dom.append(('create_date', '>=', date_from))
            order_dom.append(('date_order', '>=', date_from))
            inter_dom.append(('interaction_date', '>=', date_from))
        if team_id:
            tid = int(team_id)
            lead_dom.append(('team_id', '=', tid))
            order_dom.append(('team_id', '=', tid))
            inter_dom.append(('lead_id.team_id', '=', tid))

        leads = self.env['crm.lead'].with_context(active_test=False).search(lead_dom)
        orders = self.env['sale.order'].search(order_dom)
        interactions = self.env['th.crm.interaction'].search(inter_dom)

        won_count = sum(1 for l in leads if l.active and l.stage_id.is_won)
        total_opps = len(leads)
        win_rate = round((won_count / total_opps) * 100, 1) if total_opps else 0.0
        confirmed_revenue = sum(orders.mapped('amount_total'))

        # 2. Thống kê theo từng Đội Kinh Doanh để vẽ biểu đồ cột ngang
        teams = self.env['crm.team'].search([])
        by_team = []
        max_rev = 1.0
        for t in teams:
            if team_id and t.id != int(team_id):
                continue
            t_leads = leads.filtered(lambda l: l.team_id.id == t.id)
            t_orders = orders.filtered(lambda o: o.team_id.id == t.id)
            rev = sum(t_orders.mapped('amount_total'))
            max_rev = max(max_rev, rev)
            by_team.append({
                'name': t.name,
                'opp_count': len(t_leads),
                'won_count': sum(1 for l in t_leads if l.active and l.stage_id.is_won),
                'revenue': rev,
            })
        for row in by_team:
            row['pct'] = round((row['revenue'] / max_rev) * 100, 1) if max_rev else 0

        # 3. Thống kê hiệu quả theo 4 Kênh tiếp cận
        channel_labels = dict(self._fields['channel'].selection)
        by_channel = []
        for code, label in channel_labels.items():
            ch_inters = interactions.filtered(lambda i: i.channel == code)
            ch_leads = ch_inters.mapped('lead_id')
            ch_won = sum(1 for l in ch_leads if l.active and l.stage_id.is_won)
            ch_cnt = len(ch_leads)
            by_channel.append({
                'label': label,
                'interactions': len(ch_inters),
                'leads': ch_cnt,
                'won': ch_won,
                'win_rate': round((ch_won / ch_cnt) * 100, 1) if ch_cnt else 0.0,
                'revenue': sum(ch_leads.mapped('expected_revenue')),
            })

        return {
            'kpis': {
                'total_opps': total_opps,
                'won_count': won_count,
                'win_rate': win_rate,
                'confirmed_revenue': confirmed_revenue,
                'total_interactions': len(interactions),
            },
            'by_team': by_team,
            'by_channel': by_channel,
            'teams': [{'id': t.id, 'name': t.name} for t in teams],
        }
