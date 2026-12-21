# -*- coding: utf-8 -*-

from odoo import api, fields, models, _
from odoo.exceptions import UserError
import logging
_logger = logging.getLogger(__name__)

import requests
import re

class doy(models.Model):
    _name = "doy"
    _description = "DOY (Tax Authority)"
    _order = "name asc"
    name = fields.Char('Όνομα')

class epaggelma(models.Model):
    _name = "epaggelma"
    _description = "Profession"
    _order = "name asc"
    name = fields.Char('Όνομα')
