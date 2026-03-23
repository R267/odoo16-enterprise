
import logging

from odoo import api, models, fields
from odoo.addons.sale.models.sale_order import LOCKED_FIELD_STATES

_logger = logging.getLogger(__name__)


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    dogovir = fields.Char(
        'Dogovir', index=True,
        compute='_compute_dogovir',
        store=True, readonly=False, precompute=True,
        states=LOCKED_FIELD_STATES,
    )
    legal_name = fields.Char(
        'Legal name', index=True,
        compute='_compute_legal_name',
        store=True, readonly=False, precompute=True,
        states=LOCKED_FIELD_STATES,
    )
    adresa_dostavky = fields.Char(
        'Adr. dostavky', index=True,
        compute='_compute_partner_adresa_dostavky',
        store=True, readonly=False, precompute=True,
        states=LOCKED_FIELD_STATES,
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

    def check_p_field(self, order_field):
        if not self[order_field] or not self[order_field].strip():
            return
        if not self.partner_id[order_field]:
            return True
        if self[order_field].strip() != self.partner_id[order_field].strip():
            return True

    def write(self, vals):
        res = super(SaleOrder, self).write(vals)
        if not res:
            return res
        for order_id in self:
            if not order_id.partner_id:
                continue
            update_partner_data = {}
            if order_id.check_p_field('dogovir'):
                update_partner_data['dogovir'] = order_id.dogovir.strip()
            if order_id.check_p_field('legal_name'):
                update_partner_data['legal_name'] = order_id.legal_name.strip()
            if order_id.check_p_field('adresa_dostavky'):
                update_partner_data['adresa_dostavky'] = order_id.adresa_dostavky.strip()

            if update_partner_data:
                # TODO write log message to Partner Thread
                order_id.partner_id.write(update_partner_data)
        return res

    @api.model_create_multi
    def create(self, vals_list):
        recs = super(SaleOrder, self).create(vals_list)
        if not recs:
            return recs
        for order_id in recs:
            if not order_id.partner_id:
                continue
            update_partner_data = {}
            if order_id.check_p_field('adresa_dostavky'):
                update_partner_data['dogovir'] = order_id.dogovir.strip()
            if order_id.check_p_field('adresa_dostavky'):
                update_partner_data['legal_name'] = order_id.legal_name.strip()
            if order_id.check_p_field('adresa_dostavky'):
                update_partner_data['adresa_dostavky'] = order_id.adresa_dostavky.strip()

            if update_partner_data:
                # TODO write log message to Partner Thread
                order_id.partner_id.write(update_partner_data)
        return recs
