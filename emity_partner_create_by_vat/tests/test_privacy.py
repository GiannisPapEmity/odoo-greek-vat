from odoo.tests import TransactionCase, tagged
from odoo.exceptions import AccessError, UserError
from unittest.mock import patch
from xml.etree import ElementTree


@tagged('post_install', '-at_install')
class TestRegistryPrivacy(TransactionCase):
    def test_secrets_and_escaping(self):
        company = self.env.company
        company.write({'gsis_username': 'example', 'gsis_password': 'a&b<c', 'gsis_vat': '123456783'})
        user = self.env.ref('base.user_demo') if self.env.ref('base.user_demo', False) else self.env['res.users'].create({'name': 'Example', 'login': 'example-user'})
        with self.assertRaises(AccessError):
            company.with_user(user).read(['gsis_password'])
        partner = self.env['res.partner'].with_user(user)
        self.assertFalse(hasattr(partner, 'gsis_data'))
        xml = partner._gsis_data('123456783')
        ElementTree.fromstring(xml)
        self.assertIn('a&amp;b&lt;c', xml)
        with patch('odoo.addons.emity_partner_create_by_vat.models.res_partner.requests.post') as post:
            with self.assertRaises(UserError):
                partner._get_vies_data('bad')
            post.assert_not_called()
