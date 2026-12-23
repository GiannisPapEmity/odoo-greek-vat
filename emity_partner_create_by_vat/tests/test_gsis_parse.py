# -*- coding: utf-8 -*-
from odoo.tests import TransactionCase, tagged

FIRM_ACT_TAB = """
<m:firmActTab>
  <m:RgWsPublicFirmActRt_out>
    <m:firmActCode>46450000</m:firmActCode>
    <m:firmActDescr>ΧΟΝΔΡΙΚΟ ΕΜΠΟΡΙΟ ΑΡΩΜΑΤΩΝ ΚΑΙ ΚΑΛΛΥΝΤΙΚΩΝ</m:firmActDescr>
    <m:firmActKind>1</m:firmActKind>
  </m:RgWsPublicFirmActRt_out>
  <m:RgWsPublicFirmActRt_out>
    <m:firmActCode>47750000</m:firmActCode>
    <m:firmActDescr>ΛΙΑΝΙΚΟ ΕΜΠΟΡΙΟ ΚΑΛΛΥΝΤΙΚΩΝ</m:firmActDescr>
    <m:firmActKind>2</m:firmActKind>
  </m:RgWsPublicFirmActRt_out>
</m:firmActTab>
"""

# Synthetic fixture for nested registry activities.
# each activity is an <m:RgWsPublicFirmActRtUser> with firmActDescr FIRST and
# firmActCode LAST. Parsing "from one code to the next" shifted every
# description onto the previous code and lost the ΚΥΡΙΑ.
REAL_RESPONSE_TAB = """<m:rgWsPublicAfmMethodResponse xmlns:m="http://gr/gsis/rgwspublic/RgWsPublic.wsdl"><RgWsPublicBasicRt_out><m:doyDescr>ΚΑΒΑΛΑΣ</m:doyDescr></RgWsPublicBasicRt_out><arrayOfRgWsPublicFirmActRt_out><m:RgWsPublicFirmActRtUser><m:firmActDescr>ΔΡΑΣΤΗΡΙΟΤΗΤΕΣ ΠΑΡΟΧΗΣ ΣΥΜΒΟΥΛΩΝ ΣΧΕΤΙΚΑ ΜΕ ΤΟΥΣ ΗΛΕΚΤΡΟΝΙΚΟΥΣ ΥΠΟΛΟΓΙΣΤΕΣ</m:firmActDescr><m:firmActKind>1</m:firmActKind><m:firmActKindDescr>ΚΥΡΙΑ</m:firmActKindDescr><m:firmActCode>62200000</m:firmActCode></m:RgWsPublicFirmActRtUser><m:RgWsPublicFirmActRtUser><m:firmActDescr>ΕΠΙΣΚΕΥΗ ΚΑΙ ΣΥΝΤΗΡΗΣΗ ΗΛΕΚΤΡΟΝΙΚΟΥ ΚΑΙ ΟΠΤΙΚΟΥ ΕΞΟΠΛΙΣΜΟΥ</m:firmActDescr><m:firmActKind>2</m:firmActKind><m:firmActKindDescr>ΔΕΥΤΕΡΕΥΟΥΣΑ</m:firmActKindDescr><m:firmActCode>33130000</m:firmActCode></m:RgWsPublicFirmActRtUser><m:RgWsPublicFirmActRtUser><m:firmActDescr>ΥΠΗΡΕΣΙΕΣ ΓΡΑΦΙΣΤΑ Η ΜΑΚΕΤΙΣΤΑ, ΕΚΤΟΣ ΔΙΑΦΗΜΙΣΗΣ</m:firmActDescr><m:firmActKind>2</m:firmActKind><m:firmActKindDescr>ΔΕΥΤΕΡΕΥΟΥΣΑ</m:firmActKindDescr><m:firmActCode>18131001</m:firmActCode></m:RgWsPublicFirmActRtUser></arrayOfRgWsPublicFirmActRt_out><pCallSeqId_out>000000000</pCallSeqId_out></m:rgWsPublicAfmMethodResponse>"""


@tagged('post_install', '-at_install')
class TestGsisFirmActParse(TransactionCase):
    """Ολόκληρο το firmActTab, όχι μόνο η πρώτη δραστηριότητα."""

    def test_parses_every_activity(self):
        rows = self.env['res.partner']._parse_firm_act_tab(FIRM_ACT_TAB)
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]['code'], '46450000')
        self.assertEqual(rows[0]['kind'], 'main')
        self.assertEqual(rows[1]['code'], '47750000')
        self.assertEqual(rows[1]['kind'], 'secondary')

    def test_parses_the_real_response_shape(self):
        rows = self.env['res.partner']._parse_firm_act_tab(REAL_RESPONSE_TAB)
        self.assertEqual(
            [(r['code'], r['kind']) for r in rows],
            [('62200000', 'main'), ('33130000', 'secondary'),
             ('18131001', 'secondary')])
        self.assertTrue(rows[0]['name'].startswith('ΔΡΑΣΤΗΡΙΟΤΗΤΕΣ ΠΑΡΟΧΗΣ ΣΥΜΒΟΥΛΩΝ'))
        self.assertEqual(rows[2]['name'], 'ΥΠΗΡΕΣΙΕΣ ΓΡΑΦΙΣΤΑ Η ΜΑΚΕΤΙΣΤΑ, ΕΚΤΟΣ ΔΙΑΦΗΜΙΣΗΣ')

    def test_no_activities_returns_empty(self):
        self.assertEqual(self.env['res.partner']._parse_firm_act_tab(''), [])

    def test_writes_kad_lines_to_the_partner(self):
        partner = self.env['res.partner'].create({'name': 'Δοκιμή ΚΑΔ'})
        partner._store_kad_lines(
            self.env['res.partner']._parse_firm_act_tab(FIRM_ACT_TAB))
        self.assertEqual(len(partner.kad_ids), 2)
        main = partner.kad_ids.filtered(lambda k: k.kind == 'main')
        self.assertEqual(main.code, '46450000')

    def test_storing_again_replaces_rather_than_duplicates(self):
        partner = self.env['res.partner'].create({'name': 'Δοκιμή ΚΑΔ 2'})
        rows = self.env['res.partner']._parse_firm_act_tab(FIRM_ACT_TAB)
        partner._store_kad_lines(rows)
        partner._store_kad_lines(rows)
        self.assertEqual(len(partner.kad_ids), 2)

    def test_doy_name_is_trimmed_and_reused(self):
        Partner = self.env['res.partner']
        doy = Partner._find_or_create_doy(' ΔΟΚΙΜΑΣΤΙΚΗ ΔΟΥ\n ')
        self.assertEqual(doy.name, 'ΔΟΚΙΜΑΣΤΙΚΗ ΔΟΥ')
        self.assertEqual(Partner._find_or_create_doy('ΔΟΚΙΜΑΣΤΙΚΗ ΔΟΥ\n'), doy)

    def test_doy_exact_match_beats_substring(self):
        Doy = self.env['doy']
        longer = Doy.create({'name': "Α' ΔΟΚΙΜΑΣΤΙΚΗΣ"})
        exact = Doy.create({'name': 'ΔΟΚΙΜΑΣΤΙΚΗΣ'})
        self.assertEqual(self.env['res.partner']._find_or_create_doy('ΔΟΚΙΜΑΣΤΙΚΗΣ'), exact)
        self.assertNotEqual(exact, longer)

    def test_doy_empty_name_gives_nothing(self):
        self.assertFalse(self.env['res.partner']._find_or_create_doy(' \n '))
