
import logging

from odoo import models, fields

_logger = logging.getLogger(__name__)


class ResPartner(models.Model):
    _inherit = 'res.partner'

    dogovir = fields.Char('Dogovir', index=True)
    legal_name = fields.Char('Legal name', index=True)
    adresa_dostavky = fields.Char('Adr. dostavky', index=True)
