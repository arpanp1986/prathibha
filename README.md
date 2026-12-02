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

## Design comparison and CMS onboarding

Three preview themes are supported: Community Roots (green/ivory editorial serif), Bright Futures (teal, centered wide hero), and Editorial (navy/marigold). The home page preview toolbar and `?theme=roots`, `?theme=hope`, `?theme=editorial` select a session-only look; the CMS Website settings > Published website theme sets the real default. Remove the preview toolbar before production.

1. Visit https://app.pagescms.org/ and sign in using GitHub.
2. Install/authorize the Pages CMS GitHub App for **arpanp1986/prathibha only**. This requires the repository owner's explicit approval.
3. Select the repository and main (or use a review branch for a first test edit).
4. Open Homepage & slideshow; upload an approved picture to the media library, add alt text and caption, edit the slide list or interval (3–15 seconds), and save. CMS writes a commit. Review GitHub Actions before promoting.
5. Test Website settings theme selection and saving a draft, then restore the approved value. Confirm nontechnical staff roles and least-privilege access. Do not enter any personal applicant or donor information in the repository.
6. Replace locally hosted illustrations labeled SLIDER TEST with approved original images before launch. Remote images are currently referenced, not fully copied. Preserve existing hosting and DNS until all media are local and external integrations have passed acceptance.

## Browser regression gate

The deployment workflow installs pinned Playwright and Chromium and tests every generated page across three viewport sizes (360, 768, 1440 px) and all three themes. It tests overflow, slideshow controls and rotation, mobile navigation, reduced-motion behavior, search, gallery filtering and theme persistence. The `visual-review` artifact contains full-page screenshots for manual review. External requests are blocked in these tests to prove local fallback behavior; this does not validate the third-party image URLs, donations, CMS authentication, form submissions, Safari or physical devices.

Run locally after building:
    python -m pip install playwright==1.56.0
    python -m playwright install chromium
    python scripts/test_browser.py

## Layout revision V4
Community Roots is now a photo-first layout with wide carousel and alternating programme features; Bright Futures is a participation hub with separate action panel and featured programme; Editorial remains a compact institutional split layout. All headings use nonnegative tracking and readable word spacing. Browser checks distinguish geometry of the three variants. The CMS fields and URL identifiers remain unchanged.

## Approved visual direction — 2026-12-02
The project owner selected Option C (Editorial): institutional, professional and content-led rather than photography-led. Set the CMS default theme to editorial. The visitor-facing theme comparison toolbar is removed; explicit `?theme=roots`, `?theme=hope` and `?theme=editorial` URLs remain available for individual QA pages. Ordinary URLs always respect the published CMS default, even when an older preview preference exists in session storage. Other layouts are retained for future CMS use. No production domain or DNS changes. The slideshow, typography and margins remain intact.

## Content migration audit — 2026-12-02
Expanded SKY, SWWA and COAT from their original public pages, including all named models, mission, approach, activity areas and reasons for each programme. Original user-provided screenshot confirms 33,500+ children, 750+ women, 35+ villages, 850+ volunteers (reporting date unknown); displayed as source-reported totals, not newly audited figures. SBI, Trent and Prakash are user-identified supporters; logo files and remaining names still need original-source verification. No guessed brand identities. Original team portrait links are mapped to the published page entries. Gallery and supporter media need a complete original-source export; registration, application endpoints, policy documents and full local media storage still require verification. Keep DNS and WordPress unchanged.

The original media audit recovered 15 gallery albums (82 photographs) and seven original supporter image URLs. Six supporters were visually identified: SBI, Sahiyar, Trent Limited, Prakash Chemicals International, Inorbit and Centre Square; the seventh original logo remains unnamed pending verification. The media-localise workflow downloads referenced public source images, verifies and optimises them, rewrites content references on a review branch and records failures. Never cancel original hosting or switch DNS until residual external dependencies and consent have been reviewed.

Media migration verified: all 102 referenced original assets downloaded, optimised and committed; zero download failures. The seventh logo was visually confirmed as The Pollination Project. Original source URLs and checksums are retained in docs/media-migration-report.json. Public photos and figures still require foundation approval for final production use.

