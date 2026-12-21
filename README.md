# Greek VAT for Odoo 16

**Greek edition by [Emity](https://emity.gr/)** · Odoo Community 16.0 · Greece

Install Greek VAT Lookup to fill contact details from the Greek business registry. Odoo installs the contact fields dependency automatically. For manual data entry alone, install only Greek VAT Contact Fields.

|Module|Purpose|Version|License|
|---|---|---|---|
|[Greek VAT Lookup](partner_create_by_vat/README.md)|Look up a Greek business by VAT number in Contacts.|16.0.1.0.5|[AGPL-3](partner_create_by_vat/LICENSE)|
|[Greek VAT Contact Fields](partner_create_by_vat_base/README.md)|Store Greek tax office, trade name and profession on contacts and companies.|16.0.1.0.2|[AGPL-3](partner_create_by_vat_base/LICENSE)|

## Installation and testing

Use a fresh Odoo 16 database first. Add this repository's root to the addons path, restart Odoo and update the Apps list in developer mode. Remove the Apps filter and search for the module's technical name. See each module's README for examples.

Run the included Odoo tests in a disposable database with the modules installed and the corresponding test tags. The registry tests use simulated data. No production credentials are needed.

## Support

Send the Odoo version, module version and reproduction steps to info@emity.gr. Do not send access credentials, customer records or unredacted logs.

## Licensing

Each module has its own LICENSE and COPYRIGHT files. Emity maintains this distribution.

Earlier AGPL contributions retain their original attribution. This integration is for Greek VAT numbers. Registry requests require a valid company configuration.

[Original VAT project credits](https://apps.odoo.com/apps/modules/8.0/partner_create_by_vat) · Forest and Biomass Services Romania and the Odoo Community Association (OCA).
