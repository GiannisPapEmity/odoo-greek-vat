# -*- coding: utf-8 -*-

from odoo import api, fields, models, _
from odoo.exceptions import UserError
import logging
_logger = logging.getLogger(__name__)

import requests
import re


class res_company(models.Model):
    _inherit = "res.company"

    gsis_username = fields.Char('GSIS Username', groups='base.group_system', copy=False)
    gsis_password = fields.Char('GSIS Password', groups='base.group_system', copy=False)
    gsis_vat = fields.Char('GSIS VAT', groups='base.group_system', copy=False)

    diakritikos = fields.Char('Διακριτικός Τίτλος')
    doy_id = fields.Many2one('doy', 'ΔΟΥ')
    epaggelma_id = fields.Many2one('epaggelma', 'Επάγγελμα')
    english_name = fields.Char("English Name")
