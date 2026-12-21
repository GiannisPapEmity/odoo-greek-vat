# -*- coding: utf-8 -*-

from odoo import fields, models

class res_partner(models.Model):
    _inherit = "res.partner"

    diakritikos = fields.Char('Διακριτικός Τίτλος')
    doy_id = fields.Many2one('doy', 'ΔΟΥ')
    epaggelma_id = fields.Many2one('epaggelma', 'Αντικείμενο Δραστηριότητας', tracking=True)
