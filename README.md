# Pratibha Foundation website — migration preview

Target: arpanp1986/prathibha. The original website and DNS settings remain unchanged. This is a review build, not a production cutover. The preview uses noindex metadata to discourage search indexing until approval.

## Run locally

Requires Python 3.12 (standard library only). No Node, PHP, database, paid host or build-time network dependencies.

    python scripts/build.py
    python scripts/test_site.py
    python -m http.server 8000 --directory dist

Open http://localhost:8000. The source is content/*.json, assets/, scripts/build.py. dist is generated.

## Publish

In Settings → Pages, select GitHub Actions. Run the included workflow from the Actions tab. The expected project URL is https://arpanp1986.github.io/prathibha/ (not yet verified live). Review the preview before connecting any domain.

## Edit content and upload pictures

Open https://app.pagescms.org/ and authorize the Pages CMS GitHub App for this repository only. Select main, confirm .pages.yml is accepted, and test a draft change on a branch first. Editors can change homepage, programme copy, team, gallery albums and photos, events, stories, contact details, form links, supporters and impact stats. Files are saved to GitHub; GitHub Actions rebuilds and publishes. Uploads are stored in uploads/; image fields save /uploads/... converted to deployment-relative paths by the generator. Do not put applications, donor information, secrets, or photos lacking publication consent in GitHub. The hosted CMS is a separate service; review current terms and access controls. A GitHub editor fallback is available via content files. CMS auth/save has not been live-tested.

## Functional migration and launch gates

- Source public pages reviewed: /, /about/, /team/, /project/, /sky/, /swwa/, /coat/, /gallery/, /volunteer/, /internship-program/, /contact/. URL paths preserved. Search, stories, events, partner and donation pages added. Content is a rewritten initial migration, not a complete WordPress export.
- Gallery: all 14 named albums represented by one original photo URL each, not all original photos. Team has names/roles but no original portraits. Supporter logos, social links, confirmed impact figures and legal policies need supplied source data. Do not invent these. The old 2025 painting competition is archived, registration disabled. Add verified event-specific artwork if available.
- Public media URLs currently refer to original WordPress host; direct download was blocked in the authoring environment. DO NOT cut over DNS while these links remain. Run python scripts/import_media.py on a networked machine with permission to reproduce images, import the full authorized WordPress media export (including team photos, supporters), review child photo consents, update CMS fields, and rebuild. Verify all images locally.
- The donation button uses the original published Razorpay link, but the payment page was not verifiable. Test recipient, payment flow, receipt, refunds and compliance with the foundation before launch. No card data handled by site.
- Original volunteer and internship forms use WordPress backend. Create authorized secure replacement hosted forms (e.g. Google Forms owned by foundation); configure links in settings. Volunteer form should cover name, address, phone, qualification, organization, available weekdays, skills; internship form name, address, phone, qualification, university, duration and starting date. Confirm email fields, consent, retention and staff notification with foundation. Contact form likewise configure hosted form if needed. Until configured pages offer explicit email enquiry fallback, not a live application submission. Never commit applicants' details to the public repository.
- Verify actual current policy content (privacy, terms, refunds), social links, events and all original hidden/plugin-backed functions with WordPress owner. CMS fields accept policy links; do not launch with missing required legal notices. Obtain foundation approval of copy, photos and brand. Review accessibility, mobile browsers and real integrations.
- Back up WordPress files, media and database. Preserve MX/TXT email records; configure verified custom domain in GitHub Pages and DNS only after successful review. Plan rollback. Keep original hosting until all dependencies are migrated and production acceptance complete. Confirm GitHub Pages acceptable-use and external donations arrangement. Remove the preview noindex metadata at production approval.

## Tests

test_site.py checks 17 page outputs, internal link and asset targets, heading presence, duplicate IDs, image alt attributes and existence of CMS content files. Browser interaction, external services, CMS authentication and delivery are separate acceptance checks.
