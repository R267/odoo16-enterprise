import logging

from odoo import models
from collections import defaultdict

_logger = logging.getLogger(__name__)


class AccountPayment(models.Model):
    _inherit = 'account.payment'

    def get_payment_goods(self):
        self.ensure_one()
        goods = {
            'goods': [],
            'discounts': [],
            'payments': [],
            'cashier_name': self.kw_checkbox_cashier_id.name or '',
        }
        payment_method_name = getattr(
            self.journal_id, 'kw_checkbox_payment_method_name', False)
        if not payment_method_name or not str(payment_method_name).strip():
            payment_method_name = 'Cash Payment'

        if self.journal_id.type == 'cash':
            goods['payments'].append({
                'type': 'CASH',
                'value': round(self.amount * 100),
                'label': payment_method_name,
            })
        else:
            goods['payments'].append({
                'type': 'CASHLESS',
                'value': round(self.amount * 100),
                'label': payment_method_name,
            })
        cash_register_id = self.kw_checkbox_cash_register_id
        grouped_lines = defaultdict(lambda: {
            'quantity': 0,
            'price': 0,
            'discounts': [],
            'excise_barcodes': set(),
            'tax_codes': set(),
            'barcode': '',
            'uktzed': '',
            'is_return': False,
            'name': '',
            'product_id': False,
        })

        for line in self.kw_checkbox_invoice_id.invoice_line_ids.filtered(
                lambda x: x.price_unit and x.quantity):
            name = line.product_id.description_sale
            product = line.product_id

            cb_tax_ids = line.tax_ids.mapped('kw_checkbox_tax_ids').filtered(
                lambda x: x.cash_register_id.id == cash_register_id.id
            )

            unit_price = int(round((line.price_total / line.quantity) * 100))
            key = (name.strip(), round(line.price_unit, 2))
            group = grouped_lines[key]

            group['quantity'] += line.quantity * 1000
            if not group['price']:
                group['price'] = unit_price
            group['name'] = name
            group['is_return'] = line.move_id.move_type == 'out_refund'
            group['tax_codes'].update(cb_tax_ids.mapped('code'))
            if not group['product_id']:
                group['product_id'] = line.product_id.id
            if product.kw_checkbox_uktzed:
                group['uktzed'] = str(product.kw_checkbox_uktzed)
            if (product.barcode and
                    cash_register_id.is_pass_barcode_to_checkbox):
                group['barcode'] = str(product.barcode)
            if line.discount and not group['discounts']:
                group['discounts'].append({
                    'type': 'DISCOUNT',
                    'mode': 'PERCENT',
                    'value': line.discount,
                })

        for group in grouped_lines.values():
            goods['goods'].append({
                'quantity': group['quantity'],
                'is_return': group['is_return'],
                'discounts': group['discounts'],
                'good': {
                    'code': group['product_id'],
                    'name': group['name'],
                    'excise_barcodes': list(group['excise_barcodes']),
                    'tax': list(group['tax_codes']),
                    'barcode': group['barcode'],
                    'uktzed': group['uktzed'],
                    'price': group['price'],
                },
            })
        return goods
