{
    'name': 'Akt Delivery',
    'summary': 'Akt Delivery',

    'author': 'Kitworks Systems',
    'website': 'https://kitworks.systems/',

    'category': 'Accounting',
    'license': 'LGPL-3',
    'version': '16.0.0.0.19',

    'depends': ['stock', 'sale', 'contacts'],

    'data': [
        'report/report.xml',
        'report/templates.xml',
        'views/stock_picking_views.xml',
        'views/account_views.xml',
        'views/sale_order_views.xml',
        'views/res_partner.xml',

    ],
    'installable': True,

}
