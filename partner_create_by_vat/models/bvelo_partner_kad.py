# -*- coding: utf-8 -*-
from odoo import fields, models


class BveloPartnerKad(models.Model):
    _name = 'bvelo.partner.kad'
    _description = 'ΚΑΔ Πελάτη'
    _order = 'kind, code'

    partner_id = fields.Many2one(
        'res.partner', required=True, ondelete='cascade', index=True)
    code = fields.Char('ΚΑΔ', required=True)
    name = fields.Char('Περιγραφή')
    kind = fields.Selection(
        [('main', 'Κύρια'), ('secondary', 'Δευτερεύουσα')],
        string='Είδος', default='secondary', required=True)
