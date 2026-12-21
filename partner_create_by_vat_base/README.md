# Greek VAT Contact Fields

![Greek VAT Contact Fields](static/description/banner.png)

Store Greek tax office, trade name and profession on contacts and companies.

**Greek edition by [Emity](https://emity.gr/)** · Odoo 17 · AGPL-3

## Installation

Add the parent folder to the Odoo addons path. Restart Odoo, update the Apps list and search for partner_create_by_vat_base. Remove the Apps filter to see technical modules. Install with base, base_vat available.

## Workflow

1. Install this dependency before Greek VAT Lookup.
2. On a contact with a VAT number, open Στοιχεία Φορολογίας to record the trade name, tax office and profession.
3. Administrators can configure the GSIS ΑΑΔΕ tab on each company. Leave it empty for manual entry.

This module alone sends no registry requests. Protect database backups because configuration fields are stored on the company record. Review seeded tax offices before use.

## Support and licensing

info@emity.gr · [License](LICENSE) · [Copyright](COPYRIGHT)

Greek edition created and maintained by Emity. Copyright 2026 Emity for its contributions. Includes earlier work credited to Forest and Biomass Services Romania (2015). Original notices retained.

Original project credits include Forest and Biomass Services Romania and the Odoo Community Association (OCA). Emity maintains this Greek edition.
