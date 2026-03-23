import logging
from odoo import models, fields

_logger = logging.getLogger(__name__)


class AccountPaymentTerm(models.Model):
    _inherit = "account.payment.term"

    kw_is_not_carrier = fields.Boolean(string='!Carrier')
