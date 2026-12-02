# Original-site parity review
Reviewed 2026-12-02 against publicly accessible original pages and current repository source. This is not a certification of complete parity: the new preview could not be directly retrieved by the public web tool, and protected forms/payment systems have not been tested end to end.

| Area | Status | Evidence / action |
|---|---|---|
| Header donation | Restored | Original https://pratibhafoundation.org/ links to https://rzp.io/l/t3OSu3Qa8; same URL in CMS. Visible desktop and mobile. |
| Footer action | Restored | Original recurring donation and volunteering invitation, now shared on all pages. |
| Main pages | Present | Home, about, project, SKY, SWWA, COAT, gallery, team, volunteer, internship, contact; extra events, stories, partnership, donate and search pages. |
| Programmes | Main content represented | Original mission, learning models/activities, approach and objectives retained as edited prose. Not a verbatim text migration. |
| Impact and supporters | Present | Existing four counts and seven logos in settings; owner to verify figures and logo labels. |
| Gallery | Present | Original 15 albums / 82 photos migrated; gallery bulk upload supported. |
| Team photographs | Intentional difference | Removed at owner's request. Optional CMS images remain supported. |
| Volunteer application | OPEN | Original https://pratibhafoundation.org/volunteer/ includes name, address, number, qualifications, organisation, availability and skills. Preview links to original form, with email fallback. Foundation-owned draft setup ready; activate and test before cutover. |
| Internship application | OPEN | Original https://pratibhafoundation.org/internship-program/ includes name, address, number, qualification, university, duration and start date. Preview links to original form; independent submission replacement still requires activation and testing. |
| Contact form | OPEN | Original https://pratibhafoundation.org/contact/ includes name, email, number and submission fields; preview links to original form and email until independent form configured. |
| Donation checkout | OPEN | Exact original URL retained, but recipient, live checkout and receipts not independently verified. No payment attempted. |
| Social media | OPEN | Original references social media; exact accounts and destination URLs require confirmation. CMS supports links. |
| Historic painting event | Intentional difference | Original homepage promotes 25 December 2025 competition; new site records it as past, no active registration. Confirm archive and whether new event is planned. |
| Slider and story imagery | REVIEW | Existing original images plus temporary illustrated test slides preserved per owner content freeze; verify remove test slides before production, and compare original story/slider imagery and copy in detail. |
| Search and responsive UI | Present | Automated site and browser tests; direct visual comparison and accessibility review remain pending. |
| Legal, privacy, consent | OPEN | Confirm notices, published image consent, form processing and refund policies. |
| Domain cutover | BLOCKED | Keep original site and DNS unchanged until functional parity gates and owner approval. |

Do not claim full parity while any OPEN or REVIEW item remains. Do not submit personal data to the repository or publish credentials. The approved Editorial theme and CMS are preserved.

## Form migration implementation
See [form activation guide](forms-activation.md). Original forms are temporarily linked from the preview; all three final public responder URLs are configurable through Pages CMS. Setup script creates unpublished Google Forms drafts under the foundation owner account. No applicant data, credentials or response links are committed. A same-domain guard prevents the original-form link from looping if accidentally served after cutover. All form, payment, policy, social and consent gates remain open pending owner verification.

## Owner decision — 2026-12-02
Defer Google Forms activation and any Excel/Google Sheets response integration to final integration. Keep the existing original-site application links and email fallback during the preview stage. The form creation script is retained but must not be executed or connected to a response spreadsheet now. Form submission testing remains a pre-cutover gate. Continue other website parity and design work independently.

## Final design refinement
Approved hybrid programme carousel replaces the image-only rotation; three existing programme photographs are used, temporary test artwork is no longer displayed in the active slider, and all previous assets remain archived. One optional campaign is disabled until an owner supplies valid dates and content. Social links, consent, form integration, payment verification and domain cutover remain final-integration tasks.

## Event management enhancement
One Events CMS entry manages event details, upcoming homepage area and optional promotions. The original historic event remains archived; no current event has been announced. External registration links and final forms remain owner-verified integration gates.
