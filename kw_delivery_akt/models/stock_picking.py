import logging
from odoo import models, fields, api

_logger = logging.getLogger(__name__)


class StockPicking(models.Model):
    _inherit = 'stock.picking'

    delivery_note = fields.Char()
    manufacturing_note = fields.Char()
    packing_note = fields.Char()
    # kw_amount_residual = fields.Float(compute='_compute_amount_residual')
    kw_amount_residual = fields.Float(compute='_compute_amount_residual')
    # is_private_order = fields.Boolean(string='Private Order',
    #                                   compute='_compute_private_order')
    # kw_subquantity = fields.Char(string='Subquantity',
    #                              compute='_compute_kw_subquantity',
    #                              store=True)
    is_private_order = fields.Boolean(string='Private Order',
                                      compute='_compute_private_order')
    kw_subquantity = fields.Char(string='Subquantity',
                                 compute='_compute_kw_subquantity',
                                 store=True)


    @api.depends('move_ids', 'move_ids.product_id.categ_id.name')
    def _compute_kw_subquantity(self):
        for obj in self:
            if obj.picking_type_id.code == 'outgoing':
                res = {}
                for order_line in obj.move_ids:
                    if not order_line.product_id.categ_id.name:
                        continue
                    if res.get(order_line.product_id.categ_id.name):
                        res[order_line.product_id.categ_id.name] += (
                            order_line.product_uom_qty)
                    else:
                        res[order_line.product_id.categ_id.name] = (
                            order_line.product_uom_qty)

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

    def get_info_about_category(self):
        dict_of_categories = {}
        for line in self.move_ids_without_package:
            if line.product_id.categ_id.name not in dict_of_categories:
                dict_of_categories[line.product_id.categ_id.name] = 0
            dict_of_categories[line.product_id.categ_id.name] += (
                line.product_uom_qty)
        list_of_categories = [(key, value) for key, value in
                              dict_of_categories.items()]
        return list_of_categories

    @api.model
    def get_truncate_text(self, text):
        truncated = []
        if not text:
            return ''
        lines = text.split('\n')
        for line in lines[:2]:
            truncated.append(line[:80])
        return '\n'.join(truncated)

    def _compute_amount_residual(self):
        for obj in self:
            if obj.picking_type_id.code == 'outgoing':
                kw_amount_residual = 0
                if obj.origin:
                    invoices = self.env['account.move'].search([
                        ('invoice_origin', '=', obj.origin)])
                    for invoice in invoices.filtered(
                            lambda i:
                            not i.invoice_payment_term_id.kw_is_not_carrier):
                        kw_amount_residual += invoice.amount_residual
                obj.kw_amount_residual = kw_amount_residual
            else:
                obj.kw_amount_residual = 0.0

    def _compute_private_order(self):
        for obj in self:
            if obj.picking_type_id.code == 'outgoing':
                is_private_order = False
                if obj.origin:
                    sale_orders = self.env['sale.order'].search(
                        [('name', '=', obj.origin)], limit=1)
                    for sale_order in sale_orders:
                        is_private_order += sale_order.is_private_order
                obj.is_private_order = is_private_order
            else:
                obj.is_private_order = False


class StockMove(models.Model):
    _inherit = 'stock.move'

    # kw_price_line = fields.Float(string='Price', compute='_compute_price')
    # kw_summ_line = fields.Float(compute='_compute_price')
    kw_price_line = fields.Float(string='Price', compute='_compute_price')
    kw_summ_line = fields.Float(compute='_compute_price')

    def _compute_price(self):
        for obj in self:
            if obj.picking_id.picking_type_id.code == 'outgoing':
                if obj.picking_id and obj.picking_id.origin:
                    lines = self.env['sale.order.line'].sudo().search([
                        ('order_id.name', '=', obj.picking_id.origin),
                        ('product_id', '=', obj.product_id.id)
                    ])
                    for line in lines:
                        obj.kw_price_line = line.price_unit
                        obj.kw_summ_line = (
                                obj.product_uom_qty * obj.kw_price_line)
            else:
                obj.kw_price_line = 0.0
                obj.kw_summ_line = 0.0
