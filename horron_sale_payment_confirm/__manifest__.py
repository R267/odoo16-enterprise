{
    'name': 'Sale Payment Confirm',
    'version': '16.0.1.0.0',
    'category': 'Sales',
    'summary': 'Adds "Payment Confirmed" (OP) and "Without Payment" (BO) fields to sales orders',
    'author': 'Horron',
    'depends': ['sale'],
    'data': [
        'views/sale_order_views.xml',
    ],
    'license': 'LGPL-3',
    'installable': True,
    'application': False,
    'auto_install': False,
}
