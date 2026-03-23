
import logging

from odoo import models
from odoo.tools import float_round, float_is_zero
from odoo.exceptions import UserError

_logger = logging.getLogger(__name__)

class AMLine:
    def __init__(self, product_name, price_unit, quantity, line_ids):
        # if line_ids[0].tax_ids.price_include:
        #     price_unit = sum(line_ids.mapped('price_total')) / quantity
        # else:
        #     price_unit = sum(line_ids.mapped('price_subtotal')) / quantity

        self.name = product_name
        self.display_type = line_ids[0].display_type
        self.quantity = quantity
        self.product_uom_id = line_ids[0].product_uom_id
        self.discount = 0  # FIXME <<<
        self.price_subtotal = sum(line_ids.mapped('price_subtotal'))
        self.price_total = sum(line_ids.mapped('price_total'))
        self.price_unit = '%.2f' % price_unit
        self.kw_is_added_to_doc = True

        # additions
        self.tax_ids = line_ids[0].tax_ids
        self.move_id = line_ids[0].move_id

        # Оля хоче щоб було "прибито цвяхами" "з ПДВ". Незалежно від налаштувань.
        self.tax_rate = self.tax_ids and self.tax_ids[0].amount or 0
        self.tax_amount = 0
        if self.tax_rate == 20:
            self.tax_amount = float_round(self.price_total / 6, 2)
        elif not self.tax_ids:
            raise UserError(
                'ПОМИЛКА: не обраний податок в рядку[id %s] %s Invoice[id %s] %s. '
                'Товар продається тільки "з ПДВ", і ніяк інакше.' % (
                    line_ids[0].id, line_ids[0].name, self.move_id.id, self.move_id.name
                ))
        else:
            # Оля сказала - усе тільки З ПДВ.
            # Не схотіла заплатити мені за нормальний алгоритм, який передбачає
            # роботу і "З" ПДВ і "БЕЗ" ПДВ. Ну то тепер нехай платять за доробку.
            # Тому що нечесно казати: вони торгують тільки з ПДВ, тому 3 години - це забагато,
            # а потім: ой! Ну ми помилились. Треба щоб "без ПДВ" також працювало.
            # Це твоя помилка, Саша, будь ласка виправ безкоштовно...
            # Такого не буде.
            raise UserError(
                'ПОМИЛКА: некоректний податок "%s" в рядку[id %s] %s Invoice[id %s] %s. '
                'Товар продається тільки "з ПДВ 20%%", і ніяк інакше.' % (
                    self.tax_ids[0].name, line_ids[0].id, line_ids[0].name or '',
                    self.move_id.id, self.move_id.name
            ))

        self._fields = line_ids[0]._fields
        self.with_context = line_ids[0].with_context
        self.env = line_ids[0].env

    @staticmethod
    def fix_delta(res_data):
        """ Автор: Оля
        джерело: https://docs.google.com/document/d/1XZkpwWo1pwJA6A1KisJrxnA5cUqqT64o
        Цитата:
        Алгоритм заокруглення в БАС:
        1. Відштовхуємось від суми по документу з ПДВ
        2. Розраховуємо суму ПДВ по документу як сума з ПДВ / 120 * 20
        3. По рядках сума з ПДВ відома (ціна з ПДВ * кількість).
        Підсумок може відрізнятись від того, що розраховано в п.2
        4. Сума ПДВ в рядках коригується додаванням або відніманням
        різниці до суми ПДВ по згорнутих рядках - не має значення, якщо в рядках в Одоо і в БАС
        будуть округлення додані в різні рядки.
        Роз’яснення юристів за посиланням.
        Головне щоб сума ПДВ по рядках збігалась з загальною сумою ПДВ, розрахованою в п.2

        """
        if len(res_data) <= 1:
            # Якщо один рядок, то дельта не може бути > 0
            return
        total_tax_incl = sum([a.price_total for a in res_data])
        # Оля цитата: вони можуть продавати тільки з ПДВ
        # математичне округлення, а не пайтонівське
        vat_computed = float_round(total_tax_incl / 6, 2)
        total_tax = sum([a.tax_amount for a in res_data])
        delta = vat_computed - total_tax
        if float_is_zero(delta, 2):
            return
        # Оля цитата: Йдемо тупо - порахувалась сума ПДВ по рядках, сума ПДВ по документу,
        # на скільки-то не зійшлось - закинули в 2й рядок.
        res_data[1].tax_amount = float_round(res_data[1].tax_amount+delta, 2)


class AccountMove(models.Model):
    _inherit = 'account.move'

    def get_summ_line_data(self):
        new_data = {}
        for line_id in self.invoice_line_ids:
            if line_id.price_unit != 0 and line_id.kw_is_added_to_doc:
                product_name = line_id.name and line_id.name.strip() or ''

                # **************************************************************************************
                # Оля Лугова сказала 29.05.2025 що треба твари з різною ціною окремими рядками
                # вона вказала, що це написано в МОЄМУ ТЗ в телеграмі! І сказала що я мушу це зробити.
                # Хоча пройшло 2 місяці із моменту впровадження цього функціоналу, і усі мовчали.
                # Більш того: при вивантаженні в 1С по ціні тако ж не згорає, і ніхто нічого не казав.
                # а зараз проснулися...
                price_unit = line_id.price_unit
                # **************************************************************************************
                if not new_data.get((product_name,price_unit)):
                    new_data[(product_name,price_unit)] = line_id
                else:
                    new_data[(product_name,price_unit)] += line_id
        res_data = []
        for (product_name,price_unit), line_ids in new_data.items():
            quantity = sum(line_ids.mapped('quantity'))
            if quantity == 0:
                continue
            res_data.append(AMLine(product_name, price_unit, quantity, line_ids))
        AMLine.fix_delta(res_data)
        return res_data
