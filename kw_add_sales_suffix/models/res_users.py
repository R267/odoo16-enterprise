from odoo import models, fields


class Users(models.Model):
    _inherit = 'res.users'

    suffix = fields.Char(size=3)
