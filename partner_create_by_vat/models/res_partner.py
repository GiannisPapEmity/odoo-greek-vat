# -*- coding: utf-8 -*-

from odoo import api, fields, models, _
from odoo.exceptions import UserError
from xml.sax.saxutils import escape

import requests
import re

class res_partner(models.Model):
    _inherit = "res.partner"

    vat_validated = fields.Boolean('VAT Validated')
    kad_ids = fields.One2many('bvelo.partner.kad', 'partner_id', string='ΚΑΔ')

    FIRM_ACT_KIND = {'1': 'main', '2': 'secondary'}

    @api.model
    def _parse_firm_act_tab(self, data):
        """Every activity GSIS returned, not just the first one.

        One row per activity element. Live replies wrap each activity in
        <m:RgWsPublicFirmActRtUser> and list firmActDescr/firmActKind BEFORE
        firmActCode, so the fields must be read inside that element, never
        "from one code to the next" (that paired each code with the next
        activity's description and lost the κύρια). <m:RgWsPublicFirmActRt_out>
        is accepted too. Tags may carry a namespace prefix and attributes.
        Returns a list of dicts ready for bvelo.partner.kad.
        """
        text = str(data or '')

        def tag(name, segment):
            found = re.search(
                r'<(?:\w+:)?%s(?:\s[^>]*)?>(.*?)</(?:\w+:)?%s>' % (name, name),
                segment, re.DOTALL)
            return [found.group(1)] if found else []

        blocks = [m.group(2) for m in re.finditer(
            r'<(?:\w+:)?(RgWsPublicFirmActRt(?:User|_out))(?:\s[^>]*)?>(.*?)'
            r'</(?:\w+:)?\1>', text, re.DOTALL)]
        rows = []
        for block in blocks:
            code = tag('firmActCode', block)
            descr = tag('firmActDescr', block)
            kind = tag('firmActKind', block)
            if not code and not descr:
                continue
            rows.append({
                'code': (code[0].strip() if code else ''),
                'name': (descr[0].strip() if descr else ''),
                'kind': self.FIRM_ACT_KIND.get(
                    kind[0].strip() if kind else '', 'secondary'),
            })
        return rows

    def _store_kad_lines(self, rows):
        """Replace the partner's ΚΑΔ lines with `rows`.

        Replace, not append: a second lookup must not double the list.
        """
        for partner in self:
            partner.kad_ids.unlink()
            partner.kad_ids = [
                (0, 0, dict(row, partner_id=partner.id)) for row in rows]

    def _apply_vies_data(self, res):
        """Write a _get_vies_data() result, handling the non-field keys."""
        self.ensure_one()
        values = dict(res)
        kad_rows = values.pop('kad_rows', None)
        if values:
            self.write(values)
        if kad_rows is not None:
            self._store_kad_lines(kad_rows)

    @api.model
    def _find_or_create_doy(self, raw_name):
        """ΔΟΥ record for a name as GSIS returns it.

        GSIS pads the name with spaces/newlines (" ΚΑΒΑΛΑΣ\n "); stored as-is it
        created look-alike duplicates. Exact match first: a plain ilike on
        "ΑΘΗΝΩΝ" would also hit "Α' ΑΘΗΝΩΝ".
        """
        name = ' '.join((raw_name or '').split())
        if not name:
            return self.env['doy']
        Doy = self.env['doy']
        return (Doy.search([('name', '=ilike', name)], limit=1)
                or Doy.search([('name', 'ilike', name)], limit=1)
                or Doy.create({'name': name}))

    @api.model
    def _get_vies_data(self, part_vat=False):
        if not self.env.user._is_internal():
            raise UserError(_('Internal users only.'))
        try:
            res = {}
            headers = {"Content-Type": "text/xml; charset=utf-8"}

            partner_vat = part_vat if part_vat else self.vat
            partner_vat = self._gr_afm(partner_vat)
            if not partner_vat:
                raise UserError(_('Invalid Greek VAT number.'))
            xml_body = self._gsis_data(partner_vat)

            response = requests.post('https://www1.gsis.gr/webtax2/wsgsis/RgWsPublic/RgWsPublicPort', data=xml_body.encode('utf-8'), headers=headers, timeout=(5, 15), allow_redirects=False)
            if response.status_code != 200:
                raise UserError("Failed to fetch data, HTTP Status Code: %s" % response.status_code)

            data = response.text

            onomasia = re.findall('<m:onomasia>(.*?)</m:onomasia>', str(data), re.DOTALL)
            if not onomasia:
                raise UserError("Το ΑΦΜ δεν αντιστοιχεί σε κάποιo άτομο!")
            res['vat_validated'] = True
            res['name'] = onomasia[0]

            commerTitle = re.findall('<m:commerTitle>(.*?)</m:commerTitle>', str(data), re.DOTALL)
            if commerTitle:
                res['diakritikos'] = commerTitle[0]

            postalAddress = re.findall('<m:postalAddress>(.*?)</m:postalAddress>', str(data), re.DOTALL)
            postalAddressNo = re.findall('<m:postalAddressNo>(.*?)</m:postalAddressNo>', str(data), re.DOTALL)
            if postalAddress and postalAddressNo:
                res['street'] = postalAddress[0] + " " + postalAddressNo[0]
            elif postalAddress:
                res['street'] = postalAddress[0]
            elif postalAddressNo:
                res['street'] = postalAddressNo[0]

            postalAreaDescription = re.findall('<m:postalAreaDescription>(.*?)</m:postalAreaDescription>', str(data), re.DOTALL)
            if postalAreaDescription:
                res['city'] = postalAreaDescription[0]

            postalZipCode = re.findall('<m:postalZipCode>(.*?)</m:postalZipCode>', str(data), re.DOTALL)
            if postalZipCode:
                res['zip'] = postalZipCode[0]

            doyDescr = re.findall('<m:doyDescr>(.*?)</m:doyDescr>', str(data), re.DOTALL)
            doy = self._find_or_create_doy(doyDescr[0] if doyDescr else '')
            if doy:
                res['doy_id'] = doy.id

            kad_rows = self._parse_firm_act_tab(data)
            if kad_rows:
                res['kad_rows'] = kad_rows
                # epaggelma_id stays: other modules read it. Point it at the
                # κύρια activity rather than whichever came back first.
                main = next(
                    (r for r in kad_rows if r['kind'] == 'main'), kad_rows[0])
                job = self.env['epaggelma'].search(
                    [('name', '=', main['name'])], limit=1)
                if not job:
                    job = self.env['epaggelma'].create({'name': main['name']})
                res['epaggelma_id'] = job.id

            country_id = self.env['res.country'].search([('code', '=', 'GR')])
            res['country_id'] = country_id.id

            return res
        except UserError:
            raise
        except Exception as e:
            raise UserError(_('Registry lookup failed. Check the company configuration and try again.')) from None

    def _gsis_data(self, vat):
        company = self.env.company.sudo()
        if not company.gsis_username:
            raise UserError("Δεν υπάρχει GSIS Ονομα Χρήστη. Εισαγέται και ξανα προσπαθήστε!")
        if not company.gsis_password:
            raise UserError("Δεν υπάρχει GSIS Κωδικός Χρήστη. Εισαγέται και ξανα προσπαθήστε!")
        if not company.gsis_vat:
            raise UserError("Δεν υπάρχει GSIS Α.Φ.Μ Χρήστη. Εισαγέται και ξανα προσπαθήστε!")

        # GSIS expects a bare 9-digit ΑΦΜ in afmCalledFor; strip any country
        # prefix (EL/GR) and surrounding whitespace, otherwise GSIS rejects it
        # with RG_WS_PUBLIC_WRONG_AFM.
        vat = (vat or '').strip().upper()
        if vat[:2] in ('EL', 'GR') and vat[2:3].isdigit():
            vat = vat[2:]

        return """<?xml version="1.0" encoding="UTF-8"?>
<env:Envelope xmlns:env="http://schemas.xmlsoap.org/soap/envelope/" xmlns:ns="http://gr/gsis/rgwspublic/RgWsPublic.wsdl" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xmlns:xsd="http://www.w3.org/2001/XMLSchema" xmlns:ns1="http://docs.oasis-open.org/wss/2004/01/oasis-200401-wss-wssecurity-secext-1.0.xsd">
	<env:Header>
		<ns1:Security>
			<ns1:UsernameToken>
				<ns1:Username>{}</ns1:Username>
				<ns1:Password>{}</ns1:Password>
			</ns1:UsernameToken>
		</ns1:Security>
	</env:Header>
	<env:Body>
		<ns:rgWsPublicAfmMethod>
			<RgWsPublicInputRt_in xsi:type="ns:RgWsPublicInputRtUser">
				<ns:afmCalledBy>{}</ns:afmCalledBy>
				<ns:afmCalledFor>{}</ns:afmCalledFor>
			</RgWsPublicInputRt_in>
			<RgWsPublicBasicRt_out xsi:type="ns:RgWsPublicBasicRtUser">
				<ns:afm xsi:nil="false"/>
				<ns:stopDate xsi:nil="true"/>
				<ns:postalAddressNo xsi:nil="true"/>
				<ns:doyDescr xsi:nil="true"/>
				<ns:doy xsi:nil="true"/>
				<ns:onomasia xsi:nil="true"/>
				<ns:legalStatusDescr xsi:nil="true"/>
				<ns:registDate xsi:nil="true"/>
				<ns:deactivationFlag xsi:nil="true"/>
				<ns:deactivationFlagDescr xsi:nil="true"/>
				<ns:postalAddress xsi:nil="true"/>
				<ns:firmFlagDescr xsi:nil="true"/>
				<ns:commerTitle xsi:nil="true"/>
				<ns:postalAreaDescription xsi:nil="true"/>
				<ns:INiFlagDescr xsi:nil="true"/>
				<ns:postalZipCode xsi:nil="true"/>
			</RgWsPublicBasicRt_out>
			<arrayOfRgWsPublicFirmActRt_out xsi:type="ns:RgWsPublicFirmActRtUserArray"/>
			<pCallSeqId_out xsi:type="xsd:decimal">0</pCallSeqId_out>
			<pErrorRec_out xsi:type="ns:GenWsErrorRtUser">
				<ns:errorDescr xsi:nil="true"/>
				<ns:errorCode xsi:nil="true"/>
			</pErrorRec_out>
		</ns:rgWsPublicAfmMethod>
	</env:Body>
</env:Envelope>""".format(escape(company.gsis_username), escape(company.gsis_password), escape(company.gsis_vat), escape(vat))


    @staticmethod
    def _gr_afm(vat):
        """The bare 9-digit ΑΦΜ if `vat` is a well-formed Greek one (EL/GR
        prefix allowed, checksum valid), else False."""
        vat = (vat or '').strip().upper().replace(' ', '')
        if vat[:2] in ('EL', 'GR'):
            vat = vat[2:]
        if len(vat) != 9 or not vat.isdigit():
            return False
        check = sum(int(vat[i]) * 2 ** (8 - i) for i in range(8)) % 11 % 10
        return vat if check == int(vat[8]) else False

    @api.onchange('vat')
    def _onchange_vat_fetch_gsis(self):
        """Fill a partner from ΑΑΔΕ as soon as its ΑΦΜ is typed.

        The «Στοιχεία από ΑΑΔΕ» button needs a saved record, and a new
        partner cannot be saved without a name -- users had to type a
        throw-away name first. Only while the name is still empty, so an
        existing partner is never overwritten by a stray edit (the button
        stays for that, and for the ΚΑΔ lines). A failed lookup warns
        instead of blocking.
        """
        for partner in self:
            if not self.env.user._is_internal() or partner.name or not partner._gr_afm(partner.vat):
                continue
            company = self.env.company.sudo()
            if not (company.gsis_username and company.gsis_password and company.gsis_vat):
                continue
            try:
                res = partner._get_vies_data(partner.vat)
            except UserError as e:
                return {'warning': {
                    'title': _('Στοιχεία από ΑΑΔΕ'),
                    'message': _('Δεν βρέθηκαν στοιχεία για τον ΑΦΜ %(vat)s: %(err)s',
                                 vat=partner.vat, err=e.args[0] if e.args else e),
                }}
            values = dict(res)
            # ΚΑΔ lines are left to the button: the form shows them read-only
            # (or not at all), so lines set here would vanish on save.
            values.pop('kad_rows', None)
            partner.update(values)

    def get_vies_data_from_vat(self):
        self.ensure_one()
        self.check_access_rights('write')
        self.check_access_rule('write')
        if self.vat:
            res = self._get_vies_data( )
            self._apply_vies_data(res)
