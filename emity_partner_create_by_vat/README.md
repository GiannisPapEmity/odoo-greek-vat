# Greek VAT Lookup

![Greek VAT Lookup](static/description/banner.png)

Look up a Greek business by VAT number in Contacts.

**Greek edition by [Emity](https://emity.gr/)** · Odoo 18 · AGPL-3

## Installation

Add the parent folder to the Odoo addons path. Restart Odoo, update the Apps list and search for emity_partner_create_by_vat. Remove the Apps filter to see technical modules. Install with base, base_vat, partner_create_by_vat_base available.

## Workflow

1. Install Greek VAT Contact Fields and this module. An administrator enters the company’s GSIS credentials and VAT number in the GSIS ΑΑΔΕ tab.
2. Open Contacts and enter a valid Greek VAT number on a new contact with an empty name. Check the returned business name, address, tax office and activity before saving.
3. On a saved contact, select Στοιχεία από ΑΑΔΕ to refresh available details and activity codes. This can replace previous values.

Uses the Greek AADE/GSIS registry service. A lookup sends the requested VAT number and company authentication data to GSIS over HTTPS. Use authorised credentials. This is not an EU VIES check.

## Support and licensing

info@emity.gr · [License](LICENSE) · [Copyright](COPYRIGHT)

Greek edition created and maintained by Emity. Copyright 2026 Emity for its contributions. Includes earlier work credited to Forest and Biomass Services Romania (2015). Original notices retained.

Original project credits include Forest and Biomass Services Romania and the Odoo Community Association (OCA). Emity maintains this Greek edition.
