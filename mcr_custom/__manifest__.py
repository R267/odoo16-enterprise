{
    'name': 'Macaruns customization',
    'version': '16.0.1.0.5',
    'author': 'Oleksandr Komarov',
    'website': 'https://modool.pro',
    'license': 'OPL-1',
    'category': 'Accounting',
    'depends': [
        'contacts',
        'sale',
        'account',
        'kw_invoice_vydn',
    ],
    'data': [
        'views/res_partner_views.xml',
        'views/sale_order_views.xml',
        'views/account_move_views.xml',
        'report/account_move_report_templates.xml',
    ],
}