## Team content management — 2026-12-02
At the owner's request, clear all seven team portrait fields and display compact name/role cards without empty placeholders. Existing imported images remain in the repository/media library, not displayed on the team page. This is not a deletion of public image files or Git history. The /admin/ page is a CMS onboarding hub; actual authenticated editing uses Pages CMS. Open Team members & photos, expand a member, choose or upload an approved JPG/PNG/WebP image, save, and verify deployment. Blank or omitted image fields produce names-only cards. CMS authorization and live save/upload require the owner's GitHub sign-in. No DNS changes.

## Programme editorial revision — 2026-12-02
SKY, SWWA and COAT use a shared content-led template with an overview, in-page navigation, grouped objectives, activity cards and numbered process steps. Content was rewritten against the original programme pages; no programme-specific impact totals or new claims of achieved outcomes were added. All programme groups, nested items, presentation type and images remain editable in Pages CMS. Browser checks cover programme layout, anchors and calls to action. No DNS changes.

## Source-led programme hierarchy — 2026-12-02
Owner prefers original programme information hierarchy to a card-heavy layout. Use one section heading per topic, with all related activities or learning models beneath it in a numbered list; use bold subordinate titles, normal reading-width paragraphs and compact top anchor links instead of a sticky sidebar. COAT retains six activity areas; SKY four learning models; SWWA three core activities. All remain editable as nested CMS items. No DNS changes.

## Programme section visual polish — 2026-12-02
Keep the approved information hierarchy unchanged. Give each major section one lightly tinted editorial panel with restrained borders, internal padding and spacing; use a white panel with fine separators for grouped activities and learning models. Navigation links become compact outlined tiles. Native ordered lists and anchors remain intact; no independent oversized activity cards. Regression tests verify panel styling and hierarchy across responsive viewports. No content, CMS schema or DNS changes.

A live Pages CMS edit confirmed that blank optional fields may be omitted from saved JSON. The structural validation now permits omitted optional fields while rejecting unknown keys and missing explicitly required fields. Existing CMS edits are preserved.

## Deployment performance — 2026-12-02
One workflow selects full or fast validation using the diff from the last successful main deployment. Content JSON and image-only changes with the same published theme use fast mode: structural tests and the published theme on mobile and desktop (34 page layouts), plus the existing interaction tests. Source, CSS, scripts, CMS schema, theme changes, uncertain history and manual runs use full mode (153 layouts). Pinned pip dependencies and the Chromium headless shell are cached; browser launch is checked, with installation fallback. Playwright virtual time exercises slider intervals without real waits. Screenshots are generated on full runs; fast runs attempt a failure screenshot. Active publishing is not cancelled; newer queued pushes supersede older queued pushes, and classification checks all accumulated changes since the last success. No content or DNS changes.

## Gallery bulk uploads — 2026-12-02
Gallery albums now use a native Pages CMS multi-image field (`options.multiple: true`, `unique: true`). The migration retains every existing image in its original album and order. Default alt text is derived from the album title (or optional description prefix); existing generated descriptions are preserved and optional per-image descriptions override the default. Open Gallery, expand an album, choose or upload multiple files in Album photographs, then save. Empty albums are supported. Media filenames are URL-safe. No changes to gallery appearance or DNS. Actual multi-file selection/upload in the authenticated CMS requires owner-side testing.

## Programme photograph uploads
The three programme image fields explicitly select the named Website images library, accept single-image uploads and preserve the existing string path format. The preview link is not an upload button. Use Pages CMS's separate selection/upload control; the hosted interface itself is not under repository control. Media paths remain /uploads; no existing image or page content is changed. The editor-side upload flow remains to be verified in an authenticated session.

## Programme finishing pass — 2026-12-02
Consolidated the three historical programme CSS layers into one. Removed the legacy step timeline connector (its more specific `:not(:last-child)::after` selector had survived the previous reset), retained native list numbering and made the outer panel accent, border, radius and padding consistent. Editorial panels use warm ivory, soft blue-grey and white; alternative themes use matching muted accents. Target links receive a restrained highlight. Browser regressions verify that no item pseudo-element creates a line and all panels use the same border and padding. No copy, CMS or DNS changes.

## Programme image picker improvement — 2026-12-02
The owner's CMS screenshot showed that a populated single-image field has only preview and remove controls. Changed SKY, SWWA and COAT to the same native multi-image picker as Gallery, preserving their existing image paths as one-item arrays. Editors can add a replacement before removing or reordering the old selection. Only the first valid selected photo appears in the programme overview and programme cards; empty selections remove the overview photo column. Tests cover migration shape, multiple selections, replacement, reordering and empty selections. The exact hosted CMS controls still require authenticated owner verification. No website content other than the image field representation, design or DNS changes.

