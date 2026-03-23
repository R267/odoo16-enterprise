from odoo import models, fields


class ResPartner(models.Model):
    _inherit = 'res.partner'

    passport = fields.Boolean(string='Паспорт якості', default=False)
