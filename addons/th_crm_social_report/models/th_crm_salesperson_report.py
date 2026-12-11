# -*- coding: utf-8 -*-
from odoo import fields, models, tools


class ThCrmSalespersonReport(models.Model):
    """Báo cáo SQL View tổng hợp hiệu suất tư vấn và chuyển đổi theo từng Nhân viên."""

    _name = 'th.crm.salesperson.report'
    _description = 'Báo cáo Hiệu suất theo Nhân viên tư vấn'
    _auto = False  # Không tạo bảng vật lý; dữ liệu đọc trực tiếp từ PostgreSQL View
    _order = 'interaction_count desc'

    user_id = fields.Many2one('res.users', string='Nhân viên tư vấn', readonly=True)
    interaction_count = fields.Integer(string='Tổng lượt tương tác', readonly=True)
    lead_count = fields.Integer(string='Tổng cơ hội', readonly=True)
    won_count = fields.Integer(string='Cơ hội Won', readonly=True)
    lost_count = fields.Integer(string='Cơ hội Lost', readonly=True)
    win_rate = fields.Float(string='Tỷ lệ chốt (%)', readonly=True, aggregator='avg')
    avg_interactions_per_lead = fields.Float(
        string='Tương tác TB / Cơ hội',
        readonly=True,
        aggregator='avg',
    )

    def init(self):
        """Khởi tạo hoặc cập nhật SQL View th_crm_salesperson_report khi cài đặt/nâng cấp module."""
        tools.drop_view_if_exists(self.env.cr, self._table)
        self.env.cr.execute(f"""
            CREATE OR REPLACE VIEW {self._table} AS (
                -- Bước 1: Gom các cơ hội duy nhất mà mỗi nhân viên đã tham gia tương tác
                WITH user_leads AS (
                    SELECT DISTINCT
                        i.user_id,
                        l.id AS lead_id,
                        CASE
                            WHEN s.is_won IS TRUE AND l.active IS TRUE THEN 1
                            ELSE 0
                        END AS is_won_flag,
                        CASE
                            WHEN l.active IS FALSE AND COALESCE(l.probability, 0) = 0 THEN 1
                            ELSE 0
                        END AS is_lost_flag
                    FROM th_crm_interaction i
                    JOIN crm_lead l ON l.id = i.lead_id
                    LEFT JOIN crm_stage s ON s.id = l.stage_id
                    WHERE i.user_id IS NOT NULL
                ),
                -- Bước 2: Đếm tổng số lượt tương tác của từng nhân viên
                user_interactions AS (
                    SELECT
                        user_id,
                        COUNT(id) AS interaction_count
                    FROM th_crm_interaction
                    WHERE user_id IS NOT NULL
                    GROUP BY user_id
                )
                -- Bước 3: Tính tỷ lệ chốt (%) và số lượt tương tác trung bình trên mỗi cơ hội
                SELECT
                    ROW_NUMBER() OVER (ORDER BY ui.user_id) AS id,
                    ui.user_id AS user_id,
                    ui.interaction_count AS interaction_count,
                    COUNT(ul.lead_id) AS lead_count,
                    COALESCE(SUM(ul.is_won_flag), 0) AS won_count,
                    COALESCE(SUM(ul.is_lost_flag), 0) AS lost_count,
                    CASE
                        WHEN COUNT(ul.lead_id) > 0 THEN
                            ROUND((SUM(ul.is_won_flag)::numeric / COUNT(ul.lead_id)::numeric) * 100, 2)
                        ELSE 0
                    END AS win_rate,
                    CASE
                        WHEN COUNT(ul.lead_id) > 0 THEN
                            ROUND(ui.interaction_count::numeric / COUNT(ul.lead_id)::numeric, 2)
                        ELSE 0
                    END AS avg_interactions_per_lead
                FROM user_interactions ui
                LEFT JOIN user_leads ul ON ul.user_id = ui.user_id
                GROUP BY ui.user_id, ui.interaction_count
            )
        """)
