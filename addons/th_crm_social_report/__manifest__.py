# -*- coding: utf-8 -*-
{
    'name': 'Trầm Hương Thanh Hằng - Báo cáo Tương tác & Chuyển đổi',
    'version': '18.0.1.1.0',
    'category': 'Sales/CRM',
    'summary': 'Dashboard 4 KPI, Báo cáo SQL View (List/Pivot/Graph) và Mẫu in QWeb PDF cho B8',
    'author': 'Nhóm 06 - EC213.R12 (UIT)',
    'license': 'LGPL-3',
    'depends': [
        'crm',
        'sale_management',
        'th_crm_social_webhook',
    ],
    'data': [
        'security/ir.model.access.csv',
        'views/th_crm_channel_report_views.xml',
        'views/th_crm_salesperson_report_views.xml',
        'views/th_crm_dashboard_views.xml',
        'views/th_crm_report_menus.xml',
        'report/th_crm_summary_report.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'th_crm_social_report/static/src/js/th_crm_dashboard.js',
            'th_crm_social_report/static/src/xml/th_crm_dashboard.xml',
        ],
    },
    'installable': True,
    'application': False,
    'auto_install': False,
}
