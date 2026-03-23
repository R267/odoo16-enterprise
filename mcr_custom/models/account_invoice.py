
import logging

from odoo import api, models, fields

_logger = logging.getLogger(__name__)


class Invoice(models.Model):
    _inherit = 'account.move'

    dogovir = fields.Char(
        'Dogovir', index=True,
        compute='_compute_dogovir',
        store=True, readonly=False, precompute=True,
        states={'posted': [('readonly', True)], 'cancel': [('readonly', True)]},
    )
    legal_name = fields.Char(
        'Legal name', index=True,
        compute='_compute_legal_name',
        store=True, readonly=False, precompute=True,
        states={'posted': [('readonly', True)], 'cancel': [('readonly', True)]},
    )
    adresa_dostavky = fields.Char(
        'Adr. dostavky', index=True,
        compute='_compute_partner_adresa_dostavky',
        store=True, readonly=False, precompute=True,
        states={'posted': [('readonly', True)], 'cancel': [('readonly', True)]},
    )


    @api.depends('partner_id')
    def _compute_dogovir(self):
        for order in self:
            order.dogovir = order.partner_id.dogovir

    @api.depends('partner_id')
    def _compute_legal_name(self):
        for order in self:
            order.legal_name = order.partner_id.legal_name

    @api.depends('partner_id')
    def _compute_partner_adresa_dostavky(self):
        for order in self:
            order.adresa_dostavky = order.partner_id.adresa_dostavky

    def get_invoice_report_number(self):
        if not self.name:
            return ''
        nl = self.name.split('/')
        if len(nl) < 3:
            return self.name
        return '/'.join(nl[2:])
