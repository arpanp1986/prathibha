# Activate the foundation-owned online forms

The existing live forms are linked from the GitHub Pages preview during migration. They depend on the original WordPress hosting and must not be used as the permanent solution.

## One-time owner setup
1. Sign in at https://script.google.com/ with the foundation-controlled Google account (not a volunteer's personal account).
2. Create a project called Pratibha Foundation forms and paste the code from `scripts/create-foundation-forms.gs` into Code.gs. Save and run `createFoundationForms`.
3. Authorise the requested Forms access as the owner. Three draft forms are created; the execution log contains editor and responder links. Re-running a successful setup reuses the drafts.
4. Open each editor. Review field requirements, data collection purpose, privacy notice, retention and who will have access. Address is optional by design; confirm whether a full residential address is actually needed. Contact enquiry includes a message field, whose exact original label was not visible in the public extraction.
5. Publish each form and set responder access to anyone with the link if suitable. Keep editor access and responses restricted to authorised staff. Do not enable response summaries, public spreadsheets or unnecessary sign-in.
6. Test each responder link in a signed-out/incognito window; use dummy data only, confirm receipt in the Forms Responses tab, then delete the test response. Verify the actual staff workflow (including notifications if required).
7. In https://app.pagescms.org/github/arpanp1986/prathibha/main/file/settings, paste the three responder URLs in Volunteer application, Internship application and Contact enquiry. Never paste edit URLs, spreadsheet links, or credentials.
8. Save, verify deployment and repeat the three dummy submission tests through the preview website. Only then mark the form migration complete.

## Owner approval gates
- Verify payment page/recipient and receipt process in Razorpay; do not initiate a payment without permission.
- Supply confirmed social account URLs and approved privacy/terms/refund notices; configure existing CMS fields.
- Confirm consent for published photos, remove temporary slideshow test art if approved, check historic event archive and compare story media.
- Export old WordPress content, media and any form records securely; never copy applicant data into the public repository.
- Verify DNS/email settings and rollback plan. No cutover until approved.

Google Forms is proposed as the no-extra-hosting-cost default; it does not require a custom public form backend. Google account restrictions, storage and usage limits apply. The setup script has not been executed and does not create resources until the owner runs it. Do not share response data or personal information with the public website.

Reference: https://developers.google.com/apps-script/reference/forms

## Owner decision — 2026-12-02
Defer Google Forms activation and any Excel/Google Sheets response integration to final integration. Keep the existing original-site application links and email fallback during the preview stage. The form creation script is retained but must not be executed or connected to a response spreadsheet now. Form submission testing remains a pre-cutover gate. Continue other website parity and design work independently.
