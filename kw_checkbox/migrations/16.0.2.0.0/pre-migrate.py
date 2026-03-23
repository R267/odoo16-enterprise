import logging
from odoo import api, SUPERUSER_ID

_logger = logging.getLogger(__name__)


def migrate(cr, installed_version):
    _logger.warning('Migration module_uninstall')
    env = api.Environment(cr, SUPERUSER_ID, {})
    modules_to_update = ['kw_checkbox_product',
                         'kw_checkbox_invoice_to_receipt',
                         'kw_checkbox_account']
    modules = env['ir.module.module'].search(
        [('name', 'in', modules_to_update)])
    for module in modules:
        module.module_uninstall()
