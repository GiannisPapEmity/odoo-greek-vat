# -*- coding: utf-8 -*-
from unittest.mock import patch

from odoo.exceptions import UserError
from odoo.tests import Form, TransactionCase, tagged

FAKE = {
    'vat_validated': True,
    'name': 'ΔΟΚΙΜΑΣΤΙΚΗ ΑΝΩΝΥΜΗ ΕΤΑΙΡΕΙΑ',
    'street': 'ΕΡΜΟΥ 12',
    'city': 'ΚΑΒΑΛΑ',
    'zip': '65302',
    'kad_rows': [{'code': '62200000', 'name': 'ΣΥΜΒΟΥΛΟΙ Η/Υ', 'kind': 'main'}],
}
GET = 'odoo.addons.emity_partner_create_by_vat.models.res_partner.res_partner._get_vies_data'


@tagged('post_install', '-at_install')
class TestVatOnchange(TransactionCase):
    """Typing the ΑΦΜ of a new partner fills it from ΑΑΔΕ: no throw-away name."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.env.company.write(
            {'gsis_username': 'u', 'gsis_password': 'p', 'gsis_vat': '123456783'})

    def test_new_partner_is_filled_from_the_afm(self):
        with patch(GET, side_effect=lambda *a, **k: dict(FAKE)) as get:
            with Form(self.env['res.partner']) as f:
                f.vat = '123456783'
                self.assertEqual(f.name, FAKE['name'])
                self.assertEqual(f.city, 'ΚΑΒΑΛΑ')
            partner = f.record
        get.assert_called_once()
        self.assertEqual(partner.name, FAKE['name'])
        self.assertTrue(partner.vat_validated)

    def test_a_named_partner_is_not_overwritten(self):
        with patch(GET, return_value=dict(FAKE)) as get:
            with Form(self.env['res.partner']) as f:
                f.name = 'Δικό μου όνομα'
                f.vat = '123456783'
                self.assertEqual(f.name, 'Δικό μου όνομα')
        get.assert_not_called()

    def test_incomplete_or_wrong_afm_does_not_call_gsis(self):
        with patch(GET, return_value=dict(FAKE)) as get:
            f = Form(self.env['res.partner'])
            f.vat = '09401924'      # 8 digits
            f.vat = '123456789'     # bad checksum
            f.name = 'x'
        get.assert_not_called()

    def test_a_failed_lookup_warns_instead_of_blocking(self):
        with patch(GET, side_effect=UserError('Το ΑΦΜ δεν αντιστοιχεί')):
            res = self.env['res.partner'].new({'vat': '123456783'})._onchange_vat_fetch_gsis()
        self.assertIn('warning', res)