## CMS image-edit regression fix — 2026-12-02
Actual SKY image-only CMS save (b85ea81) omitted the empty `items` property from the final text section, triggering `KeyError: items` in structural validation. Both structural and browser tests now treat absent or null optional nested item arrays as empty; the renderer follows the same contract. Optional section introductions may be absent. Independent expected section/item counts, required headings, image references and browser layout checks are retained. Added a fixture reproducing the CMS omission for all three programmes. No content edits or DNS changes.

## Nonprofit design benchmark refresh — 2026-12-02
References: Kanopi's 2026 nonprofit design guide (https://kanopi.com/blog/best-nonprofit-websites/); Numiko nonprofit design review (https://numiko.com/insights/the-best-non-profit-websites-2026); Webby charitable/nonprofit winners (https://winners.webbyawards.com/winners/websites-and-mobile-sites/general-desktop-mobile-sites/charitable-organizationsnon-profit). Adapted mission-first messaging, early visible impact, consistent typography, clear actions and content-led storytelling. Editorial theme gets a navy mission hero with contained original images, lighter impact dashboard above programmes, consistently styled programme cards with contained photos, improved navigation/keyboard focus, cohesive reading pages, gallery and footer. Other themes retain existing layouts. No copy, image files, image selections, CMS configuration, payment links or DNS changed. No new font or animation dependency. Browser tests check the new section order, hero contrast and image treatment; existing 153 layout checks remain.

## Original-site parity review — 2026-12-02
Restored the exact global Donate now label and direct original Razorpay destination (CMS-configured `donation_url`, currently https://rzp.io/l/t3OSu3Qa8). The header button remains visible outside the collapsed mobile menu and the footer has donation/volunteer calls to action on every page. Tested link/visibility/touch size across all themes and screen sizes. The payment page was not accessible for independent recipient verification; do not conduct test payments without approval. Content/media selections and DNS unchanged. See `docs/original-site-parity.md` for remaining migration gates.

## Functional migration — form handoff
All three original forms are reachable from the preview, with email fallback. A foundation-owned Google Forms creation script and activation instructions are in `scripts/create-foundation-forms.gs` and `docs/forms-activation.md`. The original WordPress forms are temporary only; DNS cutover requires activated and verified independent form URLs. No data is submitted to GitHub. Automated tests validate the link destinations and public-page behaviour, not actual external submission. Payment, social and policy verification remain open.

## Owner decision — 2026-12-02
Defer Google Forms activation and any Excel/Google Sheets response integration to final integration. Keep the existing original-site application links and email fallback during the preview stage. The form creation script is retained but must not be executed or connected to a response spreadsheet now. Form submission testing remains a pre-cutover gate. Continue other website parity and design work independently.

## Approved hybrid homepage carousel — 2026-12-02
Three permanent programme slides use the existing SKY, SWWA and COAT photographs and the approved messaging. Existing intro and static H1 are preserved; the old photo-only slide fields and assets remain archived but are not rotated. CMS edits independent headlines, messages, photographs, captions, ordering and action labels. One optional campaign uses an explicit enable flag and inclusive IST start/end dates; invalid or incomplete campaigns are excluded. The date window is evaluated at runtime, without requiring a deployment at midnight. Campaign disabled initially. Desktop interval defaults to 12 seconds; mobile and reduced-motion default to manual. Manual navigation pauses rotation, focus is retained, touch supports horizontal swipe, only active content is interactive, non-first photographs load on demand, and layout reserves space for messages. Existing programme cards stay visible below the hero even without JavaScript. The approved Editorial palette, original donation URL, existing content and deferred integration decisions are preserved. Social account URLs still require verification before adding links. No DNS or form activation changes.

## Carousel regression correction
Both failed runs (46864315888 and 46864467587) stopped at the legacy white H1 assertion. The approved carousel's permanent heading is pale blue (#e5edf2), while each slide H2 is white (#ffffff). Browser tests assert both exact colors. Static asset checks now also cover deferred `data-src` image paths. No website design or content changes.

## Unified events & promotions
Events CMS is the single source of truth for upcoming event cards, fourth slider position, announcement bars and optional modal. Existing 2025 event retained. All optional promotional surfaces except homepage feature default off. Runtime IST date checks and session-scoped dismissal; archive automatically updates. See `docs/events-cms.md`. No invented event, form integration or DNS changes.
