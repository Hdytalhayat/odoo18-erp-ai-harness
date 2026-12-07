{
    'name': 'Sale Discount Approval',
    'version': '18.0.1.0.0',
    'category': 'Sales/Sales',
    'summary': 'Require approval for sale order discounts above 10%',
    'depends': ['sale'],
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'views/sale_order_views.xml',
        'views/res_config_settings_views.xml',
        'report/sale_order_report_templates.xml',
    ],
    'installable': True,
    'license': 'LGPL-3',
}
