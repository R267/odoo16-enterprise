import logging
from odoo import models, fields, api

_logger = logging.getLogger(__name__)


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    delivery_note = fields.Char()
    manufacturing_note = fields.Char()
    packing_note = fields.Char()
    is_private_order = fields.Boolean(string='Private Order')
    kw_subquantity = fields.Char(string='Subquantity',
                                 compute='_compute_kw_subquantity',
                                 store=True)
    passport = fields.Boolean(string='Паспорт якості')
    reklama = fields.Boolean(string='Реклама-специфікації')

    @api.onchange('partner_id')
    def _onchange_passport(self):
        if self.partner_id:
            self.passport = self.partner_id.passport

    @api.depends('order_line', 'order_line.product_template_id.categ_id.name')
    def _compute_kw_subquantity(self):
        for obj in self:
            res = {}
            for order_line in obj.order_line:
                if not order_line.product_template_id.categ_id.name:
                    continue
                if res.get(order_line.product_template_id.categ_id.name):
                    res[order_line.product_template_id.categ_id.name] += \
                        order_line.product_uom_qty
                else:
                    res[order_line.product_template_id.categ_id.name] = \
                        order_line.product_uom_qty

            res_str = ''
            for i in res:
                if len(str(int(res[i]))) == 1:
                    amount = f"00{int(res[i])}"
                elif len(str(int(res[i]))) == 2:
                    amount = f"0{int(res[i])}"
                else:
                    amount = f"{int(res[i])}"
                res_str += f"{i} {amount}, "
            obj.kw_subquantity = res_str[:-2]
