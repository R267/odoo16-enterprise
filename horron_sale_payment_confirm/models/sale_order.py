from odoo import fields, models


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    payment_confirmed = fields.Boolean(
        string='OP',
        help='Payment Confirmed',
        default=False,
        copy=False,
    )
    without_payment = fields.Boolean(
        string='BO',
        help='Without Payment',
        default=False,
        copy=False,
    )

    def action_toggle_payment_confirmed(self):
        for record in self:
            record.payment_confirmed = not record.payment_confirmed

    def action_toggle_without_payment(self):
        for record in self:
            record.without_payment = not record.without_payment
