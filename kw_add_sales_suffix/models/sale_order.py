from odoo import models, fields, api, _


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    suffix = fields.Char(size=3, _compute='_suffix_compute', readonly=True)

    @api.onchange('user_id')
    def _suffix_compute(self):
        for obj in self:
            obj.suffix = obj.user_id.suffix

    # pylint: disable=W0642
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if 'company_id' in vals:
                self = self.with_company(vals['company_id'])
            if vals.get('name', _("New")) == _("New"):
                seq_date = fields.Datetime.context_timestamp(
                    self, fields.Datetime.to_datetime(vals['date_order'])
                ) if 'date_order' in vals else None
                suffix = self.env[
                    'res.users'
                ].search([('id', '=', vals['user_id'])], limit=1).suffix
                if suffix:
                    vals['name'] = (self.env['ir.sequence'].next_by_code(
                        'sale.order', sequence_date=seq_date) + suffix
                        or _("New"))
                    vals['suffix'] = suffix
                else:
                    vals['name'] = (self.env['ir.sequence'].next_by_code(
                        'sale.order', sequence_date=seq_date) or _("New"))
        return super().create(vals_list)
