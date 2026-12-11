# -*- coding: utf-8 -*-
{
    'name': 'Trầm Hương Thanh Hằng - Tương tác Đa kênh & Webhook',
    'version': '18.0.1.2.0',
    'category': 'Sales/CRM',
    'summary': 'Quản lý lịch sử tương tác đa kênh trên CRM Lead, biểu mẫu /lead-form-wp và Webhook WordPress/WooCommerce (A7, A8, B7)',
    'author': 'Nhóm 06 - EC213.R12 (UIT)',
    'license': 'LGPL-3',
    'depends': [
        'crm',
        'sale_management',
        'website',
        'utm',
        'base_automation',
    ],
    'data': [
        'security/ir.model.access.csv',
        'views/lead_form_wp_templates.xml',
        'views/th_crm_interaction_views.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
}
