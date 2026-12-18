# DoulaShield Changelog

All notable changes to this project are documented here.

Format: `## [version] — YYYY-MM-DD`. Changes accumulate under `[Unreleased]`; on each release that section is renamed to the new version and a fresh `[Unreleased]` stub is added above it.

Semver guide — **patch** (1.0.x): bug fixes, infra; **minor** (1.x.0): new features; **major** (x.0.0): breaking auth/schema changes.

---

## [Unreleased]

---

## [1.75.28] — 2026-12-18

### Fixed
- **OAuth login redirect**: When an unauthenticated doula was sent to `/oauth/authorize` (e.g. from NurturHer), logging in now returns her to the original consent screen with all OAuth parameters intact, instead of redirecting to the dashboard. The auth guard encodes the full current URL as a `returnTo` query parameter; the login page reads it after sign-in and validates it is a safe relative path before redirecting. `useSearchParams` is wrapped in a `Suspense` boundary so the login page continues to prerender statically.

---

## [1.75.27] — 2026-12-05

### Fixed
- **Production crash**: `GET /api/v1/patients` and all patient endpoints returned HTTP 500 with a Pydantic `ValidationError` (`due_date Field required`) after migration 0083 added `due_date` to `PatientRead` without a default value. Fixed by adding `= None` defaults to `due_date` and `ma589_signed_date` in `PatientRead`, and passing `due_date` in the `_to_read()` service helper.

---

## [1.75.26] — 2026-12-05

### Added
- **Gestational week guidance on visit cards**: Each prenatal and postnatal visit card now shows the handbook's recommended week range (e.g., "Wk 16–24" for Prenatal 2, "Wk 1–2 postpartum" for Postnatal 2). These are purely informational — no visits are blocked.
- **Soft timing indicators**: When a client's due date is set, a small green dot (on schedule) or amber dot (outside typical window) appears on each incomplete prenatal visit card, with a tooltip showing the client's current gestational age. For postnatal visits, the same indicator uses the birth date from the Labor visit record.
- **Estimated due date field**: Added optional "Estimated due date" date input to the new-client form and the client profile edit form. Due date is used only to calculate the timing indicators; it is never required.
- Added `due_date` column to `patients` table (Alembic migration 0083, nullable).

---

## [1.75.25] — 2026-12-05

### Documentation
- Updated MANUAL.md to cover all features added since v1.73.0 (9-month gap):
  - **CAQH**: Corrected re-attestation cycle from 90 days to 120 days (every 4 months) in three places; fixed expiry warning threshold to 14 days
  - **Availity**: Added in-app setup guide paragraph under credentialing settings
  - **MCO Contracting**: Added Contract Review Checklist subsection
  - **Documenting Visits**: Added "Topics for This Visit" tappable checklist panel; added OCR next-appointment pre-fill note; added Visit Notes removal note; added Printable Visit Handbook subsection
  - **Service Agreements**: Added Agreement Status card on client profile; added Overview/Agreement tab navigation; added View PDF at all statuses (inline iframe); added Voiding a sent agreement; added client email with signed PDF attachment and 365-day view link
  - **NurturHer**: Added OAuth connection flow ("Connecting Your Account" subsection) and Agreements hub page

---

## [1.75.24] — 2026-12-05

### Fixed
- "View PDF" button now always visible whenever an agreement exists, regardless of rendered_html status.

---

## [1.75.23] — 2026-12-05

### Added
- "View PDF" button now appears in the Agreement section for all agreement statuses (draft, doula signed, sent, viewed, fully signed), allowing the doula to preview the generated PDF at any stage.
- Clicking "View PDF" renders the PDF inline in the page; clicking again (or "Close") dismisses it.
- PDF served with `Content-Disposition: inline` so browsers display it in-tab.
- "Download PDF" button remains available for fully signed agreements.

---

## [1.75.22] — 2026-12-05

### Fixed
- Template field values stored with underscores (e.g. `response_time = "same_day"`) now appear as plain words ("same day") in the agreement. Affects: Visit length, Contact hours, Response time, On-call end, Payment schedule, Refund terms.
- Removed redundant blank-signature-line table appended to PDFs. Timestamps are already embedded in the signed agreement body; the duplicate section was unnecessary.

---

## [1.75.21] — 2026-12-05

### Added
- Signed agreement is now visible inline on the Agreement screen (doula dashboard) for all statuses, including `fully_signed`. The header reads "Signed agreement" once fully signed.
- After client signs, a 365-day view token is created and included in the confirmation email as a "View signed agreement" button, letting the client re-open the signed document any time.
- The signed agreement PDF is now attached to the client confirmation email (`service-agreement.pdf`).
- Visiting the view link shows the full signed agreement in read-only mode. Attempting to sign a fully-signed agreement via its view link returns HTTP 409.

---

## [1.75.20] — 2026-12-05

### Fixed
- Private Pay section was included in Medicaid agreements (regex `\[(\w+)\]` couldn't match `[Private pay]` because of the space). Fixed with `[^\]]+` and `re.escape` so conditional blocks with spaces in their names are handled correctly.
- Services listed with underscores (e.g. `labor_support`) — now rendered as title-cased words ("Labor Support").
- Six `{{placeholder}}` fields left blank in generated HTML: Agreement date, Start date, Medicaid covered services, Mother's cost under Medicaid, PCB certification number, Client Medicaid plan. All now populated from available data at generation time.
- `{{Doula signed at}}` and `{{Client signed at}}` now stamped with the actual UTC timestamp after each respective signing step.

---

## [1.75.19] — 2026-12-05

### Fixed
- `POST /api/v1/agreements` crashed with `AttributeError: 'list' object has no attribute 'items'` because the v1.75.17 fix incorrectly treated `payment_methods` as a dict. The JSONB column stores a list (e.g., `["Cash", "Zelle"]`). Fixed with an `isinstance` check that handles both list and dict formats.

---

## [1.75.18] — 2026-12-05

### Fixed
- Void button was missing for agreements in `sent` and `viewed` status. Added Void button alongside "Resend Link" so doulas can void a sent agreement and regenerate it.

---

## [1.75.17] — 2026-12-05

### Fixed
- Agreement text showed raw `{{field name}}` placeholders instead of values: `generate_agreement` built `merged_fields` from SQLAlchemy column names (e.g. `legal_name`, `private_pay_fee_cents`) but the base text uses human-readable keys (e.g. `{{Doula legal name}}`, `{{Private-pay fee}}`). Fixed by replacing the generic column-name dump with an explicit mapping to every `{{...}}` placeholder used in `agreement_base_v1.md`. Monetary amounts (fee, deposit) are now formatted as `$N,NNN`. Client name is decrypted from `patient.name_encrypted`.

---

## [1.75.16] — 2026-12-05

### Fixed
- Signing page showed "Link not available" for all clients: the sign router used `prefix="/sign"` and was registered in `router.py` with no additional prefix, so the backend served `GET /api/v1/sign/{token}`. The frontend called `GET /api/v1/public/sign/{token}` — a 404 for every token. Fixed by registering the router with `prefix="/public"` so all signing endpoints are served at `/api/v1/public/sign/…`.

---

## [1.75.15] — 2026-12-05

### Fixed
- Signing page showed "Link not available" for all clients: `get_signing_page` passed 5 wrong/extra fields to `SigningPageResponse(...)` and omitted 4 required ones (`token_type`, `agreement_summary`, `doula_name`, `otp_required`), causing a Pydantic `ValidationError` → HTTP 500. Fixed by fetching the provider's name, building `agreement_summary` from `merged_fields`, and constructing the response with the correct field names.
- OTP verification endpoint accessed `body.otp_code` but `OtpVerifyRequest` declares the field as `code` — fixed to `body.code`.

---

## [1.75.14] — 2026-12-05

### Fixed
- Agreement emails were never sent to clients: `send_signing_link` and `sign_as_client` both committed to the DB but never called any email function. Added `send_agreement_signing_link` and `send_agreement_signed_copy` to `email_service.py` and wired them into the two service functions. Client receives the signing link by email when doula clicks "Send"; both client and doula receive confirmation when the client signs. Email failures are caught and logged — they do not crash the endpoint.

---

## [1.75.13] — 2026-12-05

### Fixed
- `POST /api/v1/agreements/{id}/send-signing-link`: `AttributeError: 'SendSigningLinkRequest' object has no attribute 'return_url'` — `SendSigningLinkRequest` schema now declares `return_url: str | None = None`

---

## [1.75.12] — 2026-12-05

### Fixed
- `POST /api/v1/agreements`: `IntegrityError: null value in column "template_version"` — `ClientAgreement` constructor now passes `template_version=template.version`

---

## [1.75.11] — 2026-12-05

### Fixed
- **"Could not create agreement" crash** (`null value in column "client_agreement_id"`): `generate_agreement()` added the new `ClientAgreement` to the SQLAlchemy session but did not flush before calling `_record_event`, so `agreement.id` was still `None`. Added `await db.flush()` after `db.add(agreement)` to assign the PK before creating the FK reference. Also removed a duplicate `db.add(AgreementEvent(...))` block and an unreachable post-commit orphan-fix block that were left over from an earlier incomplete attempt to work around this.

---

## [1.75.10] — 2026-12-05

### Fixed
- **"Failed to generate agreement" crash**: `agreement_service.generate_agreement()` accessed `template.includes_labor_support` and `template.includes_insurance`, neither of which exist on the `AgreementTemplate` model. Corrected to `template.labor_support_included` (actual boolean column) and `bool(template.insurance_carrier_policy)` (nullable string column) respectively.

---

## [1.75.9] — 2026-12-05

### Fixed
- **Service Agreement template shows no service checkboxes**: the settings page called `GET /api/v1/codes/services` which did not exist — service codes were only exposed under the NurturHer OAuth integration path. Added a public `GET /api/v1/codes/services` endpoint (no auth required) backed by the `service_codes` table so the agreement template builder can load the service list.

---

## [1.75.8] — 2026-12-05

### Fixed
- **Service Agreement settings unreachable**: the full Service Agreement Profile form (`/settings/service-agreement`) existed but had no link from the main Settings page. Added a "Service Agreement Profile" card with a "Set up →" button to Settings so doulas can fill in their agreement template.

---

## [1.75.7] — 2026-12-05

### Fixed
- **Agreement readiness endpoint 500**: `AgreementTemplate` model has no `is_active` column; `get_latest_template` was crashing with `AttributeError` on every call to `GET /agreements/readiness/{patient_id}`. Removed the `is_active` filter and query by `created_at DESC` instead. Removed the dead "deactivate previous templates" logic from `save_template` for the same reason.
- **NameError in exception handler**: `_unhandled_exception_handler` in `main.py` referenced `logger` which was not defined in that scope; replaced with `logging.getLogger("doulashield")`.

---

## [1.75.6] — 2026-12-05

### Fixed
- **CORS blocked on unhandled exceptions**: added a global `Exception` handler registered with FastAPI's `ExceptionMiddleware`. Unhandled Python exceptions now produce a 500 JSON response *inside* the middleware chain (through `ExceptionMiddleware`), so the response travels back through `AuditMiddleware`, `SecurityHeadersMiddleware`, and `CORSMiddleware` and receives CORS headers. Previously, unhandled exceptions propagated past all user middleware to Starlette's `ServerErrorMiddleware`, which used the original ASGI `send` with no CORS wrapper. The handler also logs the full traceback so Railway logs show the actual error.

---

## [1.75.5] — 2026-12-05

### Fixed
- **CORS headers missing on 500 responses**: moved `CORSMiddleware` to the outermost position in the middleware stack. Previously it was innermost, so when the route handler threw an exception, `BaseHTTPMiddleware` (used by `SecurityHeadersMiddleware` and `AuditMiddleware`) generated the error response before `CORSMiddleware`'s `send` wrapper could add the `Access-Control-Allow-Origin` header — causing the browser to report the 500 as a "CORS blocked" error instead of an HTTP error. CORS headers are now added to all responses including error ones.
- **Startup log**: logs the final CORS allowed-origins list at startup for Railway log inspection.

---

## [1.75.4] — 2026-12-04

### Infra
- **Build**: approved install scripts for `sharp` and `unrs-resolver` in `package-lock.json`, silencing the npm 11 `install-scripts` warning in Vercel build output.

---

## [1.75.3] — 2026-12-04

### Fixed
- **CORS blocking agreement endpoints**: the backend now automatically adds the `www` / non-`www` counterpart of `FRONTEND_ORIGIN` to the allowed-origins list, so requests from `https://www.doulashield.com` are accepted even when `FRONTEND_ORIGIN` is set to `https://doulashield.com` (and vice versa). Previously this required a manual `CORS_EXTRA_ORIGINS` entry.

---

## [1.75.2] — 2026-12-04

### Fixed
- **Startup crash on Railway**: `app.core.oauth_deps` imported `get_db` from `app.core.db` (a non-existent module), causing a `ModuleNotFoundError` at uvicorn startup that prevented the healthcheck from ever responding. Fixed the import to `app.dependencies` where `get_db` is actually defined.

---

## [1.75.1] — 2026-12-04

### Fixed
- **Agreement page load error**: corrected all frontend API URL and body mismatches that caused "Could not load agreement data." — readiness check path param, list endpoint patient filter, generate body, sign-doula URL, send-signing-link URL, PDF binary download, removed non-existent amend endpoint call.
- **Agreement list on client profile**: fixed the agreements fetch URL introduced in 1.75.0 (used non-existent patient-scoped route).
- **Backend**: added optional `?patient_id=` query param to `GET /api/v1/agreements` so either page can filter agreements by client without a separate endpoint.

---

## [1.75.0] — 2026-12-04

### Added
- **Agreement card on client profile**: the main client profile page now fetches the client's agreements alongside visits and claims and shows a compact "Service Agreement" status card (e.g. "Draft — sign as doula", "Fully signed · 2026-11-30") with a View/Set up link.
- **Overview | Agreement tab navigation**: both the client profile page and the agreement sub-page now show a consistent tab row so doulas can switch between the overview and the full agreement workflow without knowing the URL.
- **Non-NurturHer agreement flow**: clarified that agreements can be generated for any client added directly in DoulaShield — the backend already supports this (`nh_referral_id` is optional); no additional setup required.

---

## [1.74.1] — 2026-12-01

### Fixed
- **OAuth consent screen** (`/oauth/authorize`): corrected `user.first_name`/`user.last_name` reference to `user.full_name` to match the `User` type definition; fixes Vercel TypeScript build error.

---

## [1.74.0] — 2026-12-01

### Added
- **NurturHer Integration Frontend (6 pages)**:
  - `/signup` — Account creation pre-filled from NurturHer query params; redirects to OAuth consent on success when `ref=nurturher`.
  - `/oauth/authorize` — OAuth consent screen showing requested scopes with friendly labels; Approve / Deny flow.
  - `/settings/service-agreement` — Agreement profile builder with service-code checkboxes, package details, availability, and payment-type fields; validates required fields before saving.
  - `/clients/[clientId]/agreement` — Full agreement lifecycle UI: readiness checklist with fix links, Generate, Sign as Doula, Send to Client (email or SMS), Amend, Void, End, Download PDF.
  - `/sign/[token]` (public, no auth) — Mobile-first client signing page with optional OTP verification, "In short" summary card, full agreement scroll, and typed-name signature.
  - `/agreements` — Hub listing all clients with direct links to their agreement tab.

---

## [1.73.0] — 2026-12-01

### Added
- **NurturHer ↔ DoulaShield Integration**: Full OAuth 2.0 / PKCE authorization server so NurturHer can connect on behalf of a doula. Scopes: `referrals:write`, `referrals:read`, `profile:read`.
- **Referral Intake API** (`POST /api/v1/integrations/nh/referrals`): NurturHer can send new client referrals with idempotency support. A `Patient` record is created automatically and a `DS-C-XXXXXXXX` client ID is returned.
- **MA 589 Doula Recommendation Tracking**: New fields on the `patients` table (`ma589_status`, `ma589_file`, `ma589_practitioner_name`, `ma589_practitioner_credentials`, `ma589_signed_on`). Medicaid-card upload endpoint extended to accept `document_type: "ma589"` routed to a separate storage path.
- **Service Agreement System**: Doulas can build an agreement template in Settings. Per-client agreements are generated from the template, rendered to HTML (with conditional Medicaid / private-pay / labor-support blocks), exportable as PDF via reportlab, and tracked through statuses: `draft → doula_signed → sent → fully_signed → voided / ended / amended`.
- **Public Signing Page** (`GET /api/v1/sign/{token}`): Mobile-first, no-auth page where clients sign electronically. Supports OTP verification for NurturHer redirect links.
- **Outbound Webhook Dispatcher**: HMAC-SHA256-signed events (`X-DoulaShield-Signature: t={ms},v1={hmac}`) with retry schedule 1→5→15→60→360 min; permanent failure after 48 h. Retry job runs every 5 min via APScheduler.
- **Agreement Summary API** (`GET /api/v1/integrations/nh/referrals/{id}/agreement-summary`): NurturHer can poll agreement status and key terms.
- **Code List APIs** (`/integrations/nh/codes/medicaid-plans`, `/service-codes`): 9 PA MCOs and 13 service codes pre-seeded.
- **14 Alembic migrations** (0069–0082): OAuth tables, `nh_referrals`, `webhook_deliveries`, agreement tables, `medicaid_plans`, `service_codes`, MA 589 patient columns, seed data.

---

## [1.72.0] — 2026-12-01

### Added
- **Active Subscription Revenue section in Executive Analytics Dashboard**: A new section now appears between "Platform Health" and "Lead Funnel" showing subscription status breakdowns for both individual providers and agencies. Includes estimated MRR (computed from active seat counts × known rates), total active agency seats, enrollment-tier-enabled agency count, and status breakdowns (active / trialing / past due / canceled) for each channel. MRR estimation is noted as an approximation; Stripe remains the source of truth for actual billing.
- **`INDIVIDUAL_MONTHLY_PRICE_CENTS` and `ENROLLMENT_TIER_MONTHLY_PRICE_CENTS` config settings**: New backend environment variables (integer cents) that power the MRR calculation in the executive dashboard. Default to 0 until set.

---

## [1.71.2] — 2026-11-15

### Added
- **MCO Contract Review Checklist in Enrollment Status — Stage 3**: A collapsible reference card now appears at the top of the MCO Contracting tab. When a doula receives a contract from an MCO, they can expand it to see what to verify before signing: NPI and billing NPI, service codes and PA Medicaid rates (T1032/T1033), service counties, timely filing limits, re-credentialing cycle, termination notice period, exclusivity clauses, prior authorization requirements, and claims submission channel.

---

## [1.71.1] — 2026-11-06

### Changed
- **Topics for this visit checkboxes are now interactive**: Each topic in the visit reference panel can be tapped to check it off. Checked topics are shown with a blue filled checkbox and persist in device storage across page reloads, so the doula can step away and return without losing progress. Checked topics are cleared automatically when the visit form is saved.

---

## [1.71.0] — 2026-11-06

### Added
- **Topics for this visit reference panel on visit forms**: Each visit form now shows a collapsible "Topics for this visit" accordion above the scan button. Expanding it displays the handbook's per-visit checklist — the same topics printed on the physical SOAP note page — so the doula can review what to cover without opening the handbook separately. Topics are shown for all 12 standard visit types (Prenatal 1–6, Labor, Postnatal 1–6); Crisis/Loss visits have no predefined handbook checklist and show no panel.

---

## [1.70.9] — 2026-11-06

### Added
- **OCR captures next appointment date from handbook scan**: The "Next Appointment Date" footer line printed on every handbook page is now extracted by the OCR scan. When a date is read and there is a subsequent visit slot (e.g. scanning Prenatal 1 → Prenatal 2), a green banner appears below the scan button showing the date and offering a one-tap "Pre-fill [next visit] →" link. Clicking navigates to that visit's page with the `scheduled_at` field pre-filled, eliminating manual re-entry.

### Changed
- **Removed redundant "Visit Notes" textarea from prenatal/postnatal/crisis-loss visit pages**: The field was left over from the original plain-text note format. SOAP fields (Subjective, Objective, Assessment, Plan) now capture all clinical documentation from handbook scans; the extra textarea was no longer populated and created confusion about where to write notes.

---

## [1.70.8] — 2026-11-06

### Changed
- **Handbook scan: camera-only mode restored (HIPAA)**: The scan button now opens the rear camera directly instead of showing the full iOS file picker (camera + photo library). Allowing library access is a HIPAA concern — a doula could select a stored photo of a different client's handbook page, or PHI photos could accumulate in an unprotected personal camera roll that auto-syncs to iCloud. The previous `capture="environment"` implementation crashed the iOS PWA because it triggered the camera via a programmatic JavaScript `.click()` on a hidden input; iOS does not reliably restore PWA focus after the camera closes when triggered that way. The fix uses a `<label>` element that wraps the hidden input — the user taps the visible label directly (a genuine user gesture), which iOS handles correctly and returns to the app after the photo is taken.

---

## [1.70.7] — 2026-11-06

### Fixed
- **Handbook scan crash with `claude-haiku-5-5`**: The model returns an extended-thinking `ThinkingBlock` as the first content item before the `TextBlock` that contains the JSON. The code was accessing `msg.content[0].text` unconditionally, which threw `AttributeError: 'ThinkingBlock' object has no attribute 'text'` on every OCR request. Fixed by scanning `msg.content` for the first item with a `.text` attribute (the actual text block). Same fix applied to the SOAP-translate path.

---

## [1.70.6] — 2026-11-06

### Fixed
- **Handbook scan "Could not read the file" (JSON parse failure)**: `claude-haiku-5-5` occasionally wraps its JSON response in prose (e.g. "Here is the extracted data: {...}"). The previous parser only stripped Markdown code fences when the response started with ` ``` `, so any leading prose caused `json.loads()` to fail with a `JSONDecodeError` → "Could not read the file". The extractor now uses `find('{')`/`rfind('}')` to locate the outermost JSON object regardless of surrounding text. Same fix applied to the SOAP-translate path.
- **Handbook scan populated no fields**: The visit config sent `page_type: "prenatal"` for all prenatal, postnatal, and crisis/loss visits. The `prenatal` OCR prompt extracts `{entry_date, entry}` — it never reads the SOAP sections. The handbook pages use SOAP note format, so the config now sends `page_type: "soap_note"`, which extracts `{visit_date, subjective, objective, assessment, plan}` and populates all four SOAP fields in the visit form.
- **Handbook scan button closes the app on iOS**: Tapping "Take photo" on an iPhone caused DoulaShield to close entirely. The root cause was `capture="environment"` on the hidden file input, which forces the camera open directly. On iOS in PWA standalone mode, returning from the camera this way sometimes navigates to the home screen instead of back to the app. Removed the attribute — iOS now shows its standard "Take Photo or Video" / Photo Library picker, which correctly returns to the app every time.

---

## [1.70.3] — 2026-11-06

### Fixed
- **Handbook scan "Could not read the file" error**: Smartphone photos taken at full camera resolution (12–50 MP) exceeded Anthropic's recommended image size limit (~1568 px longest side), causing the API to reject them with an HTTP 400 error that surfaced as the misleading "Could not read the file" message. The OCR service now automatically resizes any image whose longest side exceeds 1568 px before sending it to the API. Also updated the model from `claude-haiku-4-5-20251001` to `claude-haiku-5-5` across all OCR and SOAP-translate calls, and improved error logging to distinguish API-key authentication failures from image-quality failures.

### Security
- **Cloudflare Turnstile verification added to public lead endpoints**: the landing page now sends a `turnstile_token` on every `/public/leads/{webinar,quiz,contact}` submission. The backend verifies it server-side against Cloudflare's `siteverify` API (`app/services/turnstile_service.py`) before accepting a lead. Fail-open until `TURNSTILE_SECRET_KEY` is set (so this deploys safely with no env var configured yet) and fail-open on a Cloudflare-side outage (so a third-party incident doesn't block lead capture); fails closed — missing or invalid token rejected with 403 — once the secret key is set and Cloudflare responds normally.

### Added
- **`webinar_part_at_cta` captured on quiz/contact leads**: the landing page's multi-part webinar feature already sent this field (which part of a webinar series the visitor was on when they clicked through to the quiz or contact form) alongside the existing `webinar_reached_at`/`webinar_cta_clicked_at` fields, but nothing stored it — FastAPI silently dropped the unrecognized field. Added to `QuizLeadCreate`/`ContactLeadCreate` and stored in `lead_data` alongside the other two engagement fields, for both new leads and duplicate-lead updates.

---

## [1.70.2] — 2026-10-29

### Added
- **Availity in-app onboarding guidance**: Both Availity credential entry screens now include a path clarifier and a collapsible "How to get these credentials" disclosure with step-by-step instructions. `/settings` covers the independent-doula path (personal NPI + Tax ID); `/billing-admin/settings` covers the agency path (group NPI + EIN), including payer enrollment steps for all supported PA Medicaid MCOs.

---

## [1.70.1] — 2026-10-21

### Fixed
- **Visit sheet no longer shows cover page**: When opening the handbook filtered to a specific visit (`?visit=prenatal_1` etc.), the cover page is now hidden so only the single requested visit sheet prints.

---

## [1.70.0] — 2026-10-21

### Added
- **Printable visit handbook**: A self-contained 15-page letter-size HTML file (`/handbook/doulashield-visit-handbook.html`) covering all 14 visit types (cover + 6 prenatal + 2 labor + 6 postnatal). Each page includes a topic checklist and SOAP note fields (Subjective / Objective / Assessment / Plan) whose labels match the OCR upload endpoint so photographed pages auto-populate visit forms. The file is fully self-contained (logo embedded as base64) for offline printing.
- **Print Handbook button on client detail page**: Opens the full handbook pre-filled with the client's name, date of birth, and MCO via URL query parameters.
- **Print Visit Sheet button on visit page**: Opens only the matching visit page (e.g. `?visit=prenatal_2`) pre-filled with client info — useful when a doula needs just the sheet for the current visit.

---

## [1.69.4] — 2026-10-06

### Security
- **Row-Level Security enabled on all tables (migration 0066)**: Supabase exposes every public table via its PostgREST REST API. Without RLS, anyone with the project URL and anon key can read or modify all data. Migration 0066 runs `ALTER TABLE … ENABLE ROW LEVEL SECURITY` on all 21 tables, blocking API-level access entirely. The application is unaffected because it connects as the `postgres` superuser, which bypasses RLS.

---

## [1.69.3] — 2026-09-22

### Fixed
- **CAQH attestation cycle corrected to 120 days**: Per CAQH FAQ, re-authorization is required every four months (120 days), not every 90 days. The dashboard banner expiry calculation, the settings page countdown, and the settings page description text all now reflect the correct cycle. Email reminders and enrollment page text were already correct.

---

## [1.69.2] — 2026-09-16

### Fixed
- **Webinar chat 422 error**: FastAPI treated the `body` parameter as a query parameter when no `Depends()` parameter was present on the endpoint. Added `Annotated[WebinarChatRequest, Body()]` to make the request body location unambiguous.

---

## [1.69.1] — 2026-09-16

### Added
- **Public webinar chat endpoint**: `POST /api/v1/public/webinar-chat` proxies visitor Q&A questions from the marketing landing page to Anthropic's Messages API server-side, so the API key is never exposed to the browser. Rate-limited to 10 requests/minute per IP via SlowAPI. Returns `{"reply": "..."}` on success; HTTP 503 when the API key is absent or the upstream call fails (matching the frontend's graceful fallback).

---

## [1.69.0] — 2026-08-31

### Added
- **Visit reminders**: Providers receive a push notification 60 minutes and 30 minutes before any scheduled visit. A 15-minute interval scheduler job checks upcoming visits; two new boolean flags (`reminder_60min_sent`, `reminder_30min_sent`) on the `visits` table (migration 0065) prevent duplicate sends.
- **SOAP note reminder**: Providers are notified at 09:00 UTC when a visit ended 2–26 hours ago without any SOAP note content filled in.
- **MA 91 pending reminder**: Providers are notified at 09:15 UTC when a visit ended 1 hour to 7 days ago and the client MA 91 signature has not yet been collected.
- **Prior authorization expiring**: Providers receive a daily push at 08:30 UTC when any prior authorization's end date falls within the next 30 days.
- **Stale claims — billing admin**: Billing admins are notified at 08:35 UTC when claims have been in `pending` status for 3 or more days without review.
- **Stale leads — admin**: Admins receive a daily push at 08:40 UTC summarizing how many leads have been in `new` status for over 48 hours without any follow-up.

### Fixed
- **CAQH push reminder crash**: `notify_caqh_reminders` referenced `EnrollmentService.caqh_attestation_due`, a column that does not exist in the model. Changed to compute the next annual anniversary of `pcb_cert_date` in Python, alerting providers when that date falls within 30 days.

---

## [1.68.42] — 2026-08-31

### Fixed
- **Frontend TypeScript build error**: `urlBase64ToUint8Array` in `usePushNotifications.ts` used `Uint8Array.from()` which TypeScript infers as `Uint8Array<ArrayBufferLike>`. The `PushSubscribeOptions.applicationServerKey` field requires `Uint8Array<ArrayBuffer>` specifically. Changed the function to allocate an explicit `ArrayBuffer` and fill it, satisfying the stricter type constraint.

---

## [1.68.41] — 2026-08-31

### Fixed
- **Push route startup crash (root cause)**: `push.py` declared `current_user: CurrentUser` as a bare type annotation. Because `CurrentUser` is a plain Python class (not a Pydantic model), FastAPI tried to build a Pydantic response field from it during route registration and raised `FastAPIError`. Changed both `/push/subscribe` and `/push/unsubscribe` to use `Annotated[CurrentUser, Depends(get_current_user)]` — the same pattern the rest of the codebase uses — so FastAPI correctly treats it as dependency injection.

---

## [1.68.40] — 2026-08-31

### Fixed
- **Push route startup crash (round 2)**: FastAPI raises `FastAPIError: Invalid args for response field` when a route with a `-> Response` return annotation lacks `response_model=None`, causing it to attempt Pydantic schema generation from the return type and fail on `CurrentUser`. Added `response_model=None` to the `/push/subscribe` and `/push/unsubscribe` route decorators.

---

## [1.68.39] — 2026-08-31

### Fixed
- **Push route startup crash**: FastAPI/Starlette 0.115.x raises `AssertionError: Status code 204 must not have a response body` at startup when a route decorated with `status_code=HTTP_204_NO_CONTENT` also declares a request body. The `/push/subscribe` and `/push/unsubscribe` endpoints now return `Response(status_code=204)` from the function body instead of setting the status code on the decorator, which resolves the crash and allows the backend to start normally.

---

## [1.68.38] — 2026-08-31

### Fixed
- **Stripe webhook crash**: `StripeObject.get()` raises `AttributeError: get` in stripe>=8 because `StripeObject` no longer inherits from `dict` and `__getattr__` intercepts the attribute lookup. The webhook handler now parses the raw (already HMAC-verified) JSON payload to get a plain `dict` instead of calling methods on `StripeObject`. This fixes repeated 500 errors on `customer.subscription.*`, `checkout.session.completed`, and `invoice.payment_succeeded` events.

---

## [1.68.37] — 2026-08-31

### Added
- **Browser push notifications**: All roles now receive real-time browser push notifications via the Web Push API (VAPID). A service worker (`public/sw.js`) handles push events and displays system notifications with a deep-link URL.
- **Provider push events**: claim approved, claim denied (with link to Reports).
- **Admin push events**: new doula lead submitted (with link to Leads page); enrollment stage completions (PCB, NPPES, PROMISe™, MCO) notify the provider.
- **Billing admin push events**: new claim pending billing review notified when a provider submits a claim.
- **Daily push scheduler jobs**: CAQH attestation due within 30 days, claim filing deadline approaching — run at 08:20 and 08:25 UTC alongside the existing email reminder jobs.
- **Push subscription API**: `GET /api/v1/push/vapid-public-key`, `POST /api/v1/push/subscribe`, `DELETE /api/v1/push/unsubscribe`. Subscriptions stored in the new `push_subscriptions` table (migration 0064). Duplicate endpoint registrations are silently ignored.
- **Graceful degradation**: If `VAPID_PRIVATE_KEY` / `VAPID_PUBLIC_KEY` environment variables are not set, push notifications are skipped silently — no impact on existing functionality. Generate keys with: `python -c "from pywebpush import Vapid; v=Vapid(); v.generate_keys(); print(v.private_pem().decode()); print(v.public_key)"`

### Backend
- New `pywebpush==2.0.0` dependency.
- New model `PushSubscription` and migration `0064_push_subscriptions`.
- New `push_service.py` with helpers: `notify_claim_status`, `notify_admins_new_lead`, `notify_billing_admin_new_claim`, `notify_enrollment_stage`, `notify_caqh_reminders`, `notify_filing_deadline_reminders`.

---

## [1.68.36] — 2026-08-10

### Added
- **Admin onboarding tour**: A 6-step spotlight tour fires once for admin users after ToS acceptance. Steps highlight the Billing Providers, Users, Enrollment Services, and Leads nav items. The final step navigates back to the dashboard.
- **Admin "Get Started" checklist**: A 4-item checklist on the admin dashboard tracks essential setup: create a billing provider entity, set agency name & group NPI, add providers to the agency, and connect Availity credentials. Data is sourced from `GET /api/v1/admin/billing-providers`.
- **Billing Admin onboarding tour**: A 5-step spotlight tour for billing admin users, highlighting My Providers, Agency Claims, and Agency Settings nav items.
- **Billing Admin "Get Started" checklist**: A 4-item checklist on the My Providers page tracks: agency name & group NPI, billing address, Availity credentials, and whether providers are assigned. Data is sourced from `GET /api/v1/billing-admin/agency-settings`.
- **`TourOverlay` refactor**: Now accepts a `role` prop; selects the appropriate step set for `provider`, `admin`, or `billing_admin`. Sidebar tour IDs added for all admin and billing-admin nav links.
- **`OnboardingChecklist` refactor**: Now accepts a generic `items: ChecklistItem[]` prop instead of provider-specific fields, making it reusable across all roles.

---

## [1.68.35] — 2026-08-10

### Added
- **Provider onboarding tour**: A spotlight tour fires once for new providers after they accept the Terms of Service. The 8-step tour walks through the sidebar, enrollment status, clients nav, and key settings fields (NPI, signature, zone). Each step highlights the relevant UI element with a dimmed overlay cutout and an adjacent tooltip. Navigation between pages is handled automatically. "Skip tour" or completing all steps calls `POST /auth/complete-onboarding` and permanently dismisses the tour.
- **"Get Started" checklist**: A collapsible checklist card appears on the dashboard for providers with incomplete setup steps: NPI, billing name & address, provider signature, PA zone, and MCO contracts. Each item links directly to the relevant settings section. A progress bar tracks completion; the card hides automatically when all items are done. A "Dismiss" button lets providers permanently collapse it.
- **Backend**: New `onboarding_completed_at` column on users (migration 0063); `POST /api/v1/auth/complete-onboarding` endpoint; `has_signature` flag in provider-settings read response.

---

## [1.68.34] — 2026-07-26

### Added
- **User search and filter**: Admin Users screen now has a text search (by email or name) and a role dropdown (All / Provider / Admin / Billing Admin). Filtering is client-side — no backend changes. A count badge shows "X of Y" when a filter is active.

---

## [1.68.33] — 2026-07-23

### Improved
- **PROMISe task section headers**: The "INDIVIDUAL PROVIDER (Type 1 NPI)" and "AGENCY / GROUP (Type 2 NPI)" phrases in the PROMISe™ Type 13 task description now render as distinct bold section headers with a divider line between them, instead of appearing as inline text within the step content. The `TaskDescription` component now recognizes `##`-prefixed lines as section headers. Migration 0062 backfills existing task records.

---

## [1.68.32] — 2026-07-23

### Improved
- **Backfill existing task descriptions**: Migration 0061 updates all existing enrollment tasks with keys `promise_type13`, `caqh_request_access`, `caqh_provider_authorization`, and `caqh_profile_attested` to the step-formatted descriptions introduced in v1.68.31. Enrollment services created before v1.68.31 now display bold step headers in the task panel without requiring re-creation.

---

## [1.68.31] — 2026-07-23

### Improved
- **Enrollment task readability**: Reformatted `promise_type13`, `caqh_request_access`, `caqh_provider_authorization`, and `caqh_profile_attested` task descriptions to use `Step N — Title: body` format. These tasks now render with bold step headers in the task expansion panel (matching MCO task display), instead of a single wall of plain text.
- **Backfill existing tasks**: Migration 0061 updates the description field on all existing `EnrollmentTask` rows with these task keys so previously created enrollment services display the new step-formatted text immediately.

---

## [1.68.30] — 2026-07-23

### Fixed
- **PROMISe NPI type indicator removed**: The "Agency / Type 2 NPI" / "Individual / Type 1 NPI" pill badge on the PROMISe™ task row was incorrectly derived from whether the provider has a `billing_provider_id` (i.e., is linked to a billing agency). Being associated with an agency doesn't determine NPI type — individual doulas who bill through an agency still enroll with a Type 1 NPI. Removed the indicator entirely; the task description already shows both paths.

---

## [1.68.29] — 2026-07-23

### Fixed
- **Taxonomy code**: reverted to correct `374J00000X` (Doula) — the `176B00000X` change in v1.68.27 was wrong.
- **PROMISe™ portal URL**: corrected to `promise.dhs.pa.gov` throughout — the `provider.ipx.pa.gov` URL used in v1.68.27/28 was wrong.
- **CHIP enrollment removed**: DoulaShield does not cover CHIP. Removed `promise_type130` task from Stage 2 seeding, removed Type 130 from the How It Works modal and all guides. Stage 2 task count is now 7 (was incorrectly stated as 8 in v1.68.27).

---

## [1.68.28] — 2026-07-23

### Fixed
- **ADMIN_GUIDE.md**: corrected taxonomy code `374J00000X` → `176B00000X` in the NPPES task table and PROMISe Stage & Share section; expanded PROMISe section to cover Type 1 vs Type 2 NPI paths with comparison table; added ATN field guidance and updated Type 130 instructions.
- **MANUAL.md**: added note explaining PROMISe task display on Enrollment Status page (friendly summary text + ATN shown on task completion); corrected stale PROMISe portal URL `promise.dhs.pa.gov` → `provider.ipx.pa.gov`.

---

## [1.68.27] — 2026-07-23

### Added
- **PROMISe™ Type 130 task (CHIP enrollment)**: `promise_type130` is now seeded as a real Stage 2 task (sort_order 5) for all new enrollment services, filling a gap where the task was documented but never created in the database.
- **ATN input field on PROMISe tasks**: Both `promise_type13` and `promise_type130` task rows now show a dedicated ATN (Application Tracking Number) input. The value is saved to `task_data.atn` and displayed to the provider on their Enrollment Status screen once the task is complete.
- **NPI type indicator on PROMISe tasks**: A pill badge ("Individual / Type 1 NPI" or "Agency / Type 2 NPI") appears on PROMISe task rows based on whether the provider is linked to a billing agency. Read-only — informational only.
- **Type 1 vs Type 2 NPI Quick Reference table** in ENROLLMENT_ADMIN_GUIDE.md Stage 2 section.
- **Full two-path PROMISe Type 13 guide** in ENROLLMENT_ADMIN_GUIDE.md (individual vs agency steps, attestation rules, taxonomy correction).

### Changed
- **PROMISe task descriptions updated**: `promise_type13` now contains two clearly headed sections — Individual/Type 1 NPI and Agency/Type 2 NPI — with step-by-step instructions, attestation rules, and taxonomy code `176B00000X` (corrected from the incorrect `374J00000X`).
- **Taxonomy code corrected** to `176B00000X` (NUCC Doula) in: PROMISe task description, NPPES "How It Works" modal, NPPES stage description text.
- **PROMISe portal URL corrected** from `promise.dhs.pa.gov` to `provider.ipx.pa.gov` in the enrollment How It Works modal.
- **Provider-facing enrollment status**: `promise_type13` and `promise_type130` now show a short provider-friendly summary ("Your DoulaShield enrollment specialist is completing your PA Medicaid enrollment...") instead of the 8-step admin portal instructions. ATN is shown when the task is marked complete.
- **ENROLLMENT_ADMIN_GUIDE.md**: Stage 2 task count updated (6 → 8 tasks), Task 4 replaced with full two-path guide, Task 5 expanded with step-by-step CHIP enrollment instructions, CAQH section updated to reflect 3-task structure (Tasks 6–8).

### Fixed
- `provider_billing_provider_id` is now returned in the enrollment service detail API response, enabling the frontend NPI type indicator.

---

## [1.68.26] — 2026-07-15

### Added
- **Terms of Service page** (`/terms`): The full ToS is now readable at any time via a "Terms of Service" link in the sidebar Help section (below User Manual). Available to all logged-in roles.

---

## [1.68.25] — 2026-07-15

### Changed
- **ToS gate now applies to all roles**: Previously only `provider` accounts were shown the Terms of Service gate on first login. It now applies to `admin` and `billing_admin` accounts as well. Impersonation sessions remain exempt.

---

## [1.68.24] — 2026-07-15

### Fixed
- **Build error from `tos_accepted_at` type**: Made `tos_accepted_at` optional (`?`) in the `User` TypeScript type. The admin impersonation flow manually constructs a `User` object without the new field, causing a TypeScript build failure. The gate logic (`!user.tos_accepted_at`) handles `undefined` correctly, so making the field optional is the right fix.

---

## [1.68.23] — 2026-07-15

### Added
- **Terms of Service acceptance gate**: Provider accounts are now required to read and accept the DoulaShield Terms of Service the first time they log in. A full-screen overlay renders the complete ToS, requires the provider to scroll to the bottom before the checkbox is enabled, and records acceptance (with a timestamp) via `POST /auth/accept-tos`. The gate is skipped for admin/billing_admin roles and during admin impersonation sessions.
- **`tos_accepted_at` on User model**: New nullable timestamp column tracking when each provider accepted the ToS. Migration `0060_user_tos_accepted_at` adds the column; existing accounts have `null` and will be gated on next login.
- **Audit log entry**: `ACCEPT_TOS` action is logged to the HIPAA audit trail on acceptance.

---

## [1.68.22] — 2026-07-15

### Added
- **Enhanced setup call scripts with context notes and questions**: The collapsible Call Script section in the lead panel now shows a full call guide rather than a bare topic list. Each topic has a short gray context note explaining the rationale or PA Medicaid-specific detail. Both individual and agency scripts include a "Questions to Ask" sub-block listing specific questions to ask during the call.
- **Send Invite Email button**: A "Send Invite Email" button now appears alongside the "Book Setup Call →" link in the lead panel (requires `NEXT_PUBLIC_SETUP_CALL_URL` / `SETUP_CALL_URL` to be configured). Clicking it emails the lead a booking invite with the Cal.com link, tailored to their provider type (agency vs. individual). The button updates to "Invite Sent ✓" after a successful send and resets when a different lead is opened.

---

## [1.68.21] — 2026-07-14

### Added
- **Setup call script in lead panel**: A collapsible "Call Script" section now appears in the lead edit panel, just below the "Book Setup Call" button. For individual provider leads it shows the individual script; for agency leads it shows the agency script; for leads with unknown provider type, two pill tabs (Individual / Agency) let the admin pick which script to reference. The script collapses when you open a different lead.

---

## [1.68.20] — 2026-07-14

### Fixed
- **Quiz/contact data not saved for previously-converted leads**: All three public lead endpoints (webinar, quiz, contact) returned early without saving any data when the email matched a lead that already had `converted_user_id` set. Data (quiz answers, webinar timestamps, messages) is now always merged into the existing record regardless of conversion status. Re-engagement emails to the prospect are still suppressed for converted leads — only the data update is unconditional.

---

## [1.68.19] — 2026-07-14

### Changed
- **Cross-source lead deduplication**: Public lead endpoints (webinar, quiz, contact form) now dedup by email across all sources. Previously a visitor who registered for a webinar and later submitted the contact form would create two separate lead records. Now the most recent existing lead for that email is found and updated regardless of how they first came in. Name, phone, and organization are also updated on the existing record if the new submission provides them, so later forms can fill in gaps left by earlier ones.

---

## [1.68.18] — 2026-07-14

### Fixed
- **Webinar attribution timestamps not persisted**: `webinar_reached_at` and `webinar_cta_clicked_at` were being sent by the landing page in contact and quiz lead payloads but silently dropped because the backend schemas (`ContactLeadCreate`, `QuizLeadCreate`) didn't declare those fields. Added both fields to both schemas and merged them into `lead_data` in the contact and quiz endpoints (for both new leads and duplicate-update paths).

---

## [1.68.17] — 2026-07-14

### Changed
- **All leads can now be deleted**: Previously only manually-added leads (`source: "manual"`) could be deleted. The backend restriction and the frontend visibility guard on the Delete Lead button have both been removed — admins can now delete any lead regardless of source (webinar, quiz, contact form, Cal.com booking, etc.).

---

## [1.68.16] — 2026-07-14

### Added
- **Agency Claims date filter**: The billing-admin Claims screen now has the same date preset pills and custom date range as the provider Reporting screen (This Month, Last Month, Last 3 Months, Last 6 Months, Last 180 Days, Year to Date, Last Year, All Time, Custom). Filtering is server-side — the backend `GET /billing-admin/claims` endpoint now accepts `date_from` and `date_to` query params and applies them against `Claim.service_date`. The provider and status dropdowns remain and work in combination with the date filter.

---

## [1.68.15] — 2026-07-13

### Fixed
- **CORS error when converting a demo lead**: Demo leads are seeded with `@demo.invalid` email addresses (reserved TLD per RFC 2606). When `convert_lead` tried to construct `UserCreate(email=lead.email)`, Pydantic's `EmailStr` validator rejected the address as an invalid/reserved domain, throwing an unhandled `ValidationError` (500). Railway strips `Access-Control-Allow-Origin` from 500 responses, so the browser saw a CORS error instead of a meaningful message. Fixed at three layers: (1) backend now returns a proper 400 HTTPException ("Demo leads cannot be converted") before the schema validation runs; (2) frontend `canConvert` now excludes `is_demo` leads so the Convert button never appears for seeded demo leads; (3) `Lead` TypeScript interface now includes `is_demo: boolean` so the field is available to frontend logic (it was already returned by the API).

---

## [1.68.14] — 2026-07-13

### Added
- **MCO Partnership Report PDF export**: New "Export PDF" button opens a formatted print-ready version of the report (landscape, all three sections: MCO Negotiation Data, Service Delivery Profile, Referring Physicians) in a new tab and triggers the browser print dialog. Users choose "Save as PDF" to download. No new dependencies — built from the data already loaded in state.

---

## [1.68.13] — 2026-07-13

### Fixed
- **Generate Strategic Report fails with SQL syntax error in mco_report**: The referring-provider analysis query inside `mco_report()` was missing the `f` prefix on its `text(f"""...""")` call, causing `{_np}` to be passed as a literal string to PostgreSQL rather than being interpolated as the demo-mode filter clause. PostgreSQL raised `syntax error at or near "{"`, which was caught by the error handler added in v1.68.8 and emitted as `*Failed to load platform data - please try again.*` instead of the report. Same root cause as the `completion_rows` fix in v1.68.7. Added the missing `f` prefix.

---

## [1.68.12] — 2026-07-13

### Fixed
- **Gmail inbox 502 when OAuth tokens expire**: `_build_service` was silently attempting to use expired credentials when no refresh token was available, and swallowing refresh failures without clearing the stale tokens. Now: if the access token is expired and no refresh token is stored, or if the refresh call itself fails (token revoked, Google rejects it), the stored tokens are cleared from the database so the next `/status` call returns `connected: false`. A new `GmailTokenExpired` exception class signals this condition to the route layer, which returns a 400 with `detail: "gmail_token_expired"`. The Gmail page frontend detects this specific detail, sets `connected = false`, and drops back to the "Connect Gmail" screen so the user can re-authorize without a manual page refresh.

---

## [1.68.11] — 2026-07-13

### Fixed
- **Gmail inbox unhandled exception**: If the Google API call inside `fetch_inbox` threw (expired token that could not be refreshed, network error, quota exceeded, etc.), the exception propagated all the way to FastAPI's default 500 handler. Railway's proxy strips `Access-Control-Allow-Origin` from 500 responses, causing the browser to report a CORS error instead of a useful message. Added a try/except that converts any Google API exception to a 502 HTTPException, which FastAPI handles cleanly and wraps in CORS headers.

---

## [1.68.10] — 2026-07-13

### Fixed
- **Backend startup crash (SyntaxError in executive.py)**: The bytes literal `b"*Failed to load platform data — please try again.*"` used an em dash (U+2014), which is a non-ASCII character and illegal in Python bytes literals. Python raised a `SyntaxError` at import time, preventing uvicorn from starting and causing the Railway healthcheck to fail. Replaced the em dash with an ASCII hyphen.
- **Gmail page 401/CORS errors**: Same stale-closure pattern as the MCO report page — `authHeader` was built once at component render time and captured in `useCallback` closures. Converted `authHeader` from a frozen object to a `() => {...}` function called fresh inside each request, so `getAccessToken()` is always evaluated at request time.

---

## [1.68.9] — 2026-07-13

### Fixed
- **MCO Partnership Report 401 / CORS error**: The `getAccessToken()` call was made at component render time and captured in the `useCallback` closure; if the callback was created before the auth store finished its token refresh, the header became `Authorization: Bearer null`, causing the backend to reject the request with 401. Because Railway's proxy strips `Access-Control-Allow-Origin` from error responses, the browser also reported a CORS error on top of the 401. Fixed by moving `getAccessToken()` inside the `load` function so it is evaluated fresh at request time. Also added a 401 → `/login` redirect alongside the existing 403 → `/dashboard` redirect, and added `router` to `useCallback` dependencies.

---

## [1.68.8] — 2026-07-13

### Fixed
- **Generate Strategic Report shows blank when data fetch fails**: If `executive_stats()` or `mco_report()` threw an exception inside the `_generate()` streaming generator, the `StreamingResponse` stream would close silently — the HTTP status was already 200, so the browser's `fetch()` catch block never fired and the report section displayed "Complete" with no content. Added a try/except in `_generate()` so any data-fetch failure yields a visible error message to the stream instead of closing silently. Also added logging so backend errors are captured.

---

## [1.68.7] — 2026-07-13

### Fixed
- **Demo Mode data missing from Executive Dashboard stage-completion query**: The `completion_rows` SQL query in `executive.py` was missing the `f` prefix on its `text(f"""...""")` call, causing `{_nes}` to be passed as a literal string to PostgreSQL rather than being interpolated as the demo-mode filter clause. This produced a SQL syntax error and returned no stage-completion-time data whenever the endpoint was called (demo mode or not). Added the missing `f` prefix.
- **MCO Partnership Report ignores Demo Mode**: The `/admin/executive/mco-report` page had no demo mode state and never passed `include_demo=true` to the API, so toggling demo mode on the Executive Dashboard had no effect on the MCO report. Added a Demo Mode toggle button and amber status banner to the MCO report page; the page now passes `include_demo=true` when demo mode is active.

---

## [1.68.6] — 2026-07-13

### Fixed
- **Generate Report CORS error in Demo Mode**: The `/generate-report` endpoint was running the stats and MCO queries before constructing the `StreamingResponse`, blocking the HTTP response start long enough for Railway's proxy to timeout and close the connection — which the browser reported as a CORS error (no `Access-Control-Allow-Origin` on the proxy's 504). Moved the database queries inside the async generator so the `StreamingResponse` (and its CORS headers) is returned to the proxy immediately, and the heavy lifting runs during the stream.

---

## [1.68.5] — 2026-07-07

### Improved
- **Health Partners Plans MCO task now uses step-by-step format**: Reformatted the `mco_hpplans` task description to match the other MCO tasks — three numbered steps (Contact, Submit, Record) with bold headers. Migration 0059 updates existing enrollment service records in the database so providers already in the pipeline see the new format immediately.

---

## [1.68.4] — 2026-07-07

### Improved
- **MCO task steps easier to read in Enrollment Services**: Step headers in MCO contracting tasks (e.g., "Step 1 — Contracting:", "Step 2 — Credentialing:") are now bolded and displayed on separate lines instead of running together as a wall of text. Applies to the Admin → Enrollment Services task detail panel and Billing Admin → My Providers enrollment task list. Tasks without a step pattern (Work History, Resume/CV, Health Partners Plans) are unaffected.

---

## [1.68.3] — 2026-07-07

### Fixed
- **Scheduled visit times displayed 4–5 hours off (timezone bug)**: The `datetime-local` input sends a naive string with no timezone offset. Previously this was forwarded to the backend as-is, which stored it as UTC — so a provider entering 2:00 PM EST would see it displayed as 9:00 AM on the schedule page. The form now converts the local datetime to a UTC ISO string before saving, and converts it back to local time when restoring the field from the API.

---

## [1.68.2] — 2026-07-07

### Fixed
- **Visit form 422 error when visit date is blank**: Saving a visit with no date entered sent an empty string to the backend, which Pydantic could not parse as a `date` type. Empty strings are now preprocessed to `undefined` (omitted from the request), matching the existing pattern for `birth_time`, `visit_started_at`, and `scheduled_at`.

---

## [1.68.1] — 2026-07-07

### Fixed
- **Pre-scheduling blocked by required visit date**: The visit form required a visit date before it would save, making it impossible to set a planned time (`scheduled_at`) without also entering the actual visit date. `visit_date` is now optional at the form-validation level — it is still auto-filled when a visit is started, and claim submission validates the service date independently.

---

## [1.68.0] — 2026-07-07

### Added
- **Provider Schedule / Calendar** (`GET /api/v1/schedule`): Providers can now see all upcoming and recent visits across all clients in a single week view. The new `/schedule` page shows a day-by-day list with patient names, visit labels, planned times, and status badges (scheduled / in progress / done). Week navigation (← Today →) lets providers browse past and future weeks.
- **`scheduled_at` on visits** (migration 0058): Nullable `TIMESTAMP WITH TIME ZONE` column on `public.visits`, indexed on `(provider_id, scheduled_at) WHERE scheduled_at IS NOT NULL`. Lets providers pre-schedule a visit slot before arrival — the planned time appears on the schedule page and dashboard widget.
- **"Planned date & time" field on visit form**: A compact `datetime-local` input appears at the top of each visit form (hidden once the visit has started). Setting it stamps `scheduled_at` on the visit record and surfaces the visit on the Schedule page and dashboard widget.
- **"Today's Visits" widget on Dashboard**: When there are visits scheduled for today (via `scheduled_at`, `visit_date`, or `visit_started_at`), a summary card appears on the provider dashboard above the Clients/Reports links. Each row links directly to the visit form. Hides when empty.
- **"Schedule" link in provider sidebar**: Added between Clients and Reports in the provider navigation.

### Fixed
- **`crisis_loss_*` visits rejected by backend**: The `VisitType` enum and `CheckConstraint` in `backend/app/models/visit.py` did not include `crisis_loss_1` / `crisis_loss_2`, causing Pydantic validation errors on any PUT to those visit types. Both types are now registered in the backend enum and constraint to match the frontend `VISIT_SLOTS` definition.

---

## [1.67.2] — 2026-07-06

### Fixed
- **Billing admin demo claim submission blocked by missing credentials**: `POST /billing-admin/claims/{id}/submit` previously required Availity credentials even for demo agencies, causing an immediate error during a demo. Demo agencies (`billing_providers.is_demo=true`) now receive the same simulated submission as the provider-level walkthrough: a `DEMO-XXXXXXXX` tracking ID is generated, status is set to `processing`, and no request is sent to Availity.

---

## [1.67.1] — 2026-07-06

### Fixed
- **Billing admin demo My Providers — duplicate enrollment services**: The demo was assigning all 8 executive-dashboard enrollment services to the ghost provider, which then appeared as one provider with multiple same-stage services. Now creates 4 dedicated billing admin demo providers (Tamara Williams — Stage 2 Enrollment in progress; Keisha Johnson — PCB in progress; Maria Santos — MCO Contracting in progress; Ashley Thompson — PCB complete), each with exactly one enrollment service. The ghost enrollment provider is unlinked from the demo agency so it no longer appears in the billing admin roster.
- **Billing admin demo claim amounts incorrect**: Demo claims used $800 for labor and $200 for prenatal/postnatal. Fixed to match the actual PA Medicaid doula fee schedule: **$1,000** for labor/birth (T1033) and **$100** for each prenatal or postnatal visit (T1032).
- **Billing admin demo claims missing SOAP notes and visit dates**: Demo claims had no associated visit records, so the claim review screen showed no clinical documentation. Each demo claim now has a matching `Visit` row (looked up by `patient_id + visit_type`) with full SOAP note content (subjective, objective, assessment, plan), the correct visit date, and MA 91 signed status.

---

## [1.67.0] — 2026-07-06

### Added
- **Billing Admin Demo Mode**: The "Seed Demo Dashboard" button now fully populates the billing admin portal for demo purposes. Seeding creates a **DoulaShield Demo Agency** (enrollment tier enabled), a **demo billing admin login** (`demo-billing-admin@doulashield.internal` / `DoulaShield-Demo-2024!`), 4 encrypted demo patients, and 6 demo claims (mix of pending review and approved) covering AmeriHealth Caritas, Keystone First, UPMC For You, and Highmark Wholecare. All three billing admin tabs — My Providers, Agency Claims, and Enrollment Services — are populated on the first seed.
- **`is_demo` on `billing_providers`** (migration 0057): New column gates whether the demo patient/claim filter is bypassed for a given agency. Demo agencies show all claims including those belonging to demo patients, and list all assigned providers regardless of `is_active` status.

### Fixed
- **Billing admin Agency Claims filtered demo claims**: `GET /billing-admin/claims` previously always excluded `Patient.is_demo=True` records. It now passes demo patient claims through when the managing agency has `is_demo=True`.
- **Billing admin My Providers hid ghost provider**: `GET /billing-admin/providers` filtered by `is_active=True`, which excluded the ghost demo provider (`is_active=False`). Demo agencies now skip the active filter so all assigned providers appear.

---

## [1.66.2] — 2026-07-06

### Fixed
- **Demo enrollment service tasks missing**: The seed endpoint created `EnrollmentService` records but no `EnrollmentTask` rows, leaving the task list empty when viewing a demo enrollment service. The seed now imports the same task lists used by real service creation and seeds all tasks for each demo service. Completed services get all tasks marked complete; in-progress services get the first ~60% complete and the rest not started, giving a realistic view of an active enrollment pipeline.

---

## [1.66.1] — 2026-07-06

### Fixed
- **Demo enrollment services not appearing in Demo Mode**: The seed endpoint only created the 8 demo enrollment services when at least one provider with `is_demo=true` already existed. The seed now auto-creates an inactive ghost provider (`demo-ghost-provider@doulashield.internal`, `is_demo=true`) when no demo providers are found, so enrollment services are always seeded regardless of account setup.
- **Enrollment service status mismatch**: Demo services were seeded with status `"completed"` but the enrollment completion endpoints write `"complete"` (no trailing 'd'). Fixed the seed data to use `"complete"`, matching the actual codebase.
- **Stage completion time always empty**: The Executive Dashboard's stage completion time query used `WHERE es.status = 'completed'`, which never matched any real records (all use `"complete"`). Fixed to `'complete'` so avg/median days for completed stages now display correctly in both live and demo mode.

---

## [1.66.0] — 2026-07-06

### Added
- **`is_demo` flag on Leads and Enrollment Services**: Two new Alembic migrations add `is_demo BOOLEAN NOT NULL DEFAULT false` to `public.leads` (0055) and `public.enrollment_services` (0056). When an enrollment service is created for a demo provider, it now automatically inherits `is_demo=true`. All Executive Dashboard queries filter demo records out by default, so test and seeded data never pollutes live stats.
- **One-click Demo Data Seed**: New `POST /api/v1/admin/seed-demo-data` endpoint (admin-only) creates 26 realistic demo leads spread across five sources and all funnel stages, plus 8 demo enrollment services across pcb/enrollment/mco_contracting stages — all backdated for realistic date distributions. Re-running wipes and recreates (idempotent). A **Seed Demo Dashboard** button appears in the Admin → Users page header; a **Re-seed Demo Data** shortcut also appears inside the Executive Dashboard demo mode banner.
- **Executive Dashboard Demo Mode**: A **Demo Mode** toggle button in the Executive Dashboard header includes seeded demo records in all three API calls (`/stats`, `/mco-report`, `/generate-report`) via an `include_demo=true` query param. An amber banner confirms demo mode is active. Toggling off instantly returns to live-only data. The AI Strategic Report in demo mode generates a full analysis using the seeded numbers, making it suitable for a demo webinar or client walkthrough.

---

## [1.65.3] — 2026-07-04

### Fixed
- **Strategic Report print text cut-off**: Removing `flex: 1` from the column container stripped its width, letting content overflow beyond the paper margin. Reverted to only clearing `overflow` (not flex), added `overflow-wrap: break-word` and `word-break: break-word` on the prose container, set `table-layout: fixed` on tables, and added an `@page` rule for consistent letter-size margins.

---

## [1.65.2] — 2026-07-04

### Fixed
- **Strategic Report print/PDF truncation**: The app shell's `h-screen overflow-hidden` layout containers caused `window.print()` to clip the report at viewport height instead of rendering the full document. Added `@media print` overrides to reset `height`, `overflow`, and `flex` on those containers so all report pages print correctly.

---

## [1.65.1] — 2026-07-04

### Fixed
- **PostgreSQL `ROUND(double precision, integer)` error**: `EXTRACT(EPOCH FROM ...)` returns `double precision`; PostgreSQL's two-argument `ROUND` only accepts `numeric`. Added `::numeric` casts to the first-claim latency and stage completion time queries in `executive_stats()`, fixing a `UndefinedFunctionError` that crashed every Executive Dashboard load.
- **Python bytes literal syntax error in report service**: The error-fallback `yield` in `executive_report_service.py` used a `b"..."` literal containing an em dash (U+2014), which is non-ASCII and illegal in Python byte strings. Replaced with `"...".encode("utf-8")`.

---

## [1.65.0] — 2026-07-04

### Added
- **AI Strategic Report Generator** on the Executive Dashboard: a "✦ Generate Strategic Report" button in the dashboard header calls a new `GET /admin/executive/generate-report` endpoint that assembles all platform stats (health, leads, claims, MCO data, enrollment, compliance) and streams a written strategic analysis back to the page in real time using the Anthropic API. The report appears above the dashboard tiles as markdown prose rendered via the `marked` library with Tailwind Typography styling, and covers seven sections: Executive Summary, Platform Health Assessment, Revenue & Collections, MCO Contract Intelligence, Operational Risks, Strategic Recommendations, and Quick Wins. A "Print / Save PDF" button uses `window.print()` with CSS that hides the dashboard tiles and layout chrome so only the report prints.

---

## [1.64.1] — 2026-07-04

### Fixed
- **Executive Dashboard TypeScript build error**: `providers_never_billed` was accessed from a `Record<string, unknown>` map; the `unknown ?? 0` expression did not satisfy the `StatCard` component's `value: string | number` prop type. Added an explicit `as number` cast to fix the Vercel build failure.

---

## [1.64.0] — 2026-07-04

### Added
- **Executive Analytics Dashboard** (`/admin/executive`): Platform-wide KPI dashboard accessible only to admin users with the new `is_executive` flag. Five sections:
  - **Platform Health**: Total active providers, active subscriptions, estimated MRR, new providers this month, providers active last 30/90 days, churn count; plus First-Claim Latency tiles (avg days, median days, providers never billed) and a 12-month Provider Cohort Retention table.
  - **Lead Funnel**: Leads by source, pipeline stage distribution, lead-to-conversion rate, avg days to convert, provider type split.
  - **Claims & Revenue**: Platform-wide totals (billed, collected, collection rate), overdue claims, avg revenue per provider; Revenue by Visit Type table (T1033, T1032 U7/U8/U9 with hardcoded rates and live collection data); 6-bucket Claim Aging table (0–30 through 180+ days) with amber/red highlights for aging unpaid claims.
  - **Enrollment Pipeline**: Enrollment tier penetration, stage distribution, and a Stage Completion Time table (avg and median days per stage).
  - **Compliance Health**: MA91 consent compliance rate, overdue/urgent claims, resubmitted claims count.
  - All claims/visits/leads sections respect an optional date-range filter (preset bar); SaaS KPIs and cohort retention are always all-time.
- **MCO Partnership Report** (`/admin/executive/mco-report`): Cross-provider aggregate table showing Covered Patients, Provider Count, Total Claims, Total Billed/Paid, Collection Rate, Denial Rate, Resubmission Rate, and Avg Days to Pay for each MCO — color-coded for fast contract-negotiation reads. Includes Service Delivery Profile (in-person vs. telehealth split) and a Referring Physicians table (top 50 NPIs sorted by patient count, with doula coverage count). CSV export via "Export CSV" button.
- **`is_executive` flag on User model**: New `BOOLEAN NOT NULL DEFAULT false` column gating access to the executive dashboard. Granted/revoked from Admin → Users page (toggle visible only on `role='admin'` accounts). Alembic migration `0054` adds the column.
- **`require_executive` dependency**: Chains on `require_admin` then checks `is_executive`; returns 403 if false. Used by all three executive endpoints (`/admin/executive/stats`, `/admin/executive/mco-report`, `/admin/executive/mco-report.csv`).
- **Executive sidebar links**: Users with `is_executive=true` see "Executive Dashboard" and "MCO Partnership Report" in the sidebar; role badge shows "Admin · Executive".

---

## [1.63.24] — 2026-07-04

### Docs
- **MANUAL.md**: Documented the Save Notes button on the 5-Year Work History bio-builder, the inline Resume/CV AI generator (with Save Draft and PDF download), and a note explaining that MCO Contracting task steps are managed by the billing team — providers see task name and status badge only.

---

## [1.63.23] — 2026-07-04

### Added
- **Save buttons on 5-Year Work History and Resume/CV tasks**: Providers can now save their in-progress notes without triggering AI generation. The 5-Year Work History section shows a "Save Notes" button beside the Generate/Regenerate button in both input mode and edit mode — it PATCHes the current textarea text to `task_data.brain_dump` so notes are preserved across sessions. The Resume/CV section shows a "Save Draft" button beside Generate/Regenerate — it saves the four input fields (name, certs, history, philosophy) to `task_data` without consuming an AI call. Both buttons show a "Saving…" state while the request is in flight.

---

## [1.63.22] — 2026-07-04

### Fixed
- **Vercel build error**: TypeScript build failed because the local `EnrollmentTask` interface in `billing-admin/providers/page.tsx` was missing the `task_data` field added by the contract date feature. Added `task_data: Record<string, unknown> | null` to the interface.

---

## [1.63.21] — 2026-07-04

### Changed
- **MCO task descriptions hidden from providers**: Step-by-step MCO enrollment instructions (portal URLs, email addresses, CAQH authorization steps) are now visible only to admins and billing admins. On the provider enrollment status page, MCO-specific task cards (AmeriHealth Caritas, Keystone First, UPMC For You, Geisinger, Highmark Wholecare, UHC, Aetna, Health Partners Plans) show only the task label and status badge — not the operational instructions intended for the credentialing team.

### Added
- **Contract signed date on billing admin My Providers**: For agencies on the enrollment tier, each MCO contracting task card now shows a "Contract signed:" date input. Entering and saving a date writes `contract_signed_date` to the task's `task_data`. Once a task is marked complete and a date is recorded, the card shows "✓ Contract signed YYYY-MM-DD" in green. Dates are pre-populated from saved `task_data` when the task list loads.

---

## [1.63.20] — 2026-07-04

### Fixed
- **MCO task descriptions now visible in all three views**: Added migration `0053` to UPDATE existing `enrollment_tasks` rows in the database by `task_key`. Because task labels and descriptions are stored as DB columns (not computed at runtime), the previous code change to `_STAGE3_TASKS` only affected newly created services. The migration backfills all existing AmeriHealth Caritas, Keystone First, UPMC For You, Geisinger Health Plan, Highmark Wholecare, UnitedHealthcare, Aetna Better Health, and Health Partners Plans task rows with the step-by-step enrollment instructions. After running `alembic upgrade head`, the updated descriptions will appear on the provider enrollment status page, the admin enrollment services page, and the billing admin My Providers page. Task status badges (Not Started / In Progress / Complete) are already rendered on all three pages.

---

## [1.63.19] — 2026-07-04

### Changed
- **Resume/CV Generator now generates inline (no copy-paste)**: The `mco_resume_cv` task on the enrollment status page now calls the DoulaShield backend AI directly — providers fill in their name/credentials, certifications, work history notes, and care philosophy, then click "Generate Resume with AI." The result appears immediately as a structured card with a credentials header, professional summary, certifications table, experience table, education list, core competency pills, and philosophy of care statement. A "Download PDF" button produces a properly formatted resume PDF via reportlab. "Edit / Regenerate" re-shows the input fields with the current values pre-filled. Results persist across page reloads from `task_data`.

### Added
- `backend/app/services/resume_service.py`: Claude-powered resume generator that accepts name, certifications, history notes, and philosophy and returns structured JSON sections (credentials line, summary, certifications, experience, education, skills, philosophy).
- `POST /enrollment/me/{service_id}/tasks/{task_id}/resume-build`: Generates and stores the resume sections in `task_data.resume_sections`.
- `GET /enrollment/me/{service_id}/tasks/{task_id}/resume.pdf`: Streams a formatted PDF resume built with reportlab.

---

## [1.63.18] — 2026-07-04

### Changed
- **MCO task descriptions enriched with step-by-step enrollment instructions**: Each MCO contracting task (AmeriHealth Caritas, Keystone First, UPMC For You, Geisinger Health Plan, Highmark Wholecare, UnitedHealthcare Community Plan, Aetna Better Health) now includes numbered steps covering the exact submission method, portal URL, CAQH authorization requirements, follow-up actions, and validation milestones specific to that MCO. Health Partners Plans description updated to include contact instructions and CAQH submission guidance.

---

## [1.63.17] — 2026-07-04

### Added
- **Resume/CV Generator (Resume Alchemist)**: Added an AI-powered resume generator to the `mco_resume_cv` task on the provider's enrollment status page (MCO Contracting service). Providers fill in four fields — name/credentials, certifications, work history notes, and care philosophy — and receive a tailored Claude AI prompt to generate a PROMISe™/MCO-compliant doula CV. Includes a 5-step pre-flight checklist, a live prompt preview panel, and a one-click "Copy Prompt" button. The generated prompt guides Claude to produce a full credential summary, 5-year chronological experience table, education block, references section, and philosophy statement formatted for PA Medicaid and MCO credentialing applications.

---

## [1.63.16] — 2026-07-04

### Fixed
- **Work history edit mode lost user's edits**: After a successful bio-build, `setServices` was called to update task status but left `task_data.brain_dump` as the old text in local state. The `[services]` `useEffect` would immediately re-fire and reset `bioInput` back to the old brain dump, wiping any edits the user typed before regenerating. Fixed by (1) having `setServices` also sync `task_data.brain_dump/work_history_rows/gap_log` in local state, (2) explicitly setting `bioInput` to the submitted text after success, and (3) changing the `useEffect` to use `prev[id] || brainDump` so it only initialises the textarea from saved data and never overwrites text the user has already typed.

---

## [1.63.15] — 2026-07-04

### Added
- **Work history PDF download**: After the AI generates a 5-year work history table on the enrollment status page, a green "Download PDF" button appears. The backend generates a formatted PDF (via reportlab) containing the employment table and gap log, downloaded as `work-history.pdf`.
- **Edit mode shows current result**: Clicking "Edit / Regenerate" on the work history builder no longer clears the table. Instead it switches to a split view — the existing structured table is shown dimmed above for reference, with the editable brain-dump textarea below. Clicking "Regenerate" replaces the table; clicking "Cancel" returns to view mode without losing the current result.

---

## [1.63.14] — 2026-07-04

### Added
- **Enrollment status progress stepper**: A horizontal 4-step pipeline indicator now appears at the top of the provider enrollment status page. Each stage (PCB Certification → NPPES / NPI Setup → Enrollment → MCO Contracting) shows as a node: green checkmark = complete, pulsing blue dot = in progress, gray = not yet started. Completed stages show a green connector line between nodes. Nodes are clickable when a service exists for that stage.

---

## [1.63.13] — 2026-07-04

### Changed
- **PROMISe™ Enrollment — removed Type 130 (CHIP) task**: DoulaShield providers bill PA Medicaid only, not CHIP. The "PROMISe™ Type 130 Application (CHIP)" task has been removed from the Stage 2 enrollment task list. New Stage 2 services will have 7 tasks instead of 8. Existing services that already have the task seeded are unaffected.

---

## [1.63.12] — 2026-07-04

### Fixed
- **Root cause of "Field required @ body.bp" on billing-admin enrollment POST**: `require_billing_enrollment_tier` in `dependencies.py` used `bp: Annotated["BillingProvider", Depends(...)]`. With `from __future__ import annotations` at the top of that file, all annotations become lazy strings. FastAPI resolves them via `typing.get_type_hints()`, but `BillingProvider` is only imported under `TYPE_CHECKING` (not available at runtime), so evaluation fails and FastAPI falls back to treating `bp` as a plain query parameter — producing the "Field required" 422. Fixed by removing the type annotation: `bp=Depends(get_managed_billing_provider)`. FastAPI resolves `Depends()` from the default value, bypassing annotation evaluation entirely.

---

## [1.63.11] — 2026-07-04

### Changed
- **Billing-admin My Providers — improved 422 error diagnostics**: Toast now includes which field Pydantic flagged (e.g. "Field required @ body.provider_id"), and a full JSON dump of the error response is logged to the browser console as `[DS] 422 full error response:`. Temporary diagnostic aid to identify the root cause of the persistent 422 error.

---

## [1.63.10] — 2026-07-04

### Fixed
- **Billing-admin My Providers — PROMISe Enrollment available when NPI already on file**: The stage dropdown now enables PROMISe Enrollment if the provider has an NPI number in their settings, even if a formal NPPES enrollment service has never been created. This matches the backend prerequisite check (`provider.npi` present), so providers who had their NPI before joining DoulaShield can proceed directly to PROMISe Enrollment without a redundant NPPES Setup service.

---

## [1.63.9] — 2026-07-04

### Fixed
- **Billing-admin My Providers — stage dropdown shows unavailable options**: The stage selector in the New Enrollment Service form now disables options whose prerequisites are not yet met. NPPES Setup requires PCB complete; PROMISe Enrollment requires PCB + NPPES complete; MCO Contracting requires Enrollment complete. Disabled options show the prerequisite in their label (e.g. "PROMISe Enrollment (PCB + NPPES required)"). This prevents the 422 validation error that appeared when selecting a stage the provider was not yet eligible for.

---

## [1.63.8] — 2026-07-03

### Fixed
- **Billing-admin My Providers — "Field required" on Start enrollment**: `startEnrollmentService` now takes the provider ID as an explicit required parameter, and the Start button passes `p.id` directly from the render-time closure instead of reading from state. This eliminates any possible stale-closure or React batching issue. Added a `console.log` in the function so browser DevTools shows exactly what is being sent. Added a `v1.63.8` version indicator in the page subtitle so it is easy to confirm which code version is deployed.

---

## [1.63.7] — 2026-07-03

### Fixed
- **Delete enrollment service — optimistic UI**: Both the admin Enrollment Services page and the billing-admin My Providers page now remove the service row and show the success toast immediately when the user confirms deletion, rather than waiting for the network round-trip. If the server request fails, the row is restored and an error toast is shown.

---

## [1.63.6] — 2026-07-03

### Added
- **Admin Enrollment Services — Delete service**: Added a "Delete" button on each non-complete enrollment service row in the admin Enrollment Services page. Calls `DELETE /api/v1/admin/enrollment/services/{id}`, cascades to delete all tasks and uploaded documents, and prompts for confirmation before proceeding. Completed services cannot be deleted.

---

## [1.63.5] — 2026-07-03

### Fixed
- **Billing-admin My Providers — "Field Required" final fix**: Completely restructured the "Start Enrollment Service" form to mirror the working admin enrollment pattern. Added a dedicated `newServiceProviderId` state variable that is explicitly set when the form opens (both from the + Start Service button and the completion-banner shortcuts). The handler reads from this state variable directly — no refs, no closure captures from render loops. Body construction now omits `pcb_pathway` for non-PCB stages (matching admin behavior). Added a guard that short-circuits if no provider ID is set.

### Added
- **Billing-admin My Providers — Delete enrollment service**: Added a ✕ button on each non-complete, non-assigned enrollment service row so billing admins can remove a service started in error. Calls `DELETE /api/v1/billing-admin/enrollment/services/{id}` which cascades to delete tasks and documents. Completed services and DoulaShield-assigned services cannot be deleted.

---

## [1.63.4] — 2026-07-03

### Fixed
- **Billing-admin My Providers — "Field Required" definitive fix**: Removed all ref-based provider ID capture. The Start button now closes directly over `p.id` (the current provider's ID in the render loop), which is always present and correct in context. `startStage` and `startPathway` are read from React state via the render closure, which is always fresh at click time because React has already re-rendered with the new values before the user can click. Removed the three `pendingProvider/Stage/PathwayRef` refs that were added in previous fix attempts — they were unnecessary complexity and the provider ID ref was never guaranteed to be set in all code paths.

---

## [1.63.3] — 2026-07-03

### Fixed
- **Billing-admin My Providers — "Field Required" root fix**: Eliminated the last possible stale-closure path. `startEnrollmentService` now accepts `(providerId, stage, pathway)` as explicit parameters instead of reading `startStage`/`startPathway` from a render closure. All three values are captured synchronously into refs (`pendingProviderIdRef`, `pendingStageRef`, `pendingPathwayRef`) at the moment of the originating event (shortcut click or form open), so the Start button always passes the exact values the user selected regardless of React's batching/render schedule. The stage dropdown onChange also writes to `pendingStageRef` so manual stage changes are reflected immediately.

---

## [1.63.2] — 2026-07-03

### Fixed
- **Billing-admin My Providers — "Start NPPES Setup" still showing "Field Required"**: Root cause was a React state timing issue — `showStartService` state and `startStage` state are set synchronously in `quickStartNextStage`, but the event handler's closure on the Start button could capture stale values before React's batch update completed a re-render. Replaced the state read in the Start button with a `useRef` (`pendingProviderIdRef`) that is written synchronously at click time, guaranteeing the correct provider ID is passed to the API even if React hasn't committed the new state yet.
- **Billing-admin My Providers — collapsed stage after shortcut**: Clicking "Start NPPES Setup →" (or any completion-banner next-stage shortcut) now collapses the currently-expanded service panel so the New Enrollment Service form is immediately visible without having to scroll past the expanded task list.

---

## [1.63.1] — 2026-07-03

### Fixed
- **Billing-admin My Providers — "Field Required" on Start enrollment service**: The "Start" button in the New Enrollment Service form was reading `provider_id` from a render-closure variable (`p.id`) that could be stale if the providers list re-rendered between when the form opened and when the button was clicked. Now reads `showStartService` directly from state, which always holds the correct provider ID at call time. Added a "For: [name]" label to the form so the target provider is visible when the form is opened via a completion-banner shortcut.

---

## [1.63.0] — 2026-07-03

### Added
- **Billing-admin stage completion (enrollment tier)**: Billing admins with the Enrollment Tier add-on can now mark enrollment stages complete directly from My Providers, matching the capability previously available only to DoulaShield admins. When all tasks in a service are checked complete, a "Mark [Stage] Complete →" prompt appears with a modal to record the required completion data (cert date / NPI / PROMISe enrolled date / MCO contracted date). Four new backend endpoints — `POST /billing-admin/enrollment/services/{id}/complete-pcb|complete-nppes|complete-enrollment|complete-mco-contracting` — handle the stage transitions, update provider credential fields, and log audit events. Completion banners with next-stage shortcut buttons appear after each stage completes, letting billing admins move through the full pipeline (PCB → NPPES → Stage 2 → MCO) without leaving My Providers.

---

## [1.62.1] — 2026-07-03

### Changed
- **Next-stage shortcut buttons on enrollment completion banners**: After marking a PCB, NPPES, or Stage 2 service complete, admins now see a one-click button ("Start NPPES Setup →", "Start Stage 2 →", "Start MCO Contracting →") directly in the completion banner. Clicking it opens the New Enrollment Service form with the correct provider and stage already selected and scrolls to it, eliminating the need to manually re-select the provider and the "Select a provider" error that appeared when the form was opened manually.

---

## [1.62.0] — 2026-07-03

### Added
- **AI Work History Bio-Builder**: Providers completing the MCO Contracting stage can now paste a freeform brain-dump of their past 5 years into a text area on the `5-Year Work History` task card. DoulaShield sends the text to Claude and returns a PROMISe™/MCO-compliant chronological table with columns: Start Date, End Date, Employer, Address, Job Title, Description of Duties — plus a Gap Log for any unexplained breaks over 30 days.
- **Guided prep steps**: The work history task card includes a collapsible "Before You Start" panel with four timed steps — audit financial records, scrape birth platform histories, map gaps, then execute the brain dump — so providers know exactly what to gather before typing.
- `POST /enrollment/me/{service_id}/tasks/{task_id}/bio-build` backend endpoint processes the brain-dump via Claude Haiku and persists the structured result to the task's `task_data` column (no new DB table or migration needed).
- Result persists across sessions: closing and reopening the enrollment status page shows the previously generated table without re-generating.

---

## [1.61.2] — 2026-07-03

### Fixed
- **Email logo header color**: Changed the logo header background in outgoing emails from dark blue (`#1e3a8a`) to white, which contrasts correctly with the dark-colored DoulaShield logo. The header now shares the same border and background as the email body for a seamless look.

---

## [1.61.1] — 2026-07-03

### Fixed
- **Gmail compose — "Attach files" button not opening file picker**: Replaced the button + `fileInputRef.current.click()` pattern with a `<label>` wrapping the hidden `<input type="file">`. Some browsers block programmatic `.click()` on file inputs; the label approach uses native browser activation and works universally.

---

## [1.61.0] — 2026-07-03

### Added
- **DoulaShield logo in outgoing emails**: HTML emails sent via Compose or Reply now include a branded header with the DoulaShield logo (`/logo.png` served from the frontend origin) above the message body. Emails that cannot determine the frontend URL fall back to the plain-text layout with no broken image.
- **Sent tab on Gmail inbox page**: The `/admin/gmail` page now has Inbox and Sent tabs. Clicking Sent loads emails from the Gmail `SENT` label (shows "To: …" instead of "From: …" in the message list). The Reply button is hidden for sent messages. Switching tabs resets the search and collapses any open message. Search works within whichever tab is active.

---

## [1.60.1] — 2026-07-03

### Fixed
- **Gmail attachments not delivered**: Two bugs caused file attachments to be silently dropped. (1) The frontend set `Content-Type: multipart/form-data` manually, which stripped the auto-generated boundary and prevented FastAPI from parsing the file parts. (2) The backend `MIMEBase` part was missing the `name` param on `Content-Type`, and `Content-Disposition` used a raw string instead of properly quoted keyword-arg format. Switched to `BytesGenerator` for reliable binary MIME serialization.

---

## [1.60.0] — 2026-07-03

### Added
- **Gmail Compose & Reply**: Admins can now compose new emails and reply to existing messages directly from the Gmail inbox page (`/admin/gmail`). Emails support file attachments (PDF, images, etc.) and auto-linked URLs in the body. The "Compose" button appears in the page header when Gmail is connected; a "Reply" button appears below each expanded message body.
- **HTML email body**: Outgoing emails are sent as `multipart/alternative` (plain text + HTML). URLs typed in the body are automatically converted to clickable `<a>` links in the recipient's email client.
- **File attachment support**: The Compose/Reply modal includes an "Attach files" picker with per-file remove buttons. Files are transmitted as `multipart/form-data` and attached to the email as MIME parts.
- **`GMAIL_SEND_AS` config**: New optional backend setting. When set to an alias address (e.g. `support@doulashield.com`) that has been configured in Gmail "Send mail as" settings, outgoing emails display that address as the From. Falls back to the connected Gmail address if empty.
- **`gmail.send` OAuth scope**: Added to `_SCOPES` alongside `gmail.readonly`. Existing connections must disconnect and reconnect once to grant the new permission.

---

## [1.59.8] — 2026-07-02

### Fixed
- **Gmail attachment "Not authenticated" error**: Attachment download links were plain `<a href>` tags pointing directly at the backend, so the browser sent no Bearer token and got a 401. Replaced with authenticated `axios` fetches (`responseType: 'blob'`) that create a temporary blob URL and trigger download programmatically. Applies to both the Gmail inbox page and the lead-panel Emails section.

### Changed
- **ADMIN_GUIDE — Gmail section rewritten**: expanded to cover the shared-account model, detailed Google Cloud Console setup steps, inbox usage guide (search syntax, attachments, lead email history), and disconnect behavior.

---

## [1.59.7] — 2026-07-02

### Added
- **Gmail attachment support**: Emails in the Gmail inbox page and the lead panel "Emails" section now list attachments with download links. `fetch_message_detail` returns an `attachments` array (filename, MIME type, size, attachment ID). New `GET /admin/gmail/messages/{id}/attachments/{attachment_id}` endpoint streams the file directly from the Gmail API with the correct `Content-Disposition` header.

---

## [1.59.6] — 2026-07-02

### Fixed
- **Gmail "Missing code verifier" (root cause)**: `google_auth_oauthlib`'s `Flow.authorization_url()` was injecting a PKCE `code_challenge` into the consent URL. Since the Flow object is recreated in the callback request, the verifier was lost and Google rejected the exchange. Replaced with a plain `urllib.parse` URL builder that constructs the Google OAuth URL directly — no `code_challenge`, no verifier required.

---

## [1.59.5] — 2026-07-02

### Fixed
- **Gmail token exchange error details**: The 400 error from Google's token endpoint now surfaces the full response body (e.g. `redirect_uri_mismatch`, `invalid_grant`) so the root cause is visible rather than a generic bad-request message.

---

## [1.59.4] — 2026-07-02

### Fixed
- **Gmail "Missing code verifier" error**: `google_auth_oauthlib` automatically adds a PKCE `code_challenge` to the authorization URL, but the Flow object is recreated in the callback (a different HTTP request) and loses the verifier. Replaced `flow.fetch_token()` with a direct `httpx` POST to `https://oauth2.googleapis.com/token` — no PKCE involved, so the exchange always succeeds.

---

## [1.59.3] — 2026-07-02

### Changed
- **Gmail now shared across all admins**: All admin users connect to and read from the same Gmail account (doulashield@gmail.com). Previously each admin would have connected their own account. The inbox, lead email threads, status, and disconnect endpoints now look for whichever admin has Gmail tokens stored rather than the requesting admin's own tokens. Disconnecting clears tokens from all admins.

### Fixed
- **Gmail callback Internal Server Error**: Wrapped the Google token exchange in a try/except so failures return a readable 502 error instead of a bare 500.

---

## [1.59.2] — 2026-07-02

### Fixed
- **Gmail OAuth "invalid_request" error**: Added `redirect_uris` to the OAuth client config passed to `google_auth_oauthlib`. The library requires this field to generate a valid authorization URL.

---

## [1.59.1] — 2026-07-02

### Fixed
- **Gmail OAuth "Not authenticated" error**: The Connect Gmail button previously navigated the browser directly to the backend `/connect` endpoint, which required a Bearer token that browsers don't send on plain navigation. The flow now uses a new `GET /admin/gmail/auth-url` endpoint (called via axios with auth headers) that returns the Google consent URL as JSON; the frontend then redirects to it. The callback identifies the user via a signed JWT embedded in the OAuth `state` parameter instead of a session cookie.

---

## [1.59.0] — 2026-07-02

### Added
- **Gmail integration**: Admins can connect their Gmail account via OAuth 2.0 (read-only scope). Once connected, a new `/admin/gmail` page shows the full inbox with search support and expandable message bodies. The lead edit panel shows an "Emails" section with up to 10 threads matching the lead's email address — fetched live from Gmail, nothing stored in DoulaShield. Tokens are stored encrypted in the database using the same Fernet pattern as other credentials.
- **Gmail sidebar link**: "Gmail" added to the admin sidebar navigation.
- **Migration 0052**: Adds `gmail_access_token_encrypted`, `gmail_refresh_token_encrypted`, `gmail_token_expiry`, and `gmail_connected_email` columns to `public.users`.
- **New backend packages**: `google-auth`, `google-auth-oauthlib`, `google-api-python-client`.
- **New config vars**: `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`.

---

## [1.58.0] — 2026-07-02

### Added
- **Delete manual leads**: Admin can now delete manually-added leads from the edit panel. A "Delete Lead" button appears only when `source` is `manual` — leads from webinar, quiz, contact form, or Cal.com cannot be deleted. Clicking the button prompts for confirmation before permanently removing the record. The action is audited as `DELETE_LEAD`.

---

## [1.57.2] — 2026-07-02

### Fixed
- **TypeScript build error in leads page**: Cal.com booking, recording, and transcript display blocks used `&&` with `unknown`-typed values, which TypeScript rejects as a ReactNode. Changed all three to ternary expressions (`? ... : null`) to satisfy the type checker.

---

## [1.57.1] — 2026-07-02

### Added
- **Cal.com recording and transcript webhooks**: The webhook handler now processes `RECORDING_READY` and `TRANSCRIPT_READY` events from Cal.com. Recording payload is stored under `lead_data.cal_recording`; transcript under `lead_data.cal_transcript`. Both are matched to the lead via `cal_booking_uid`. The lead edit panel shows a violet **Recording** card with a "Watch Recording →" link and an amber **Transcript** card with scrollable speaker-segmented turns (or plain text if segments are not available). Enable in Cal.com by adding `RECORDING_READY` and `TRANSCRIPT_READY` to your existing webhook subscription.

---

## [1.57.0] — 2026-07-02

### Added
- **Cal.com Setup Call integration**: When a prospect books a "Setup Call" via Cal.com, a webhook automatically upserts the lead in DoulaShield, sets status to `Demo Scheduled`, records the booking start time as the follow-up date, and stores the full booking payload for display in the edit panel. New webhook endpoint `POST /api/v1/public/leads/cal` handles `BOOKING_CREATED`, `BOOKING_RESCHEDULED`, and `BOOKING_CANCELLED` events. HMAC-SHA256 signature verification uses `CAL_COM_WEBHOOK_SECRET` (optional during development).
- **Structured booking card in lead edit panel**: When a lead has a Cal.com booking, the edit panel shows a formatted card with date/time, booking status, and a "Join Meeting →" link (when a video call URL is present), in addition to the raw source data.
- **"Book Setup Call →" button in lead edit panel**: Opens the Cal.com booking page in a new tab with the lead's email and name pre-filled. Enabled by setting `NEXT_PUBLIC_SETUP_CALL_URL` in the frontend environment.
- **New `cal_com` lead source**: Cal.com bookings from new (previously unknown) prospects create leads with `source: "cal_com"`. Bookings matched to an existing lead by email update the existing record regardless of its original source.
- **Migration 0051**: Adds `cal_booking_uid` column to `public.leads` for idempotent event handling and reschedule/cancel lookups.

---

## [1.56.0] — 2026-07-02

### Added
- **Separate agency webinar video URL**: `WEBINAR_VIDEO_URL_AGENCY` controls the pre-recorded video link sent to agency webinar registrants. Falls back to `WEBINAR_VIDEO_URL` if empty. The landing page sets `webinar_topic` to a value containing "agency" (e.g. "Agency Webinar") to trigger the agency video; all other topics use the individual video URL.

---

## [1.55.0] — 2026-07-01

### Added
- **Webinar confirmation email with instant video access**: After registering on the landing page, prospects now receive a "You're registered" email with a "Watch the Webinar Now →" button linking to the pre-recorded video. Set `WEBINAR_VIDEO_URL` in Railway to activate the button; omit it and the email still sends without the link. A "Book a Free Setup Call →" button is included when `SETUP_CALL_URL` is set.
- **Separate agency webinar URL**: The agency quiz results email now uses `WEBINAR_REGISTER_URL_AGENCY` when set, falling back to `WEBINAR_REGISTER_URL` if empty. Individual quiz emails continue to use `WEBINAR_REGISTER_URL`. Two new config settings: `WEBINAR_REGISTER_URL_AGENCY` and `WEBINAR_VIDEO_URL`.
- **Duplicate lead deduplication**: All three public lead endpoints (webinar, quiz, contact form) now deduplicate by email + source. A repeat submission from the same email updates the existing lead record (refreshes `lead_data`, sets `updated_at`) without creating a new row or re-firing the admin notification. Exception: the quiz still sends the prospect fresh results on every re-submission, and the webinar still sends the confirmation/video link. Leads with a `converted_user_id` (already paying users) are returned silently with no update.

---

## [1.54.0] — 2026-07-01

### Added
- **Quiz results email to prospect**: After submitting either the individual PA Medicaid Billing Self-Assessment or the Agency Compliance Audit quiz, the prospect now receives a branded Resend email with their results. Individual emails show a color-coded stage badge (amber for Stages 1–4, blue for "Ready to bill", green for "Fully operational"), the result recommendation, a body paragraph, three personalized next steps, and a recap of their quiz answers. Agency emails show the compliance score, a colored band pill (green/amber/red), band-specific advice, and a 9-item checklist table with green ✓ / red ✗ per item. Both emails include up to two CTA buttons (Book a Setup Call, Register for a Webinar) that appear only when `SETUP_CALL_URL` and `WEBINAR_REGISTER_URL` are set. Email failure is swallowed silently so the `201` response the landing page depends on is never affected. Two new optional config settings: `SETUP_CALL_URL` and `WEBINAR_REGISTER_URL`.

---

## [1.53.0] — 2026-07-01

### Added
- **Date range filter on Reports page**: Nine preset buttons (This Month, Last Month, Last 3 Months, Last 6 Months, Last 180 Days, Year to Date, Last Year, All Time) plus a Custom date picker now appear above the stat cards. Selecting a preset refetches all stats — visits, claim pipeline, revenue summary, and MCO breakdown — filtered to that window. The active date range is shown as a subtitle under the page title. Total Clients and the claim-deadline summary remain all-time regardless of the selected range. `GET /api/v1/stats/summary` now accepts optional `date_from` and `date_to` query parameters.

---

## [1.52.2] — 2026-07-01

### Fixed
- **Weekly compliance email used wrong CAQH attestation cycle**: `weekly_compliance.py` calculated CAQH expiry at 90 days while every other part of the system (dashboard, billing admin roster, reminder emails) uses the correct 120-day cycle. Corrected `_CAQH_CYCLE = 120` so the Monday digest shows accurate days-to-renew for CAQH.

---

## [1.52.1] — 2026-06-30

### Added
- **Billing admin can remove a provider from their roster**: Expanding a provider row in My Providers now shows a "Remove from roster" link at the bottom. Clicking it reveals a confirmation prompt with a description of what happens (account stays active, agency access removed). Confirming calls the new `POST /billing-admin/roster/remove-provider` endpoint, removes the provider from the list, and decrements the Stripe seat count. Account deactivation and deletion remain admin-only.

---

## [1.52.0] — 2026-06-30

### Added
- **"How It Works" guide on all major screens**: A consistent modal guide — matching the pattern on the admin Enrollment Services page — now appears on five additional pages via a "How It Works" button in each page header:
  - **Admin › Billing Providers**: Explains agency setup, subscription model, enrollment tier, CSV bulk import, and compliance emails
  - **Admin › Leads**: Covers lead sources, the New → Converted status pipeline, follow-up scheduling, and the lead conversion workflow
  - **Billing Admin › My Providers**: Documents the roster, enrollment tier tasks, auto-expand for assigned services, document download/remove, and seat billing
  - **Billing Admin › Agency Claims**: Explains the claim status flow, Availity submission, manual status logging, and audit packet downloads
  - **Provider › My Credentialing Status**: Walks providers through the authorization agreement, four-stage pipeline, task indicators, document uploads, secure info storage, and the PCB application form

---

## [1.51.0] — 2026-06-30

### Added
- **Billing admin can download and remove enrollment documents**: Agencies using the Enrollment Tier can now download provider-uploaded documents directly from My Providers, and remove incorrectly uploaded files. Two new backend endpoints mirror the admin equivalents: `GET /billing-admin/enrollment/services/{id}/documents/{doc_id}/url` for signed download links and `DELETE /billing-admin/enrollment/services/{id}/documents/{doc_id}` for removal. Each task card in the enrollment panel shows uploaded documents as clickable download links with a "Remove" button alongside.

---

## [1.50.9] — 2026-06-30

### Fixed
- **Remove document button now clearly visible**: The × delete button on document rows was rendered in `text-gray-300` (nearly white), making it invisible against the light background. Replaced with a labelled "Remove" button using red border and text so it is immediately findable.

---

## [1.50.8] — 2026-06-30

### Fixed
- **App startup crash on Railway**: FastAPI raises an `AssertionError` at import time when a `DELETE` endpoint declares `status_code=204` alongside a `-> None` return annotation — HTTP 204 forbids a response body, but FastAPI's internal validation treats the combination as ambiguous and aborts. Fixed by adding `response_class=Response` to the decorator and removing the return annotation. This was the root cause of the healthcheck never receiving a response.

---

## [1.50.7] — 2026-06-30

### Fixed
- **CORS now permits DELETE requests**: The CORS middleware was explicitly blocking DELETE — the document-deletion endpoint added in 1.50.6 would have been rejected by browsers with a preflight 403. `DELETE` is now included in `allow_methods`.
- **CAQH re-attestation reminder emails now use the correct 120-day cycle**: The scheduled job was computing expiry at 90 days (matching the old billing roster bug fixed earlier), causing reminders to fire a month early. Now consistent with the CAQH 120-day attestation cycle.

---

## [1.50.6] — 2026-06-30

### Added
- **Remove document from enrollment task**: Admins can now delete a wrongly uploaded document. Each document row shows a × button that prompts for confirmation, deletes the file from Supabase Storage, and removes the record from the database. The task card updates immediately without a page reload.

---

## [1.50.5] — 2026-06-30

### Added
- **Document download buttons on admin enrollment services**: Documents uploaded by providers now appear as clickable links in each task card. Clicking fetches a signed URL from the backend and opens the file — admins can download and re-upload to CMS, CAQH, or PROMISe™ without navigating to Supabase.
- **Provider info copy bar on enrollment detail**: When a service is expanded, a compact bar shows the provider's name, email, and NPI (if on file) as one-click copy buttons. Clicking any chip copies the value to the clipboard — useful when filling in external portals without switching tabs.
- **Copy button on task notes**: Each task's notes field now shows a small clipboard icon when a value is present. Clicking copies the recorded value (ATN, CAQH ID, NPI, etc.) directly to the clipboard.
- **NPI included in enrollment service detail API response**: `GET /admin/enrollment/services/{id}` now returns `provider_npi` alongside `provider_name` and `provider_email`.

---

## [1.50.4] — 2026-06-30

### Changed
- **PROMISe™ task descriptions rewritten with Stage & Share workflow**: Both `promise_type13` and `promise_type130` task descriptions now document the complete operational process: NPI taxonomy prerequisite (374J00000X must be active in NPPES before starting), portal URL (provider.ipx.pa.gov), Type 13/Specialty 130 classification, ZIP+4 lookup for service location code accuracy, PCB credential entry requirements, W-9 legal entity name matching rule, employment gap explanation requirement, and the critical legal constraint that the provider must personally attest and click Submit. Admin builds the full application then does a live screen-share hand-off for attestation. ATN capture instructions and 30–60 day processing timeline added.
- **Admin Guide Stage 2 PROMISe™ section expanded**: Added "Stage & Share method" subsection covering all key rules, common kickback causes (W-9 mismatch, employment gaps), and the live hand-off attestation requirement.

---

## [1.50.3] — 2026-06-30

### Changed
- **CAQH enrollment redesigned — 3-task Practice Manager workflow**: The single `caqh_pv_enrollment` task has been replaced with three tasks reflecting the actual CAQH DataSpring/Practice Manager workflow: (1) **Request Practice Manager Access** — admin searches provider by NPI and submits an access request; (2) **Provider Authorizes DoulaShield** — provider logs into their CAQH account and approves DoulaShield under the Authorizations tab; (3) **Complete CAQH Profile & Provider Attests** — admin fills the 12-section profile via Practice Manager and provider attests. New Stage 2 services will have 8 tasks (was 6).
- **CAQH authorization task has a doxy.me screen-share button**: The "Provider Authorizes DoulaShield in CAQH" task card now shows a **Start doxy.me Screen-Share** button (same pattern as the NPPES I&A task). Clicking it sends the provider a CAQH-specific invitation email explaining the authorization steps and opens doxy.me for the admin.
- **CAQH attestation expiry corrected to 120 days**: The billing admin roster credential chip was calculating CAQH expiry at 90 days; corrected to 120 days (the actual CAQH attestation cycle). Providers will no longer show premature credential warnings.
- **Admin Guide updated**: Stage 2 section now reflects 8 tasks, documents the one-time CAQH Practice Manager agency setup steps, and explains the per-provider CAQH workflow including the authorization blocker. Credential monitoring table updated to show 120 days for CAQH Attestation.

---

## [1.50.2] — 2026-06-30

### Changed
- **Assign to Agency auto-enables enrollment tier**: Clicking **Assign to Agency** on an enrollment service now automatically sets `enrollment_tier_enabled = true` on the billing provider if it is not already enabled. This means the billing admin gains immediate access to the assigned service in their My Providers panel without requiring a separate admin step to enable the tier. Unassigning does not disable the tier. The audit log records whether the tier was newly enabled as part of the assignment.

---

## [1.50.1] — 2026-06-30

### Fixed
- **Enrollment services visible without enrollment tier**: Assigned enrollment services (flagged `assigned_to_billing_admin = true` by a DoulaShield admin) are now always visible to billing admins regardless of whether the agency has the paid Enrollment Tier enabled. Previously, the entire Enrollment Services section was hidden when the tier was off, so billing admins could not see tasks the admin had assigned to them. Now: the section always renders and shows assigned services; the `+ Start Service` button and new-service form still require the Enrollment Tier. Backend `GET/billing-admin/enrollment/services`, `GET /billing-admin/enrollment/services/{id}`, and `PATCH /billing-admin/enrollment/tasks/{id}` are now gated by `get_managed_billing_provider` (billing admin identity check) rather than `require_billing_enrollment_tier`; only `POST /billing-admin/enrollment/services` (creating new services) retains the tier gate.

---

## [1.50.0] — 2026-06-30

### Added
- **Auto-expand assigned enrollment tasks on My Providers**: When DoulaShield assigns an enrollment service to a billing agency (`assigned_to_billing_admin = true`), the billing admin no longer needs three clicks to reach the task list. Opening the provider row now automatically expands the assigned service and shows all tasks immediately. Task details for assigned services are pre-fetched in parallel on page load so there is no loading spinner on first open. Providers with no assigned services are unaffected.

---

## [1.49.1] — 2026-06-30

### Fixed
- **Auto-expand after Assign to Agency**: Clicking "Assign to Agency" on the admin Enrollment Services page now immediately expands the service row and loads the task list, so the admin can see the PCB (or other stage) tasks without needing a second click.

---

## [1.49.0] — 2026-06-30

### Added
- **Assign enrollment service to billing agency**: Platform admins can now hand off an enrollment service they created to the provider's billing agency with one click. On the admin Enrollment Services page, each service row has an "Assign to Agency" button (outside the expand toggle to avoid accidental clicks). Clicking it sets `assigned_to_billing_admin = true` on the service and shows a filled indigo "✓ Assigned to Agency" badge. Clicking again unassigns. The backend validates that the provider is actually assigned to a billing agency before toggling. On the billing-admin My Providers page, assigned-by-DoulaShield services now show an "Assigned by DoulaShield" indigo badge in their service row, making the handoff visible to the billing admin.
- **Migration 0050**: Adds `assigned_to_billing_admin BOOLEAN NOT NULL DEFAULT false` to `enrollment_services`.

---

## [1.48.1] — 2026-06-30

### Fixed
- **Duplicate enrollment service guard**: Starting an enrollment service from the billing-admin My Providers panel now returns a clear 409 error ("An active PCB Certification service already exists for this provider…") instead of silently creating a second service at the same stage. This was the cause of "Failed to start service" errors when a platform admin had already started the same stage via the admin enrollment panel.
- **Enrollment error messages**: Pydantic 422 validation errors (e.g. "pcb_pathway is required") now surface in the toast notification instead of showing the generic "Failed to start service" fallback. Same fix applied to the task toggle error handler.

---

## [1.48.0] — 2026-06-30

### Added
- **Billing-admin enrollment management**: Agencies with the Enrollment Tier enabled now see a full enrollment panel on each provider row in "My Providers". Billing admins can start new enrollment services (PCB Certification, NPPES/NPI Setup, PROMISe Enrollment, MCO Contracting), expand services to view their task list, mark tasks complete/incomplete with a checkbox, and save per-task notes — all scoped to their own agency's providers. Backend: new `enrollment_billing_admin` router with 4 endpoints (`GET/POST /billing-admin/enrollment/services`, `GET /billing-admin/enrollment/services/{id}`, `PATCH /billing-admin/enrollment/tasks/{id}`) gated by `require_billing_enrollment_tier` dependency which verifies both billing_admin role and `enrollment_tier_enabled` on the agency's BillingProvider record.

---

## [1.47.2] — 2026-06-29

### Added
- **Subscription confirmation email to billing agencies**: When an admin clicks "Start Sub", DoulaShield now sends a branded email to the agency's billing admin(s) (falling back to the first assigned provider if no billing admin is set) confirming the subscription, showing seat count and monthly total, and including a "Manage Billing →" button linking to the Stripe Customer Portal where they can add a payment method and pay the first invoice. If the Stripe portal is not yet configured, the email instructs them to follow the Stripe invoice email instead.

---

## [1.47.1] — 2026-06-29

### Fixed
- **Billing provider "Start Sub" crash**: Stripe rejected subscription creation with 400 `resource_missing` when the agency customer had no attached payment method. Fixed by switching billing provider subscriptions to `collection_method='send_invoice'` with `days_until_due=30` — Stripe now emails the invoice directly to the agency and no card is required at subscription creation time.

---

## [1.47.0] — 2026-06-29

### Added
- **doxy.me screen-share invite for NPPES I&A account setup**: Admin can now one-click start the recommended 10-minute RIDP screen-share session directly from the "Create I&A System Account" task on the enrollment services page.
  - **Backend**: `POST /admin/enrollment/tasks/{task_id}/screenshare-invite` looks up the task's service and provider, then sends a branded invitation email (via Resend) containing the admin's personal doxy.me room link.
  - **`email_service.send_screenshare_invite()`**: New branded HTML email explaining the RIDP session, what to have ready, and a "Join Screen-Share →" button linking to the admin's doxy.me room.
  - **Frontend**: "Start doxy.me Screen-Share" button on the `nppes_ia_account` task card (hidden once the task is complete). Fetches the admin's own `telehealth_link` from `GET /auth/me/provider-settings`; if unset, prompts the admin to add it in Settings first. On click, sends the invite and opens doxy.me in a new tab — mirroring the existing pattern on the visits page.

---

## [1.46.0] — 2026-06-29

### Added
- **Enrollment Tier add-on for billing providers**: DoulaShield admin can now enable a per-seat monthly enrollment tier on any billing provider's subscription, giving that agency self-service access to the credentialing workflow for their assigned providers.
  - **Stripe**: Enrollment tier is a second `SubscriptionItem` on the agency's existing subscription (`STRIPE_ENROLLMENT_TIER_PRICE_ID`), priced per unit at the same quantity as the seat line. Both items scale together when providers are added or removed. Disabling removes the item with a prorated credit.
  - **Database migration** (`0049`): Two new columns on `billing_providers` — `enrollment_tier_enabled` (boolean, default false) and `enrollment_tier_stripe_item_id` (text, stores the Stripe item ID for syncing).
  - **Backend**: `POST /admin/billing-providers/{bp_id}/enable-enrollment-tier` and `POST .../disable-enrollment-tier` — require active subscription, audit-logged.
  - **Stripe service fix**: `update_billing_provider_seat_quantity` now finds the seat item by price ID instead of positional index, preventing incorrect item modification when the enrollment tier item is also present. Also syncs the enrollment tier item quantity on every provider add/remove.
  - **Frontend**: "Enable Enroll Tier" / "Disable Enroll Tier" button on each billing provider row (visible only when subscription is active). Purple when off, amber when on.
  - **`BillingProviderRead` schema** and **`BillingProvider` TypeScript interface** updated with `enrollment_tier_enabled`.
  - **`.env.example`**: Documents `STRIPE_ENROLLMENT_TIER_PRICE_ID`.

---

## [1.45.1] — 2026-06-29

### Changed
- **CMS Surrogate Workflow — Pathway A added**: The NPPES enrollment stage now includes an optional Pathway A task (electronic approval) between the surrogate link request and Pathway B. Providers who have an active I&A account can approve the link in 24 hours without any paper. Pathway B task description updated with exact portal steps (Tracking ID → Optional Surrogacy Confirmation → Add a Document). Confirm task shifts to sort order 11. Stage now has 11 tasks total.

---

## [1.45.0] — 2026-06-29

### Added
- **CMS Surrogate Workflow — Pathway A & B**: Four new tasks added to the NPPES / NPI Setup enrollment stage covering the CMS I&A surrogate connection process.
  - **Link DoulaShield as CMS Surrogate** (sort 8): Admin logs into DoulaShield's CMS I&A account → My Connections → Add Provider, selects PECOS + NPPES functions, and submits the link request.
  - **Pathway A — Electronic Approval** (sort 9, optional): Provider logs into their own I&A account and clicks Approve — fastest route, activates within 24 hours. Skip Pathway B if complete.
  - **Pathway B — Paper Surrogacy Approval Form** (sort 10): For providers who cannot approve electronically — admin opens the provider's Tracking ID in My Connections → prints the "Optional Surrogacy Confirmation" form → both AO and provider sign → admin uploads via "Add a Document" in the I&A portal. EUS manual processing 5–10 business days.
  - **Confirm Surrogacy Active in CMS** (sort 11): Admin verifies the My Connections status shows Linked (not Pending), enabling DoulaShield to manage the provider's NPPES record and PECOS submissions without provider portal access.
- **ADMIN_GUIDE.md**: Added one-time agency setup section for NPPES / NPI Setup stage — steps to create the DoulaShield I&A account, register the business entity with EIN, and submit the IRS CP575 to EUS. Updated the per-provider task table from 7 to 11 tasks.

---

## [1.44.1] — 2026-06-29

### Fixed
- **Deposit not clearing for agency-assigned providers**: When a provider is assigned to a billing provider (agency), their `deposit_paid` flag is now set to `True` automatically. Previously, agency providers had no path to pay the individual $99 deposit since no deposit link was sent, leaving them permanently locked out. Fix applies to both new providers created via bulk invite / CSV import (`_run_bulk_invite`) and existing providers manually assigned via `POST /admin/billing-providers/{bp_id}/assign-provider`.

---

## [1.44.0] — 2026-06-29

### Added
- **Import provider list from CSV**: Agency directors can upload a spreadsheet of provider data instead of entering it row by row.
  - **"Upload CSV" tab** added to the Invite Providers modal (admin Billing Providers page) and to the Invite New Providers section (billing admin My Providers page). The existing manual row-entry form is unchanged under the "Enter Manually" tab.
  - **CSV columns**: `name` (required), `email` (required), `npi`, `doula_type`, `mco_1`–`mco_9`, `mco_1_date`–`mco_9_date`. Extra columns are ignored.
  - **Client-side parsing** with Papa Parse — no file upload to the server; the CSV is read in-browser and displayed as a preview table before any accounts are created.
  - **Preview table** shows Name, Email, NPI, Doula Type, MCOs, and a per-row status: ✓ ready / ⚠ warning (invalid NPI format or unrecognised MCO name) / ✗ error (missing name or email). Rows with errors are excluded from the import; rows with warnings are importable.
  - **Expandable column guide** lists all valid doula types and MCO names directly in the UI — no need to look them up separately.
  - **Download template CSV** button generates a ready-to-fill template in-browser.
  - **Backend**: `_BulkInviteEntry` extended with `npi` and `mco_contracts` (optional). `_run_bulk_invite` pre-populates `npi`, `billing_provider_name` (set to the agency name automatically), and `mco_contracts_json` on each created account so provider Settings are pre-filled on first login.

### Changed
- **Welcome email for agency-assigned providers**: Providers created via bulk invite or CSV import no longer receive a deposit link — their billing is handled through the agency. Subject line is now "Welcome to DoulaShield — Your Account Details" (was "Your Account & Deposit Link") whenever no checkout URL is present.

---

## [1.43.1] — 2026-06-28

### Added
- **Send Weekly Compliance Email button** on the admin Billing Providers page. Clicking the button runs a dry-run preview (showing how many billing admins will receive an email and how many are skipped), then prompts to confirm before sending. Result panel confirms emails sent and admins skipped. No email is sent during the preview step.

---

## [1.43.0] — 2026-06-28

### Added
- **Weekly compliance summary email for billing admins**: Every Monday morning, each billing admin receives a digest of actionable credential and enrollment items across their provider roster.
  - **Email format**: Subject "Weekly Compliance Summary — Week of [date]" with a color-coded bullet list. Red = expired, orange = critical (< 25% of threshold), amber = warning, blue = action needed. Sorted urgency-first so the most pressing items appear at the top.
  - **Credential thresholds**: CAQH < 60 days, PCB cert < 180 days, PROMISe™ < 365 days, liability insurance < 90 days. No email is sent if all providers are current.
  - **Enrollment stage items**: Any stage with a non-complete status ("NPIs update pending", "PCB certification in progress", etc.) appears as an "Action needed" item.
  - **New function** `send_weekly_compliance_summary()` in `email_service.py` — matches existing 480px HTML template pattern.
  - **New job module** `backend/app/jobs/weekly_compliance.py` — callable both as `run_weekly_compliance(db)` from an endpoint and standalone via `python -m app.jobs.weekly_compliance [--dry-run]`.
  - **Manual trigger** `POST /admin/jobs/send-weekly-compliance` (admin auth, `?dry_run=true` supported) for ad-hoc testing from the admin panel.
  - **Cron trigger** `POST /internal/send-weekly-compliance` (X-Internal-Secret header) for Railway cron: `0 8 * * 1` — Monday 08:00 UTC.

---

## [1.42.2] — 2026-06-28

### Fixed
- **Backend startup crash**: Missing `from pydantic import BaseModel` in `billing.py` caused a `NameError` at module load time when the bulk-invite Pydantic models were added in v1.42.0. The app could not start and all health checks failed.

---

## [1.42.1] — 2026-06-28

### Added
- **Billing admin enrollment & credential visibility**: The **My Providers** page now shows enrollment stage progress and credential expiry for every assigned provider.
  - Each provider row shows a compact stage summary (PCB / NPPES / Enrollment / MCO) with color-coded badges and a "Ready to bill / In progress / Not started" pill.
  - Clicking a row expands it to show full stage cards and credential expiry countdown for PCB cert (2-year cycle), PROMISe™ re-enrollment (5-year), CAQH attestation (90-day), and liability insurance.
  - Rows with any credential expiring within 60 days show an amber "credential expiring" warning inline.
  - Deposit-not-paid warning shown in the expanded panel.
  - Backend: `GET /billing-admin/providers` extended to include `enrollment_stages` and `credentials` fields via a single additional query (no N+1).

---

## [1.42.0] — 2026-06-28

### Added
- **Agency provider roster & bulk invite**: Agencies and admins can now invite multiple providers at once rather than creating accounts one-by-one.
  - **Admin bulk invite** (`POST /admin/billing-providers/{bp_id}/bulk-invite-providers`): Admin opens "Invite Providers" on any billing provider row, enters a table of Name / Email / Doula Type rows, and clicks Send. Each row creates a provider account, assigns it to the agency, and sends a welcome email with a temporary password and deposit link. Rows with an email already in the system are skipped and reported. Stripe seat quantity updates automatically for agencies with an active subscription.
  - **Billing admin self-service** (`POST /billing-admin/roster/invite`): Billing admins can invite providers directly to their own agency from the new **My Providers** page (`/billing-admin/providers`) without going through DoulaShield admin.
  - **My Providers page** (`/billing-admin/providers`): Shows the current provider roster (name, email, NPI) and hosts the invite form. Added to the billing admin sidebar as the first navigation item.

---

## [1.41.2] — 2026-06-28

### Fixed
- **Enrollment status TypeScript build error**: Removed dead `maxLength` property access on `PCB_FORM_FIELDS` map after `ssn_last4` (the only field that carried `maxLength`) was moved to the encrypted Secure Information section. Fixes Vercel build failure introduced in v1.41.1.

---

## [1.41.1] — 2026-06-28

### Added
- **Encrypted sensitive enrollment data**: SSN, date of birth, and tax ID entered during PCB enrollment are now stored encrypted at rest using Fernet (same key used for CMS 1500 SSN).
  - **Database migration** (`0048_enrollment_sensitive_fields.py`): Adds `provider_dob_encrypted TEXT` and `enrollment_tax_id_encrypted TEXT` columns to `public.users`.
  - **Backend endpoints** (`/enrollment/me/sensitive-profile`): `GET` returns masked SSN last-4, DOB, and `has_*` flags. `PATCH` accepts `ssn` (4 or 9 digits), `dob` (YYYY-MM-DD), and `tax_id`; encrypts each before saving. Both actions are audit-logged with actions `READ_ENROLLMENT_SENSITIVE` and `WRITE_ENROLLMENT_SENSITIVE`.
  - **PCB pre-fill PDF**: Now reads DOB and SSN last-4 from the encrypted user fields instead of plaintext `task_data` JSONB. SSN last-4 is derived at PDF generation time — the raw SSN is never written to logs or unencrypted storage.
  - **Frontend** (`/enrollment-status`): Removed `dob` and `ssn_last4` from the plaintext PCB application form. Replaced with an amber-highlighted "Secure Information" section using `type="password"` inputs that call the new endpoint separately. Existing `has_*` flags surface confirmation that data is saved without revealing it.

---

## [1.41.0] — 2026-06-28

### Added
- **Lead Capture & CRM**: Full lead management system for tracking prospective providers and agencies.
  - **Backend public API** (`/api/v1/public/leads`): Three no-auth, rate-limited endpoints for capturing leads from the marketing site — `POST /webinar`, `POST /quiz`, `POST /contact`. Each creates a lead in the new `leads` table and fires an admin notification email.
  - **Backend admin API** (`/api/v1/admin/leads`): Authenticated CRUD endpoints for admin lead management — `GET /` (with filters: source, status, provider_type, search, date range), `POST /` (manual entry), `GET /:id`, `PATCH /:id` (update status, notes, follow-up date, etc.), `POST /:id/convert` (creates provider account via `AdminService.create_user()`, sends welcome + deposit email, links `converted_user_id`), `GET /stats` (total, new this week, converted count, conversion rate).
  - **Database migration** (`0047_leads.py`): New `leads` table with source, status, contact fields, JSONB `lead_data`, notes, follow-up timestamp, and FK links to `users` for assigned admin and converted user.
  - **Admin Leads dashboard** (`/admin/leads`): Full-featured React page with stats bar, filterable table (source/status/type/search), inline edit slide-out panel, and "Convert → Create Account" button for qualified/demo-scheduled leads.
  - **Config additions**: `ADMIN_NOTIFICATION_EMAIL` (receives new-lead notification emails), `CORS_EXTRA_ORIGINS` (comma-separated extra CORS origins for the separate marketing site).
  - **Sidebar**: Added "Leads" link to the admin navigation.
- **Landing page integration notes**: The marketing site (plain HTML, hosted separately on Netlify/Vercel/GitHub Pages) submits forms via vanilla `fetch` to `/api/v1/public/leads/*`. Set `CORS_EXTRA_ORIGINS` in `.env` to your marketing site domain once deployed.

---

## [1.40.2] — 2026-06-26

### Fixed
- **USPS Enhanced Addresses API compatibility (July 12 cutover)**: The new USPS Enhanced Addresses API (v3.3.1) requires the `addresses` OAuth2 scope in the client-credentials token request. Added `"scope": "addresses"` to the token POST in `usps_service.py`. The base URL, endpoint path, request parameters, and response fields DoulaShield uses (`address.ZIPCode`, `address.ZIPPlus4`) are unchanged — no other code updates needed. **Account action still required**: sign the new license agreement and set up an Enterprise Payment Account in the USPS Business Portal before June 25.

---

## [1.40.1] — 2026-06-26

### Added
- **Monthly cost column on Billing Providers table**: The admin Billing Providers screen now shows a "Monthly" column displaying seat count and calculated monthly total (e.g. "4 seats / $220/mo") for agencies with an active or trialing subscription. Computed client-side as `max(3, provider_count) × $55`. Shows "—" for agencies without an active subscription.

---

## [1.40.0] — 2026-06-26

### Added
- **Per-seat billing for billing providers**: Agency subscriptions now use a quantity-based Stripe price (`STRIPE_BILLING_PROVIDER_SEAT_PRICE_ID`) at $55/seat/month with a 3-seat minimum ($165/month floor). When an admin assigns a provider to an agency that already has an active subscription, the subscription quantity is updated immediately via `stripe.SubscriptionItem.modify`. Stripe handles prorated charges for mid-cycle additions automatically.
- **Remove provider from billing provider** (`POST /admin/billing-providers/{bp_id}/remove-provider`): New admin endpoint to unassign a doula from an agency. Decrements the subscription seat quantity (flooring at 3) and records the action in the audit log.
- **`STRIPE_BILLING_PROVIDER_SEAT_PRICE_ID`** config var: set to a Stripe recurring $55/unit price. Falls back to the legacy `STRIPE_AGENCY_MONTHLY_PRICE_ID` flat price if left blank, so existing deployments are unaffected until they opt into per-seat billing.

### How it works
- **Starting a subscription** for an agency with N providers: Stripe creates the subscription at `max(3, N)` seats → minimum charge $165/month.
- **Assigning a 4th+ provider**: seat quantity auto-increments; Stripe bills the prorated difference immediately.
- **Removing a provider**: seat quantity decrements, never below 3.
- The `monthly_total_cents` (seats × 5500) is returned in the assign/remove/start-subscription API response so the admin UI can display the new monthly total.

---

## [1.39.4] — 2026-06-26

### Added
- **PCB Client Evaluation form download link**: A "Download PCB Client Evaluation Form →" link now appears on each of the three client evaluation tasks (`pcb_client_eval_1/2/3`) in the enrollment status page, linking directly to the hosted PDF at `/docs/pcb-client-evaluation.pdf`.
- **Recommendation letter template**: A "Download Recommendation Letter Template →" link now appears on each of the three letter of recommendation tasks (`pcb_ref_letter_1/2/3`) in the enrollment status page. The template PDF (`/docs/pcb-recommendation-letter-template.pdf`) is a printable fill-in form providers can hand to clients, covering: client name, doula name, dates of service, free-form recommendation space, and a signature/date line.

### Changed
- Removed the now-redundant plain-text "Download the official PCB evaluation form at pacertboard.org/doula" sentence from the `pcb_client_eval_1` task description — the downloadable link in the UI replaces it.

---

## [1.39.3] — 2026-06-26

### Fixed
- **Provider enrollment status page crashes with AttributeError**: `CurrentUser` in this codebase only exposes `.id` and `.role` — not `.email` or `.full_name`. Two endpoints in `enrollment_provider.py` referenced `current_user.email` and `current_user.full_name` directly, causing an `AttributeError` whenever a provider (or admin impersonating a provider) loaded the enrollment status page or downloaded the PCB pre-fill PDF. Fixed by querying the `User` model from the database using `current_user.id` before constructing the response, following the same pattern already used by the agreement endpoints.

---

## [1.39.2] — 2026-06-26

### Fixed
- **Provider enrollment status page fails to load**: reportlab was imported at module level in `enrollment_provider.py`. If the library was not yet available in a freshly started container, the entire module failed to load — causing `GET /enrollment/me` to 500 for all providers. Moved reportlab imports inside `_build_pcb_prefill_pdf()` so a missing reportlab only breaks the PDF download endpoint, not the rest of the provider enrollment routes.

---

## [1.39.1] — 2026-06-26

### Fixed
- **Enrollment service creation error**: `AuditLogger.log()` was called with incorrect keyword arguments (`details=`, `request=`) across all five enrollment audit calls. Fixed to use the correct signature (`ip_address=`, `user_agent=`, `extra_context=`) and added missing `get_client_ip`/`get_user_agent` imports. Creating an enrollment service now succeeds without a 500 error.

---

## [1.39.0] — 2026-06-26

### Added
- **PCB application integration**: Providers can now fill in their PCB application personal info, demographics, and doula type directly in the enrollment status page (task #1 of the PCB stage). Clicking "Download Pre-filled Application" generates a formatted PDF with pages 6–8 pre-populated and a live checklist of task statuses — ready to print, sign, and submit.
- **PCB application PDF**: The official PCB Certified Perinatal Doula application (January 2024) is hosted at `/docs/pcb-doula-application.pdf` and linked from the enrollment status page for provider reference.
- **Notarized Acknowledgements & Release task**: Added `pcb_notarized_ar` task (page 14 of the PCB application must be physically notarized before submission) to both PCB pathways. Includes guidance on finding a notary.
- **Submit Application + $50 Fee task**: Added `pcb_application_submit` task covering PDF assembly, email submission to info@pacertboard.org, and the $50 application fee.
- **Improved client evaluation guidance**: All three client evaluation tasks now specify the required consent form, the 9 PCB competency dimensions, the within-last-12-months requirement, and the Pennsylvania client rule for non-PA-resident providers.
- **Improved training certificate guidance**: Training hours and HIPAA certificate tasks now list the exact fields PCB requires on each certificate (name, title, dates, hours, org name) and explicitly state that sign-in sheets are not accepted.
- **Experienced pathway experience documentation**: Replaced the vague "Proof of Active Practice" task with two specific tasks: `pcb_experience_current` (current position on letterhead with required fields) and `pcb_experience_previous` (previous positions for applicants needing additional hours, letterhead only — no resumes).
- New backend endpoint `PATCH /enrollment/me/{service_id}/tasks/{task_id}/data` — provider saves form data to task_data without changing task status.
- New backend endpoint `GET /enrollment/me/{service_id}/pcb-prefill.pdf` — generates a PDF pre-fill sheet using reportlab.

---

## [1.38.0] — 2026-06-26

### Added
- **Enrollment Services walkthrough guide**: A "How It Works" button on the Admin → Enrollment Services page opens a visual modal covering the full four-stage pipeline. Each stage section shows its task list, gate prerequisite, and a numbered step-by-step admin action guide. A "Key Rules & Reminders" panel covers stage gating enforcement, provider visibility, NPI bypass, and CAQH re-attestation cadence. The guide is available at any time without leaving the page.

---

## [1.37.1] — 2026-06-26

### Fixed
- **Sidebar sign-out hidden for admin**: The sign-out button and user footer were pushed off-screen for admin users because their sidebar has 9 nav links + 3 help links, overflowing the available height. Adding `overflow-y-auto` and `min-h-0` to the nav element makes it scroll internally while keeping the sign-out footer always visible.

---

## [1.37.0] — 2026-06-26

### Added
- **Surrogate Authorization Agreement gate**: Providers must read and electronically sign the Authorized Delegate and NPI Surrogate Authorization Agreement before accessing their Enrollment Status page. The agreement covers the agency's authority to act on the provider's behalf in NPPES, CMS I&A, CAQH ProView, and PROMISe™, data accuracy attestation, privacy commitments, limitation of liability, and revocation rights. Signature timestamp is recorded to the database; providers who have already signed see a confirmation note in the page header. Admins bypass the gate.
- **New endpoints**: `GET /api/v1/enrollment/me/agreement` (check whether the authenticated provider has signed) and `POST /api/v1/enrollment/me/sign-agreement` (record the electronic signature).
- **DB column** `surrogate_auth_signed_at` (migration 0046): nullable timestamptz on `users` tracking when each provider signed the surrogate authorization.

---

## [1.36.0] — 2026-06-26

### Added
- **Enrollment Status page** (`/enrollment-status`): Providers can now see their full credentialing checklist for every stage. Each task shows its label, full description, status badge, and any already-uploaded documents. Providers can upload documents (PDF/JPEG/PNG, up to 20 MB) directly to any incomplete task — uploading auto-advances a task from "not started" to "in progress". Admins retain sole control over marking tasks complete.
- **Credentialing Status dashboard card**: When a provider has at least one active enrollment service, a compact status card appears on the Dashboard showing the current stage, task completion count, and a four-stage pipeline pill row (✓ complete · ● in progress · ○ not started), with a link to the Enrollment Status page.
- **Enrollment Status sidebar link**: "Enrollment Status" now appears in the provider sidebar navigation between Reports and Settings.
- **Provider-facing API** (`GET /api/v1/enrollment/me`, `POST /api/v1/enrollment/me/{service_id}/tasks/{task_id}/documents`, `GET /api/v1/enrollment/me/{service_id}/documents/{doc_id}/url`): New endpoints scoped to the authenticated provider's own services. Document uploads reuse the same `store_image` / `get_signed_url` utilities as the admin enrollment upload.

---

## [1.35.0] — 2026-06-26

### Added
- **NPPES / NPI Setup stage**: A new stage between PCB Certification and Stage 2 (Enrollment) that tracks the full 7-step federal NPI application workflow. Auto-generates tasks for: creating an I&A System account (with surrogate tip), starting the NPI application (Type 1 Individual), completing the provider profile (exact legal name match required), entering business addresses (mailing vs. practice location rules), assigning taxonomy code 374J00000X (Doula), filling in the contact person and identifiers, and attesting/submitting. When all tasks are done the admin records the issued 10-digit NPI — DoulaShield writes it to the provider's profile.
- **NPPES tab**: The Enrollment Services admin page now shows four tabs — PCB Certification, NPPES / NPI Setup, Enrollment (Stage 2), and MCO Contracting (Stage 3).
- **Stage gate — NPPES requires PCB cert**: Creating an NPPES service is blocked (422) if `pcb_last_certified_on` is not set on the provider.
- **Stage gate — Stage 2 requires NPI**: Creating a Stage 2 enrollment service is now blocked (422) if the provider does not have an NPI on file. Providers who already have an NPI recorded can proceed without going through the NPPES service.
- **`complete-nppes` API endpoint**: `POST /admin/enrollment/services/{id}/complete-nppes` validates the NPI is exactly 10 digits, writes it to `user.npi`, and marks the service complete.

---

## [1.34.0] — 2026-06-26

### Added
- **Stage 2 — Enrollment**: Admins can now create an Enrollment (Stage 2) service for a provider who has a PCB certification date on record. Six tasks are auto-generated: W-9 Form, Government-Issued Photo ID, Liability Insurance Face Sheet, PROMISe™ Type 13 Application (Medicaid), PROMISe™ Type 130 Application (CHIP), and CAQH ProView Enrollment. The "Mark Enrollment Complete" modal records the PROMISe™ enrollment date, PROMISe ID/ATN, CAQH ProView ID, and liability insurance expiry — writing `promise_last_enrolled_on` and `liability_insurance_expires_on` back to the provider's profile.
- **Stage 3 — MCO Contracting**: Admins can create an MCO Contracting (Stage 3) service once Stage 2 is complete. Ten tasks are auto-generated: 5-Year Work History, Resume/CV, and one application+LOI task for each of the 8 PA Medicaid MCOs (AmeriHealth Caritas, Keystone First, UPMC For You, Geisinger Health Plan, Highmark Wholecare, UnitedHealthcare Community Plan, Aetna Better Health, Health Partners Plans). Each MCO task has a "Contract signed" date field to record when the individual contract is returned.
- **Stage filter tabs**: The Enrollment Services admin page now shows three tabs — PCB Certification, Enrollment (Stage 2), and MCO Contracting (Stage 3) — with a per-tab service count. Services are filtered to the active tab.
- **Stage badges**: Each enrollment service row now shows a colored stage badge (PCB in gray, Stage 2 in blue, Stage 3 in purple) alongside the existing status badge.
- **Stage gates**: Stage 2 requires `pcb_last_certified_on` to be set on the provider. Stage 3 requires a completed Stage 2 enrollment service for the same provider. The API returns a clear 422 error if the prerequisite is not met.
- **Enrollment Admin Guide — Stage 2 & 3 sections**: The Enrollment Admin Guide (`/enrollment-admin-guide`) now includes task-by-task instructions for both Stage 2 (what each document is, how to navigate PROMISe™ and CAQH ProView, what the liability face sheet must show) and Stage 3 (work history format, LOI guidance, MCO-specific notes, expected credentialing timeline).
- **New DB column**: `stage` VARCHAR(30) added to `enrollment_services` (migration 0045, default `'pcb'`).

---

## [1.33.0] — 2026-06-26

### Added
- **PCB Enrollment Service (dual-pathway)**: Admins can now manage the full Pennsylvania Certification Board (PCB) credentialing process for doula providers through a new Enrollment Services section in the admin sidebar. Two pathways are supported:
  - **Education/Training** (newly trained doulas): Collects training certificates (≥ 24 hours), HIPAA/confidentiality training certificate (≥ 1 hour), CPR certification, and 3 client evaluations. DoulaShield validates that training hours meet the 24-hour minimum before a task can be marked complete.
  - **Experienced** (currently practicing doulas): Collects proof of active practice, CPR certification, 3 client evaluations (within last year), and 3 letters of recommendation (within last year).
- **Enrollment Admin Guide**: A new reference guide (`/enrollment-admin-guide`) is available in the sidebar under Help for admin users. It covers task-by-task instructions for both pathways — what to collect, what to verify, how to handle common edge cases, and how to submit to PCB. Also includes a pre-submission checklist and guidance for recording the PCB certificate once received.
- **Automatic task seeding**: When an admin creates an enrollment service and selects a pathway, DoulaShield automatically generates the correct task checklist (6 tasks for Education/Training, 8 tasks for Experienced). No manual setup required.
- **Document upload per task**: Each task supports document uploads (PDF, JPEG, PNG, up to 20 MB). Uploading a document automatically advances a "not started" task to "in progress."
- **Profile write-back on completion**: When the admin records the PCB certificate date, DoulaShield writes `pcb_last_certified_on` to the provider's profile — the date that downstream credentialing steps (CAQH setup, MCO contracting) reference.
- **Hours validation**: Training hours and HIPAA hours are validated server-side — tasks requiring minimum hours cannot be marked complete if the threshold is not met.
- **New DB tables**: `enrollment_services`, `enrollment_tasks`, `enrollment_documents` (migration 0044).

---

## [1.32.1] — 2026-06-24

### Fixed
- **Aetna Better Health payer ID corrected**: DoulaShield was using `"AETNB"` as the EDI payer ID for Aetna Better Health of Pennsylvania, which is not a valid payer identifier in any clearinghouse directory. The correct EDI payer ID is **23228** (per Aetna's own Quick Reference Guide, which lists "Emdeon Payer ID: 23228"). Claims submitted via Availity's API now use the correct payer ID, preventing routing failures. Updated in `backend/app/services/availity_client.py`.
- **Documentation updated**: MANUAL.md MCO reference table corrected to show payer ID 23228 and notes the Office Ally portal fallback (Availity portal → "Medicaid Claim Submission – Office Ally"). BILLING_ADMIN_GUIDE.md updated with Aetna-specific submission guidance and paper mail address.

---

## [1.32.0] — 2026-06-24

### Fixed
- **Demo patient claims excluded from billing admin queue**: Claims belonging to patients flagged as `is_demo=True` (created while a provider has demo mode on) no longer appear in the billing admin's Agency Claims page. The backend `GET /billing-admin/claims` query now joins the Patient table and filters out demo patients, so billing admins only see real claims requiring action.

### Added
- **Billing Admin Guide**: A new reference guide is available from the sidebar under Help → "Billing Admin Guide" for all `billing_admin` users. The guide covers the full billing admin workflow: configuring Availity credentials, reviewing claims (SOAP notes, CMS 1500, audit packet), submitting to Availity, logging manual submissions, uploading supporting documents, and tracking paid/denied outcomes. Accessible at `/billing-admin-guide`; restricted to `billing_admin` and `admin` roles.

---

## [1.31.0] — 2026-06-24

### Added
- **Sample Remittance Advice PDF in Walkthrough Guide**: A downloadable `sample-remittance-advice.pdf` is now linked inside the Walkthrough Guide modal (both the admin Users page version and the provider Sidebar version). The PDF is a realistic PA Medicaid Provider Remittance Advice showing five sample claim outcomes — two paid in full, one partially adjusted (CO-45), and two denied (CO-4, CO-96) — with adjustment/denial reason codes, recommended actions, and a payment summary. Providers can download it and use it in step 6 to practice the EOB upload flow without waiting for a real remittance.

---

## [1.30.2] — 2026-06-23

### Fixed
- **Retroactive demo-patient flagging could delete real clients**: When demo mode was enabled, the previous logic marked every active patient for the provider as `is_demo = true` — including any real clients added before demo was turned on. Those would have been incorrectly deactivated on demo disable. Reverted to creation-time flagging only: `is_demo` is set at the moment a patient is created, based on whether the provider has demo mode on at that instant. Existing patients are never touched on enable.
- **`is_demo` now settable via `PATCH /patients/{id}`**: Added `is_demo` to `PatientUpdate` so an admin (or support) can explicitly mark a specific patient as `is_demo = true` when needed — for example, a patient created before migration 0043 deployed.

---

## [1.30.1] — 2026-06-23

### Fixed
- **Existing patients not flagged as demo on enable**: When an admin enables demo mode for a provider, all of that provider's currently-active patients are now marked `is_demo = true` — even if they were created before demo mode was turned on (or before migration 0043 added the flag). This means disabling demo mode will correctly clean them up. Previously, only patients created *after* demo was enabled carried the flag.

---

## [1.30.0] — 2026-06-23

### Added
- **Demo clients auto-removed when demo mode is disabled**: Clients created while a provider has demo mode on are now flagged with `is_demo = true`. When an admin disables demo mode, all of that provider's demo clients are automatically deactivated — they disappear from the Clients list without any manual cleanup. The provider's real clients are unaffected.
- **"Demo" badge on demo clients**: While demo mode is on, each demo client in the provider's Clients list shows a green "Demo" pill so the provider can visually distinguish them from real clients.
- **DB migration 0043**: adds `is_demo BOOLEAN NOT NULL DEFAULT false` column to `public.patients`.

---

## [1.29.2] — 2026-06-23

### Fixed
- **CMS 1500 missing from all audit packets**: `cms1500_service.generate_pdf()` called `claim_data.get()` unconditionally in the Box 22 resubmission-code block (lines 501–502). `audit_packet_service` called `generate_pdf()` without forwarding `claim_data`, so `claim_data` arrived as `None`, raised `AttributeError`, and was silently caught — `cms_bytes` was set to `None` and the CMS 1500 was never appended to the PDF. Fixed by (1) guarding the two Box 22 lines with `if claim_data`, (2) passing `claim_data` through from `generate_audit_packet()` so Box 22 and Box 29 are now filled correctly, and (3) replacing the bare `except` with `log.exception` so future failures appear in logs.

---

## [1.29.1] — 2026-06-23

### Fixed
- **Add Client form blocked by browser date validation**: The date-of-birth field (`<input type="date">`) could block form submission entirely if the user typed a date in MM/DD/YYYY format rather than using the date picker widget. The browser's native validation error appeared silently and prevented the React submit handler from running. Added `noValidate` to the form so all validation is handled by Zod and the backend. Also updated both walkthrough guide tables to label DOB as optional and note that the Referring NPI column does not correspond to an Add Client field.

---

## [1.29.0] — 2026-06-23

### Added
- **Provider Demo Mode**: Admins can now toggle a "Demo Mode" flag on any provider account from the Users page. While demo mode is on, claim submissions for that provider are simulated — a realistic `DEMO-XXXXXXXX` claim ID is generated and the claim appears as "Processing" in Reports, but nothing is sent to Availity. Status checks on demo claims are also intercepted. Disable demo mode when the provider is ready for live billing; their existing data is unaffected and real Availity submissions resume immediately.
- **Walkthrough Guide modal**: A "Walkthrough Guide" button on each provider row opens a reference card the admin can share (screen-share or screenshot) with a new provider. It contains six numbered workflow steps, a set of sample SOAP notes for a Prenatal 1 visit, and a table of 10 fake patients with realistic names, Medicaid IDs, MCOs (all nine options including FFS), dates of birth, addresses, and a placeholder NPI — enough to walk through the full workflow from adding a client to uploading an EOB.
- **Provider sidebar link**: While demo mode is on, a green "Walkthrough Guide" link appears in the provider's sidebar under the Help section. Clicking it opens the same reference card modal inline — so the provider always has the cheat sheet within reach without needing the admin to re-share it.
- **Auto-email on demo enable**: When an admin enables demo mode for a provider, the walkthrough guide is automatically emailed to the provider (via Resend). The email contains the same six workflow steps, SOAP notes, and patient table as the in-app modal.
- **DB migration 0042**: adds `is_demo BOOLEAN NOT NULL DEFAULT false` column to `public.users`.

---

## [1.28.9] — 2026-06-16

### Added
- **Admin "View As" between admin accounts**: Admins can now use the "View As" button to impersonate other admin accounts (not just providers). The impersonation banner shows correctly, and the impersonated session carries the `admin` role so admin pages load without redirect. `billing_admin` accounts remain non-impersonatable. Self-impersonation and nested impersonation (starting a second "View As" while already impersonating) are blocked.

---

## [1.28.8] — 2026-06-15

### Added
- **Reports page resubmission indicator**: A "↺ Resubmitted" row now appears below the Claim Pipeline tiles when any claims have been resubmitted, showing the count of affected claims and total resubmission attempts. Previously resubmitted claims were invisible in the aggregate view.

### Fixed
- **Settings save errors now show the actual server message**: The "Failed to save" and "Failed to save signature" error handlers previously swallowed all errors with a generic message, making it impossible to diagnose the failure. They now display the backend's error detail (e.g., "Storage failed: …" for Supabase issues). A 401 response redirects to the login page instead of showing a confusing error.

---

## [1.28.7] — 2026-06-15

### Fixed
- **CMS 1500 Box 29 amount format**: Paid amount was rendered as `100.00` (dollar-decimal). Now formatted as cents without a decimal point (`10000`), matching the Box 24F and Box 28 convention where the form pre-prints the decimal separator.

---

## [1.28.6] — 2026-06-15

### Changed
- **MCO field is now a dropdown on Add Client and Edit Client screens**: Replaced the free-text MCO input with a `<select>` listing all PA Medicaid MCOs (AmeriHealth Caritas, Keystone First, UPMC For You, Geisinger Health Plan, Health Partners Plans, Aetna Better Health, UnitedHealthcare Community Plan, Highmark Wholecare, FFS). OCR card scanning continues to populate the field via `setValue`.

---

## [1.28.5] — 2026-06-15

### Fixed
- **In-app Admin Guide and User Manual were out of date**: The static docs served at `/docs/admin-guide.md` and `/docs/manual.md` were behind the root source files by 35 and 6 lines respectively, missing agency claim queue and status update content added in v1.27.0–v1.28.0. Both files are now synced. Version headers in all four files updated to match the current app version.
- **User Manual missing agency EOB restriction note**: Added a callout to the Scanning Paper Remittances section explaining that agency-assigned providers do not have access to EOB scan features — their billing agency handles remittance processing.

---

## [1.28.4] — 2026-06-15

### Fixed
- **TypeScript build error in reports page**: The `axios.get` call for `/auth/me/provider-settings` was typed to only include `mco_contracts`, causing a type error when reading `billing_provider` from the response. Added `billing_provider: unknown | null` to the response type.

---

## [1.28.3] — 2026-06-15

### Fixed
- **CMS 1500 Box 33 shows doula's address instead of billing agency address**: Both the provider and billing-admin CMS 1500 endpoints were computing `billing_npi`/`billing_name` but not passing `billing_provider_data` to `generate_pdf()`. The service fell through to the `else` branch and used the doula's home address for Box 33. Both call sites now pass a `billing_provider_data` dict (name, address, city, state, zip, phone, NPI) when a `BillingProvider` is assigned, so Box 33 shows the agency's address.
- **EOB Remittance scanner visible for agency-assigned providers on Reports page**: The Reports page now reads `billing_provider` from the `/auth/me/provider-settings` response and hides the "Remittance / EOB Scan" section when the provider is assigned to a billing agency. This matches the existing frontend guard on the visit page and the backend 403 guard added in v1.28.0.

---

## [1.28.2] — 2026-06-14

### Fixed
- **Black boxes in CMS 1500 signature fields (Box 12 and Box 31)**: ReportLab renders RGBA transparent pixels as black when overlaying a PNG signature image onto the PDF. The signature is now composited onto a white RGB background using its alpha channel as a mask before being drawn, so transparent areas appear white on the form instead of as black blocks.

---

## [1.28.1] — 2026-06-14

### Fixed
- **TypeScript build error in `FilePreviewModal`**: Axios `content-type` header has a union type that includes non-string values. Cast via `String()` to satisfy the type checker.

---

## [1.28.0] — 2026-06-14

### Added
- **Comprehensive billing admin claim review panel**: Expanding a claim row now fetches a full review snapshot (`GET /billing-admin/claims/{claim_id}/review`) with three collapsible sections:
  - **Claim Details** — payer, procedure code, diagnosis code, billed amount, resubmit count, MA 91 signature status.
  - **Visit Notes** — the provider's full SOAP note (subjective, objective, assessment, plan, entry, birth notes).
  - **Documents** — buttons to preview/download the CMS 1500 PDF, the audit packet PDF, and the source document image (if the provider scanned one); a list of billing-admin-uploaded supporting files; and upload buttons for Prior Auth, Eligibility, EOB Received, and Other document types.
- **Billing admin audit packet**: New `GET /billing-admin/claims/{claim_id}/audit-packet.pdf` endpoint generates the full audit packet (CMS 1500 + SOAP notes + eligibility + MA 91 PDF + credential summary) scoped to the calling agency, accessible from the expanded claim row.
- **Billing admin document upload**: New `POST /billing-admin/claims/{claim_id}/documents` endpoint (multipart/form-data) stores supporting documents in Supabase Storage and records them in the new `claim_documents` table. New `GET /billing-admin/claims/{claim_id}/documents/{doc_id}/file` endpoint returns a short-lived presigned URL for previewing uploaded documents.
- **Generic `FilePreviewModal` component**: `frontend/src/components/ui/FilePreviewModal.tsx` — handles both PDF (iframe) and image (img tag) previews, supports both authenticated-blob fetch (`fetchUrl`) and direct presigned URLs (`directUrl`), with download button.
- **New `claim_documents` table** (`0041_claim_documents.py`): stores billing-admin-uploaded files per claim with foreign keys to `claims` and `users`.
- **EOB remittance backend guard**: `POST /ocr/handbook` with `page_type='remittance_eob'` now returns 403 for any provider assigned to a billing agency, adding backend defense-in-depth to the existing frontend restriction.

---

## [1.27.1] — 2026-06-14

### Added
- **CMS 1500 preview modal for billing admin**: The "Download CMS 1500 (PDF)" button in the expanded claim row is replaced by "Preview CMS 1500", which opens an inline modal showing the completed form in an iframe. A "Download PDF" button inside the modal saves the file (no second network request — uses the same blob). Box 12 (MA 91 patient signature) and Box 31 (provider signature) are both embedded in the preview exactly as they would appear on the submitted form. The new `CMS1500PreviewModal` component (`frontend/src/components/ui/CMS1500PreviewModal.tsx`) is reusable for future contexts.

---

## [1.27.0] — 2026-06-14

### Changed
- **Agency claims routing**: Providers assigned to a billing agency now always have their claims routed to the agency review queue (`pending_billing_review`), even when the agency has not yet configured Availity credentials. The billing admin decides whether to submit via Availity or log a manual submission.
- **Billing admin manual submission**: The Agency Claims page now supports logging a manual submission (marking a claim as submitted/paid/denied without going through Availity), for cases where the agency submitted via paper, MCO portal, or phone. Rows are also now expandable inline to see claim details and download the CMS 1500 PDF before acting.
- **Billing admin CMS 1500 download**: Billing admins can download the CMS 1500 PDF for any claim in their queue via a new `GET /billing-admin/claims/{claim_id}/cms1500.pdf` endpoint. The PDF is generated using the provider's NPI and the agency's group NPI.
- **Provider manual status updates blocked for agency providers**: Providers assigned to a billing agency can no longer use the manual "Update status" form on the visit page. Their claims are managed entirely by the billing admin once submitted for review.

---

## [1.26.1] — 2026-06-13

### Fixed
- **Admin client scoping corrected**: v1.26.0 incorrectly blocked admins from managing their own clients entirely. Admins can now create and view their own clients (scoped to their user ID). During impersonation, created clients are still scoped to the provider's user ID as intended. The patient list/search endpoints now consistently use `list_for_provider(current_user.id)` for all roles — admin's own clients have `provider_id = admin.id`, and during impersonation `current_user.id = provider.id` via JWT, so isolation is automatic with no role branching.
- **Admin sidebar restored**: Admins again see both provider nav links (Dashboard, Clients, Reports, Settings) and admin nav links (Users, Billing Providers, Audit Logs) outside of impersonation sessions.

---

## [1.26.0] — 2026-06-13

### Changed
- **Admin impersonation — clients scoped to provider only**: When an admin uses "View as" to impersonate a provider and creates a client, that client is now exclusively under the provider and not visible to the admin outside of impersonation.
  - Backend: `GET /api/v1/patients`, `POST /api/v1/patients`, and `POST /api/v1/patients/search` now return 403 when called with an admin token. Admins can only access patient data through an active impersonation session (where their token role is "provider").
  - Frontend: The admin sidebar no longer includes provider navigation links (Clients, Dashboard, Reports, Settings). Admins see only admin links outside of impersonation; provider links are shown during an impersonation session as before.

---

## [1.25.9] — 2026-06-12

### Fixed
- **CMS 1500 Box 33a shows rendering provider NPI instead of billing agency NPI**: When a provider is assigned to a billing agency, the CMS 1500 service was falling back to the rendering provider's NPI for Box 33a because `billing_provider_data` is not passed at the call sites. The call sites already supply `billing_group_npi` (the agency group NPI) inside `provider_data`; the service now reads that field as the source for Box 33a, falling back to the rendering NPI only when no agency is assigned.

---

## [1.25.8] — 2026-06-12

### Fixed
- **CMS 1500 Box 24J shows agency NPI instead of provider NPI**: Both the CMS 1500 preview/download and the audit packet were passing `billing_npi` (the agency group NPI) as `provider_data["npi"]`, which the PDF service writes to Box 24J (rendering provider NPI). Box 24J must always contain the individual rendering provider's NPI. Fixed both call sites to use `user.npi` for `provider_data["npi"]`; `billing_npi` continues to flow to Box 33a via `billing_group_npi` as intended.

---

## [1.25.7] — 2026-06-12

### Changed
- **Agency-aware claims UI for providers**: Providers assigned to a billing agency with Availity credentials configured now see context-appropriate UI on visit pages.
  - Pre-submission button reads "Preview CMS 1500 & Submit for Review" instead of "Preview CMS 1500 & Submit".
  - Inside the CMS 1500 modal, the submit button reads "Send to Agency Review" and an orange notice explains the claim will go to the agency queue first.
  - Claims in `pending_billing_review` status display an "Pending Agency Review" badge (orange) and show an explanatory message instead of the "Refresh status" button (which was meaningless before the agency admin submits to Availity).
  - Providers not assigned to an agency, or assigned to an agency without Availity credentials, see no change.

---

## [1.25.6] — 2026-06-12

### Added
- **`STRIPE_AGENCY_MONTHLY_PRICE_ID` environment variable**: Billing agencies (billing providers) can now be billed at a different Stripe price than individual providers. Set this variable in your Railway environment to the `price_1…` ID of your agency subscription product. If left blank, the system falls back to `STRIPE_MONTHLY_PRICE_ID` so existing deployments are unaffected.

---

## [1.25.5] — 2026-06-12

### Fixed
- **"View as" button missing from Users page**: The button and its `handleViewAs` handler were accidentally dropped in the v1.21.0 billing provider commit. Restored: admins can again click "View as" on any provider row to enter an impersonation session scoped to that provider's data, with the amber banner and "Exit" button appearing on all pages.

---

## [1.25.4] — 2026-06-12

### Fixed
- **"View Claims" and "Settings" buttons on Billing Providers page cause app to close**: These links used plain `<a>` tags instead of Next.js `Link`, triggering a full browser reload. On reload the in-memory Zustand auth store is reset to `isAuthenticated: false`; if the subsequent token-refresh cookie exchange fails (CORS edge cases, timing), the app calls `logout()` and redirects to `/login`, appearing as if the app closed. Replaced both `<a>` tags with `Link` for client-side navigation so the auth state is preserved.

---

## [1.25.3] — 2026-06-11

### Fixed
- **Billing admin agency not linked via "Create & Send Email"**: The `create_and_invite` endpoint accepted `managed_billing_provider_id` in the request body but silently discarded it, so billing admins created through "Create & Send Email" had no linked agency. Every subsequent visit to the Agency Settings page returned 404 → "Failed to load agency settings." The fix applies the same `managed_billing_provider_id` assignment that already existed in `create_account_only`.

---

## [1.25.2] — 2026-06-11

### Fixed
- **Agency settings / billing-admin endpoints crash**: All five billing-admin endpoints (`GET /billing-admin/claims`, `GET /billing-admin/providers`, `GET /billing-admin/agency-settings`, `PATCH /billing-admin/agency-settings`, `POST /billing-admin/claims/{id}/submit`) were referencing `current_user.managed_billing_provider_id`, which does not exist on the `CurrentUser` object (JWT only carries `id` and `role`). Added `_get_managed_bp_id(user_id, db)` helper that queries the column from the database; all five endpoints now use an `await` DB lookup instead of the non-existent attribute.

---

## [1.25.1] — 2026-06-11

### Fixed
- **`billing_admin` role constraint (CRITICAL)**: Creating a user with `role: "billing_admin"` triggered `asyncpg.exceptions.CheckViolationError` because the PostgreSQL check constraint on `public.users.role` only permitted `('provider', 'admin')`. Alembic migration 0040 drops and recreates the constraint to include `'billing_admin'`.
- **Admin view of billing-admin pages**: All billing-admin API endpoints (`GET /billing-admin/claims`, `GET /billing-admin/providers`, `GET/PATCH /billing-admin/agency-settings`, `POST /billing-admin/claims/{id}/submit`) now accept an optional `?bp_id=<uuid>` query param. When a platform admin provides this param, they see that agency's data without needing to log in as the billing admin. The admin billing-providers page gains "View Claims" and "Settings" action links for each agency row.
- **Individual subscription cancelled on agency assignment**: When a provider is assigned to a billing agency via `PUT /admin/billing/assign-provider`, their individual Stripe subscription is automatically cancelled (if active/trialing and Stripe is configured). Cancellation result is recorded in the audit log.

### Docs
- **Admin Guide**: Added "Billing Admin Role", "Shared Availity Credentials and the Claim Review Queue", "Configuring Agency Availity Credentials", and "Admin View of Billing Admin Pages" sections. Added `SUBMIT_CLAIM_TO_QUEUE`, `UPDATE_AGENCY_AVAILITY`, `SUBMIT_AGENCY_CLAIM`, and `ASSIGN_BILLING_PROVIDER` to the audit action types reference table.

---

## [1.25.0] — 2026-06-11

### Added
- **Agency onboarding email**: When a new `BillingProvider` record is created, the linked billing admin automatically receives a setup confirmation email with the agency name, Group NPI, and links to the claims queue and Agency Settings page.
- **`billing_admin` role creation fix**: `create_and_invite` endpoint no longer downgrades `billing_admin` role to `provider`; all three roles (`provider`, `admin`, `billing_admin`) are now accepted correctly.
- **Shared Availity credentials on BillingProvider**: `availity_client_id_encrypted`, `availity_client_secret_encrypted`, and `availity_npi` columns added to the `billing_providers` table (Alembic migration 0039). Billing admins store agency-level credentials used to submit on behalf of all their providers.
- **Agency claim review queue**: When a provider assigned to a billing agency submits a claim, it enters `pending_billing_review` status instead of going directly to Availity — provided the agency has Availity credentials configured. If no agency credentials are set, the individual provider's credentials are used as before (backward compatible).
- **`GET /billing-admin/agency-settings`** + **`PATCH /billing-admin/agency-settings`**: Billing admins can view and update their agency's Availity Client ID, Client Secret (write-only, stored encrypted), and NPI. Returns `availity_connected` boolean and `availity_npi`.
- **`POST /billing-admin/claims/{claim_id}/submit`**: Billing admin submits a queued claim to Availity using agency credentials. Verifies claim ownership (provider must belong to the billing admin's agency), constructs the Availity request from stored `claim_data`, and updates claim status.
- **Agency Settings page** (`/billing-admin/settings`): New frontend page with agency info (read-only), Availity NPI input, Client ID and Client Secret fields (write-only with "Connected ✓" badge), and an explanation of how the agency claim queue works.
- **"Submit ↗" button on agency claims**: Claims page now shows an amber "Pending Review" badge and a "Submit ↗" action button for queued claims; "pending_billing_review" added to the status filter dropdown.
- **Sidebar "Agency Settings" link** for billing-admin role.
- **`ClaimsService._make_agency_client()`**: Service-level helper mirroring `_make_client()` but using `BillingProvider` Availity credentials and scoping the Redis token cache to the billing provider ID.

### Fixed
- **BillingProvider claim body field names**: Corrected `billing_provider.npi` → `group_npi` and `billing_provider.zip_code` → `zip` in the claim submission body builder to match the actual model columns.

---

## [1.24.1] — 2026-06-11

### Fixed
- **Backend startup crash** — `AssertionError: Status code 204 must not have a response body` on the `DELETE /admin/billing-providers/{bp_id}` endpoint. With `from __future__ import annotations` active, FastAPI 0.115 cannot correctly resolve `-> None` return types on endpoints that use complex `Annotated[..., Depends()]` parameters, causing the route registration to treat the 204 as having a body. Fixed by using `response_class=Response` and returning `Response(status_code=204)` explicitly.

---

## [1.24.0] — 2026-06-11

### Added
- **Admin Billing Providers page** (`/admin/billing-providers`): Full CRUD UI for billing agencies — create/edit modal with Group NPI, address, city, state, ZIP, phone; stats cards showing provider count, billed/paid totals, denial rate; per-row start-subscription, edit, and delete actions.
- **Agency Claims page** (`/billing-admin/claims`): Billing admin role now has a dedicated `/billing-admin/claims` page showing all claims across their managed agency's providers, with provider and status filters and aggregate stats cards.
- **Admin Users page** agency assignment: "Agency" column in the users table, "Assign Agency" per-row action with billing-provider dropdown modal; `billing_admin` option in Create User modal with managed-agency selector.
- **Role badge in sidebar**: Each role now shows a coloured pill badge (purple=Admin, teal=Billing Admin, blue=Provider) under the sign-out button.
- **`require_billing_admin` RBAC guard**: New FastAPI dependency that verifies the requesting user is a `billing_admin` and has a `managed_billing_provider_id`; used on all `/billing-admin/*` routes.
- **Alembic migration 0038** (`reconcile_billing_providers`): Idempotent `ADD COLUMN IF NOT EXISTS` guard for `managed_billing_provider_id` on the users table, ensuring clean `alembic upgrade head` on any environment.

---

## [1.23.2] — 2026-06-11

### Fixed
- **Startup crash (healthcheck failure)**: `billing_provider_id` was defined twice in the `User` SQLAlchemy model — once before `managed_billing_provider_id` and again after it. The duplicate triggered a mapper configuration error at import time, preventing uvicorn from ever binding and causing all Railway healthchecks to fail. Removed the redundant definition.
- **Vercel build failure (TypeScript)**: The admin impersonation handler (`handleViewAs`) constructed an inline `User` object missing the `managed_billing_provider_id` field, which is required by the `User` interface. Added `managed_billing_provider_id: null` to the object literal to fix the type error.
- **Alembic revision collision (second fix)**: Two migration files claimed revision `"0034"` and two claimed revision `"0035"`, producing multiple heads and causing `alembic upgrade head` to fail before uvicorn could start. Removed the superseded old-schema `0035_billing_providers.py` and renumbered the newer billing-providers, billing-admin-role, and claim-filing-deadline migrations to `0035`/`0036`/`0037` respectively, restoring a clean linear chain: `0034 → 0035 → 0036 → 0037`.
- **Startup crash (idempotent migrations)**: Migrations 0035/0036/0037 used `op.create_table()` and `op.add_column()` which fail if the DB objects already exist (created earlier via manual Supabase SQL). Converted all three to raw `op.execute()` calls with `CREATE TABLE IF NOT EXISTS` / `ADD COLUMN IF NOT EXISTS` so `alembic upgrade head` succeeds regardless of prior manual schema changes.

---

## [1.23.1] — 2026-06-11

### Added
- **Admin guide synced to v1.23.1**: `frontend/public/docs/admin-guide.md` updated from v1.13.0 to v1.23.1, documenting all features added since v1.13.0 including billing agencies, billing admin accounts, billing provider reporting, and claim filing deadline reminders.

### Fixed
- **Alembic migration revision collision**: Two migration files both claimed revision `"0034"`. This caused `alembic upgrade head` to fail with a "multiple heads" error at container startup. Resolved by re-sequencing the billing providers migrations to `0034`/`0035`/`0036` with a clean linear chain.

---

## [1.23.0] — 2026-06-11

### Added
- **Billing provider reporting** (`GET /api/v1/admin/stats/billing-providers`): Returns per-agency aggregates — provider count, total claims, billed/paid amounts, and denial rate. Stats cards displayed on the Billing Providers admin page.
- **Claim filing deadline reminders**: Every new claim (Availity or manual) automatically gets a `filing_deadline_date` set to service_date + 365 days. A new `days_until_filing_deadline` computed field is returned on `ClaimRead`. A coloured deadline chip appears in the visit form claim panel (gray > 30 days, amber 8–30 days, red ≤ 7 days or overdue). Automated emails are sent at 30, 14, 7, 3, 1, and 0 days before the deadline. Migration `0036`.

---

## [1.22.0] — 2026-06-11

### Added
- **`billing_admin` role**: New user role for billing agency staff. Billing admins log in with a restricted sidebar (Agency Claims + Settings only) and can view and update EOB outcomes for claims from their managed billing provider's doulas. New endpoints `GET /billing-admin/claims` and `PUT /billing-admin/patients/{id}/visits/{type}/claims/manual`. Migration `0035` adds `managed_billing_provider_id` to users.
- **Admin Impersonation ("View As User")**: Admins can click "View as" on any provider row in the Users table to enter a fully-scoped impersonation session. Every data fetch is automatically filtered to that provider's records. A persistent amber banner at the top of every page makes the impersonation session impossible to miss. One click on "Exit" restores the admin session without re-login. Page refresh naturally ends impersonation (in-memory only — nothing persisted). Full HIPAA audit trail: `IMPERSONATE_START` and `IMPERSONATE_END` events with admin ID, target ID, and target email in `extra_context`.
  - Backend: `POST /api/v1/admin/users/{user_id}/impersonate` (admin-only) returns a short-lived provider JWT with `imp` extra claim
  - Backend: `POST /api/v1/auth/impersonate/end` records the audit end event
  - Frontend: `priorSession` Zustand state holds the admin token in memory; `startImpersonation` / `exitImpersonation` swap tokens seamlessly
  - Frontend: `ImpersonationBanner` — fixed amber bar with provider name and Exit button
  - Sidebar admin links auto-hide during impersonation (provider role is active)
  - Admin routes redirect impersonated sessions to `/dashboard` (existing role guard)

---

## [1.21.7] — 2026-06-08

### Added
- **Favicon** (`favicon.ico` + `favicon.png`): dedicated shield-mark icon for browser tabs and Apple touch icon, replacing the scaled-down full logo. `favicon.ico` includes 16/32/48 px sizes for crisp rendering across all browsers.

---

## [1.21.6] — 2026-06-08

### Changed
- **Logo replaced with original brand asset**: swapped the SVG-generated approximation for the professionally designed DoulaShield PNG — clean line-art shield, correct doula+baby figure, proper magenta/orange typography, and HIPAA tagline.

---

## [1.21.5] — 2026-06-08

### Added
- **DoulaShield logo** (`frontend/public/logo.png` + `logo.svg`): the brand logo now displays in the sidebar, mobile top bar, login page, forgot-password page, reset-password page, and browser favicon/tab icon.

---

## [1.21.4] — 2026-06-06

### Fixed
- **Vercel build failure — `visitDate` not in scope**: The claim deadline inline warning in the visit form referenced `visitDate`, which was a local variable inside `handleSubmitClaim()` and not accessible at JSX render scope. Replaced with `watch('visit_date')` called inline, which is valid at any render depth.

---

## [1.21.3] — 2026-06-05

### Fixed
- **In-app manual pages showed v1.13.0 content**: `frontend/public/docs/manual.md` and `frontend/public/docs/admin-guide.md` are the files the app fetches at runtime to render the User Manual and Admin Guide pages. These copies had not been updated since v1.13.0 while the repo-root originals were already at v1.21.0. Synced both copies so the in-app pages now show current content.

---

## [1.21.2] — 2026-06-05

### Fixed
- **MOD-U8 error code description wrong**: The seeded description incorrectly said "Labor & Delivery (T1033) did not include the U8 modifier" — T1033 has no modifier; U8 belongs to T1032 postnatal claims. Description and fix instructions corrected.
- **MANUAL.md inline deadline warning thresholds**: Blue banner description said "more than 30 days since service" but code fires at exactly 30 days; corrected to "30 or more days." Red banner corrected to "within 7 days of the deadline or already overdue."
- **MANUAL.md CAQH dashboard vs. email threshold**: Email reminders start at 30 days remaining; the dashboard banner does not appear until 14 or fewer days remain. Added explicit callout.

---

## [1.21.1] — 2026-06-05

### Fixed
- **ADMIN_GUIDE.md audit action type errors**: Two action strings in the Reference table were incorrect — `MFA_SETUP` (real: `MFA_ENROLL`) and `CREATE_PROVIDER_ACCOUNT` (real: `CREATE_AND_INVITE_PROVIDER`).
- **ADMIN_GUIDE.md missing audit actions**: `GENERATE_AUDIT_PACKET` (v1.17.0) and `RESUBMIT_CLAIM` (v1.20.0) were absent from the reference table.
- **ADMIN_GUIDE.md version header stale**: Updated to `v1.21.0` with a Medicaid Audit Packets section added to the Audit Logs chapter.
- **MANUAL.md missing Dashboard section**: New "Understanding the Dashboard" subsection lists all banners with trigger thresholds and required actions.
- **MANUAL.md missing Box 22 documentation**: Resubmitted claims automatically set CMS 1500 Box 22 to code 7 with the original Availity claim ID.
- **MANUAL.md Claims & Billing section order**: Reordered to Submit → Track Status → Denial/Resubmit → Audit Packet → EOB Scan → Deadlines.
- **MANUAL.md TOC missing sub-entries**: Added indented sub-section links under Claims & Billing and Settings.

---

## [1.21.0] — 2026-06-11

### Added
- **BillingProvider entity** (`billing_providers` table): Billing agencies are now a first-class entity with their own Stripe subscription, group NPI, and contact details. Doulas can be assigned to a billing provider; when assigned, CMS 1500 Box 33/33a uses the agency name and group NPI, and the Stripe subscription is charged to the agency rather than the individual doula. New admin page at `/admin/billing-providers`. Migration `0034`.
- **Billing provider CRUD endpoints** (`GET/POST/PUT/DELETE /admin/billing-providers`, `assign-provider`, `start-subscription`).
- **Claim remittance matching is unaffected** — `_update_claims_from_remittance()` continues to match by `availity_claim_id` (Availity's control number), independent of Box 33a NPI.
- **Sample EOB PDFs and generator script** (`sample_eob.pdf`, `sample_eob_denial.pdf`, `generate_sample_eob.py`): Test remittance files matching DB patient names for EOB scanner testing.

---

---

## [1.20.1] — 2026-06-05

### Fixed
- **Resubmitted Availity claims were landing as duplicates**: `resubmit_claim()` was re-posting the original claim body verbatim, so Availity treated it as a new claim and triggered DUP-CLAIM on the second attempt. The payload now injects `claimFrequencyTypeCode: "7"` (837P replacement indicator) and `originalClaimId` (the prior Availity claim control number) so Availity correctly processes it as a corrected resubmission rather than a duplicate.
- **CMS 1500 Box 22 not populated on resubmissions**: Box 22 (Resubmission Code + Original Ref. No.) was always blank. It now fills with code `7` and the original Availity claim ID when `resubmit_count > 0`; original claims get code `1`.

---

## [1.20.0] — 2026-06-05

### Added
- **Claim error codes with auto-detection**: New `claim_error_codes` table seeds four predefined PA Medicaid error codes — MOD-U8 (Modifier Conflict), SIG-MISS (Missing Signature), DT-RANGE (Date Invalid), DUP-CLAIM (Potential Duplicate). When a claim is denied, the denial reason text is automatically scanned using keyword matching to assign the appropriate code. Unknown X12 adjustment codes (e.g. CO-45) are extracted via regex and auto-created in the DB as custom entries (`is_custom=true`) for future reference.
- **Claim resubmission**: Denied claims now show a "↺ Resubmit Claim" button. For Availity claims, the original claim payload stored in `claim_data` is re-posted to Availity and the same record is updated with the new submission ID. For manual MCO claims, the status is reset to `submitted` so the provider can track the new outcome. Each resubmission increments `resubmit_count` for audit visibility.
- **Error code detail card in denied claim UI**: When a matched error code exists, the visit form claim panel shows a colour-coded detail card with the code title, description, clinical risk level, and step-by-step fix instructions — giving providers immediate actionable guidance without leaving the page.
- **`GET /api/v1/claim-error-codes`**: New endpoint returns all error codes (predefined and auto-discovered custom codes) for reference.
- **`POST /api/v1/patients/{patient_id}/visits/{visit_type}/claims/resubmit`**: New resubmit endpoint; returns the updated `ClaimRead` after resubmission.

### Changed
- `ClaimRead` schema now includes `error_code: str | null`, `resubmit_count: int`, `denial_reason: str | null`, and `remittance_id: uuid | null`.
- `ManualClaimUpsert` accepts an optional `denial_reason` field so providers logging a denied paper EOB can record the reason.

---

## [1.19.3] — 2026-06-05

### Fixed
- **Timer and End Visit button hidden behind amber location warning**: When a provider started a visit more than 500 ft from the client's address, the amber distance-warning panel was shown as a mutually exclusive branch of a ternary, completely hiding the elapsed-time timer and End Visit button. Restructured the in-person panel so the amber warning and the green timer/End Visit panel are both rendered when the visit is started — the amber block now appears above the green panel rather than replacing it.

---

## [1.19.2] — 2026-06-05

### Fixed
- **EOB PDF upload — "This page couldn't load" crash**: The Reports page EOB scanner does not supply a `patient_id` (not applicable for a provider-level remittance scan). The `scan_handbook` endpoint had `patient_id` as a required form field, so FastAPI returned a 422 whose `detail` is an array of validation-error objects. `ImageUploadScanner` passed that array to `setError`, React threw "Objects are not valid as a React child", and Next.js replaced the page with its error screen. Fixed by making `patient_id` optional (`= None`) in `scan_handbook` and updating `ImageUploadScanner` to only use `detail` as the error string when it is actually a plain string — FastAPI validation arrays are silently ignored and fall back to the generic user-facing message.

---

## [1.19.1] — 2026-06-05

### Fixed
- **EOB PDF scanning — switched from Anthropic PDF beta API to pypdf text extraction**: The Anthropic PDF document beta (`betas=["pdfs-2024-09-25"]`) is not supported by `claude-haiku-4-5-20251001`, causing a 422 error on every PDF upload. Replaced with pypdf text extraction: `PdfReader` pulls text from all pages and sends it as a standard text prompt — cheaper, model-agnostic, and no beta flags required. Works for all digitally-generated EOBs from MCO portals. Scanned-image PDFs (which produce no extractable text) now surface a clear user-facing message instead of a generic error.
- **EOB scan error messages**: Frontend now shows the specific detail from the backend (e.g. "This PDF appears to be a scanned image — please photograph the paper remittance instead") rather than a generic "Could not read" fallback.

---

## [1.19.0] — 2026-06-05

### Added
- **EOB / Remittance scan — PDF upload support**: Providers can now upload a digital EOB PDF directly instead of photographing a paper remittance. The `ImageUploadScanner` component gains an `acceptPdf` prop; when enabled it shows two buttons: "Take photo" (camera, mobile-optimised) and "Upload PDF / image" (file picker, accepts JPEG, PNG, PDF). Both EOB scan entry points — the central scanner on the Reports page and the per-visit scanner on manual-MCO claim sections — now accept PDFs. Maximum upload size increased to 20 MB.

---

## [1.18.5] — 2026-06-05

### Fixed
- **Audit Packet — ZipZign signed MA 91 PDF inserted at page 7 instead of page 5**: The ZipZign pages were appended after all six narrative sections. Fixed the assembly order to split the narrative at the MA 91 section boundary (page index 3) and insert the ZipZign pages immediately after, so the executed signature document follows directly after the MA 91 Certification section before Provider Credentials and Billing Record.

---

## [1.18.4] — 2026-06-05

### Fixed
- **Audit Packet — ZipZign signed MA 91 PDF still 404**: The download URL was wrong. ZipZign's PDF-serve endpoint is `GET /pdf/:id` (not `/api/documents/:id/download`). The document ID alone provides security (128-bit unguessable); no Authorization header is required. Fixed the URL and removed the auth header from the fetch call.

---

## [1.18.3] — 2026-06-05

### Fixed
- **CMS 1500 — Box 24A service date year shown as 4 digits**: Changed `svc_yy` formatting from `%Y` (2026) to `%y` (26) so both the "From" and "To" year fields in Box 24A render as 2-digit years, matching the CMS 1500 standard. Both the `date` and string-split code paths are corrected. DOB fields (Box 3, Box 11a) remain 4-digit.

---

## [1.18.2] — 2026-06-04

### Fixed
- **CMS 1500 — Radio buttons (Box 1, 3, 11a) not visually rendering in browser PDF viewer**: Switched from relying solely on AcroForm `/AS` + `NeedAppearances` (which Chrome's PDFium renderer does not always honour) to drawing explicit filled dots at the exact widget center coordinates using a reportlab overlay. The overlay is applied after all AcroForm writes and signature overlays, so radio selections are painted as real PDF graphics that render in every viewer unconditionally.
- **CMS 1500 — Text fields (Box 24A and others) not rendering without NeedAppearances support**: Changed `auto_regenerate=False` → `auto_regenerate=True` in the pypdf field-fill call so proper `/AP /N` appearance streams are generated for every text field. Fields are now visible in viewers that ignore `NeedAppearances`.
- **Audit Packet — ZipZign-signed MA 91 PDF missing even when patient has signed**: Removed the `ma91_status == "signed"` guard from the ZipZign download in the audit packet endpoint. The download is now attempted whenever `ma91_zipzign_request_id` is set, because the webhook that flips the status to "signed" may not have fired if `BACKEND_URL` was misconfigured at the time of signing. The PDF is included only if the API returns valid PDF bytes. Structured `log.info`/`log.warning` messages are emitted so failures are diagnosable in Railway logs.

---

## [1.18.1] — 2026-06-04

### Fixed
- **CMS 1500 — Radio buttons (Box 1 Medicaid, Box 3 Sex, Box 11a Insured Sex) not rendering in PDF viewers**: Added `NeedAppearances=True` to the AcroForm after all field writes. Without this flag, viewers like Chrome's built-in PDF renderer use pre-built appearance streams (which are blank in the form template) rather than regenerating visuals from the stored `/V` and `/AS` values. This is the root cause of radio buttons writing correctly at the byte level (confirmed) but not displaying visually.
- **CMS 1500 — Box 24A "To" date year blank**: Root cause was also `NeedAppearances` — the field value was being written correctly but not rendered. Resolved by the same fix above.
- **CMS 1500 — Box 29 (Amount Paid) never populated**: Added `amt_paid` to `generate_pdf`'s `text_fields` dict, sourced from a new `claim_data` parameter. The `download_cms1500` endpoint now fetches the claim record for the visit and passes the paid amount; when a claim is paid the amount appears in Box 29.
- **Audit Packet — ZipZign signed MA 91 PDF not included**: Status comparison is now case-insensitive (`ma91_status.lower() == "signed"`) to handle both `"signed"` and `"Signed"` from the webhook. The `%PDF` header check now scans the first 10 bytes (`b"%PDF" in resp.content[:10]`) to tolerate any leading BOM or whitespace.

---

## [1.18.0] — 2026-06-04

### Added
- **CMS 1500 — Box 3 & Box 11a sex radio buttons now render correctly**: Rewrote `_set_radio` to walk `writer.pages[0]/Annots` directly instead of the AcroForm `/Fields` tree. After `writer.append()`, the AcroForm field-tree objects are copies that are disconnected from the widget annotations the PDF viewer actually renders. Walking the page annotations directly sets `/AS` on the objects that matter. The AcroForm `/V` is still updated for form-aware readers. Fixes persistent "sex not selected" issue on both Box 3 and Box 11a.
- **Audit Packet — ZipZign signed MA 91 PDF appended**: When a telehealth visit has a ZipZign e-signature with status `signed`, the actual signed PDF is fetched from the ZipZign API and inserted into the audit packet after the MA 91 certification section. Auditors receive the full executed document, not just the request ID.
- **Client profile — Medicaid card scan indicator**: When a patient's Medicaid card has been previously scanned, a small "Card scanned" badge with a camera icon now appears next to the MCO line in the client profile header, so providers can confirm at a glance that the card is on file.

---

## [1.17.3] — 2026-06-04

### Fixed
- **Audit Packet — Provider Legal Name still shows "Admin"**: Changed `audit_packet_service` to prefer `billing_provider_name` over `full_name` when populating the provider name in the packet. The `billing_provider_name` field (set in provider Settings) is the formal legal name; `full_name` is a login display name and may be "Admin" for admin accounts.
- **CMS 1500 — Box 11a (Insured Sex) still not selected**: Corrected the `ins_sex` AcroForm radio on-state values. A prior fix incorrectly changed them from `/FEMALE`/`/MALE` to `/F`/`/M`. Inspection of the actual PDF AcroForm confirmed: `sex` (Box 3) uses `/F`/`/M`, but `ins_sex` (Box 11a) uses `/FEMALE`/`/MALE`. Reverted to the correct values.

---

## [1.17.2] — 2026-06-04

### Fixed
- **Audit Packet — "Signed At" blank in Section 3**: `ma91_signed_at` was placed in `patient_data` by the endpoint but `audit_packet_service` was reading it from `visit_data`. Fixed by reading from the correct dict (`patient_data`). Same fix applied to `ma91_signature_bytes`.
- **Audit Packet — Provider Legal Name shows "Admin"**: The `download_audit_packet` endpoint was fetching provider credentials using `current_user.id` (the requesting user). When an admin downloads the packet, "Admin" appeared as the provider name. Fixed to use `patient.provider_id` so the patient's actual assigned provider is always shown.
- **CMS 1500 — Box 11a (Insured Sex) not selected**: `_set_radio` was called with `/FEMALE`/`/MALE` for the `ins_sex` field, but the AcroForm states use `/F`/`/M` (same as Box 3's `sex` field). Fixed to use `/F`/`/M`.
- **Audit Packet — CMS 1500 page 2 appearing merged**: `audit_packet_service` was appending all pages of the CMS 1500 PDF (front + back/instructions). Only the front (page 0) is now appended.
- **Audit Packet — No Medicaid card note when none scanned**: When a patient has no Medicaid card image on file, Section 1 showed nothing. Now shows "No Medicaid card scan on file for this patient."

---

## [1.17.1] — 2026-06-04

### Fixed
- **Audit Packet button placement**: The "📋 Download Audit Packet" button was inside the CMS 1500 preview modal, which is not shown once a claim has been submitted. Moved it to the claim status panel (alongside "Refresh status" / "Update status") so it is always accessible whenever a claim record exists.

---

## [1.17.0] — 2026-06-04

### Added
- **Medicaid Audit Packet PDF**: A new "📋 Audit Packet ↓" button appears in the CMS 1500 modal when a claim exists. Clicking it downloads a comprehensive PDF audit packet containing: Cover/Claim Summary, Member Information & Eligibility Verification (with Medicaid card image), Service Documentation (SOAP notes, visit times, location), MA 91 Patient Certification (with signature image), Provider Credentials (CAQH/PROMISe™/PCB/liability/MCO contracts with expiry calculations), and Billing Record — with the CMS 1500 appended as final pages. Audit log action `GENERATE_AUDIT_PACKET` recorded on every generation.

---

## [1.16.2] — 2026-06-04

### Fixed
- **App crash at startup**: `npi.py` imported `CurrentUser` from `app.schemas.auth` where it is not defined (correct source is `app.dependencies`). This `ImportError` prevented uvicorn from starting, causing every Railway health check to fail since the 1.16.0 deployment.

---

## [1.16.1] — 2026-06-03

### Fixed
- **Deployment startup failure**: Alembic migrations 0030, 0031, and 0032 used `op.add_column` which raises an error if the column already exists (e.g. after a manual Supabase SQL run). Replaced with `ALTER TABLE ... ADD COLUMN IF NOT EXISTS` so migrations are idempotent and the service starts correctly regardless of prior schema state.

---

## [1.16.0] — 2026-06-03

### Added
- **PCB Perinatal Certification alert**: providers can record their last PCB certification date in Settings (2-year/730-day cycle). Dashboard shows amber banner when ≤60 days remain, red when overdue. Automated email reminders at 60, 30, 14, 7, 0, and daily for 7 days overdue (scheduler job at 07:55 UTC). Alembic migration 0030 adds `pcb_last_certified_on` to `users`.
- **Liability Insurance expiry alert**: providers record their insurance expiry date directly in Settings. Dashboard shows amber banner when ≤30 days remain, red when expired. Automated email reminders at 30, 14, 7, 0, and daily for 7 days after expiry (scheduler job at 08:00 UTC). Alembic migration 0031 adds `liability_insurance_expires_on` to `users`.
- **MA 589 in-app flag and email reminder**: per-patient `ma589_signed_date` field (migration 0032, `patients` table). When a patient has a Prenatal 1 visit started but no MA 589 signed date, an amber "MA 589 not signed" badge appears on the client overview page. The scheduler (08:05 UTC) emails the provider for each patient in this state daily.

### Changed
- **MA 89 → MA 589**: renamed throughout — OCR prompt key (`ma_89` → `ma_589`), visit form section label, scan button label, and all documentation references updated to the correct Pennsylvania form number.

---

## [1.15.1] — 2026-06-03

### Fixed
- **TOC anchor links in User Manual and Admin Guide**: clicking a table-of-contents entry did nothing because `marked` v10+ no longer emits `id` attributes on headings by default. The rendered HTML is now post-processed to inject GitHub-style slug IDs (e.g. "Billing & Escrow" → `id="billing--escrow"`), so every TOC bookmark scrolls to the correct heading.

---

## [1.15.0] — 2026-06-03

### Added
- **NPPES NPI lookup on client profile**: a "Verify NPI" button now appears below the Referring Provider NPI field in the client edit form. A successful lookup auto-fills the Referring Provider Name field (CMS 1500 Box 17) from NPPES — no manual name entry needed.

---

## [1.14.1] — 2026-06-03

### Fixed
- **NPI lookup CORS error**: direct browser requests to `npiregistry.cms.hhs.gov` were blocked by CORS. Moved the lookup to a backend proxy (`GET /api/v1/npi/lookup?number=`) that calls NPPES server-side via httpx and returns the parsed name and taxonomy.

---

## [1.14.0] — 2026-06-03

### Added
- **NPPES NPI lookup**: a "Verify NPI" button now appears below the NPI field on the Settings page and below the Referring Provider NPI field on the visit claim form. Clicking it queries the public NPPES Read API and displays the provider's registered name and primary taxonomy as confirmation. On the visit form, a successful lookup also auto-saves the referring doctor's name to the patient record, populating CMS 1500 Box 17 without manual entry.

---

## [1.13.1] — 2026-06-03

### Fixed
- **"Failed to load clients" on page load**: eliminated a race condition where page-level `useEffect` hooks fired before the auth refresh completed, causing `getAccessToken()` to return `null` and all API calls to 401. The app layout now waits for the auth store's `isLoading` flag to clear before rendering child pages, ensuring every page receives a valid token on first render.

---

## [1.13.0] — 2026-06-03

### Added
- **In-app User Manual and Admin Guide**: a **Help** section now appears at the bottom of the sidebar for all users. Providers see a **User Manual** link; admins also see an **Admin Guide** link. Both open as styled, scrollable pages inside the app. The admin-guide page redirects non-admin users to the dashboard. Markdown files are served from `public/docs/` and rendered with `marked` + Tailwind Typography.

---

## [1.12.4] — 2026-06-03

### Fixed
- **Admin welcome email incorrectly included $99 deposit link**: the `send-welcome-email` endpoint created a Stripe Checkout link for all users regardless of role. Added a `provider.role == "provider"` guard so admin accounts never receive a deposit link when their welcome email is resent.

---

## [1.12.3] — 2026-06-03

### Fixed
- **Railway healthcheck failure (idempotent migrations)**: migrations 0026–0028 used `op.add_column()` which raises "column already exists" when those columns were pre-created via manual Supabase SQL, causing `alembic upgrade head` to exit non-zero and uvicorn to never start. All three migrations now use raw `ALTER TABLE … ADD COLUMN IF NOT EXISTS` so they succeed regardless of current DB state. Added migration 0029 to formalise the `welcome_email_sent_at` column in the Alembic chain (column already exists in DB from prior manual SQL).

---

## [1.12.2] — 2026-06-03

### Fixed
- **"Error undefined" on Send Welcome Email**: when Resend reported a delivery failure the backend threw an unhandled exception that returned a non-JSON response, causing the frontend toast to show "Error: undefined". The email-send call in the `send-welcome-email` endpoint is now wrapped in a try/except that returns HTTP 502 with a readable detail message. The `welcome_email_sent_at` timestamp update is wrapped in its own try/except so a DB commit failure never breaks the endpoint. The frontend error handler now falls back to a static string when `detail` is absent from the response, preventing the "undefined" display.

---

## [1.12.1] — 2026-06-03

### Added
- **Last Emailed column in admin Users table**: a new **Last Emailed** column shows the date a welcome email was most recently sent to each user, or "—" if no email has ever been sent (e.g. accounts created via **Create Account Only**). The timestamp is set automatically when **Create & Send Email** or **Send Welcome Email** is used. New DB column `users.welcome_email_sent_at` (added via migration 0029 SQL).

---

## [1.12.0] — 2026-06-03

### Added
- **Send Welcome Email for any first-time user**: the **Send Welcome Email** button in the admin Users table now appears for any user — provider or admin — whose `last_sign_in_at` is null (i.e. they have never logged in). Previously it only appeared for providers without a paid deposit. Admin welcome emails continue to use role-appropriate copy (no "provider account" language). New DB column `users.last_sign_in_at` (migration 0028) is set automatically on every successful login.

---

## [1.11.1] — 2026-06-03

### Fixed
- **PROMISe™ portal URL**: corrected link from `promise.dpw.state.pa.us` (old domain) to `promise.dhs.pa.gov` in the Settings page, dashboard banner, reminder email CTA button, and MANUAL.md.

---

## [1.11.0] — 2026-06-03

### Added
- **PROMISe™ 5-year re-enrollment reminder**: providers can record their last PA DHS PROMISe™ enrollment date in Settings. A live expiry preview shows the next due date in green (>90 days), amber (1–90 days), or red (overdue). The dashboard shows an amber or red banner when re-enrollment is due within 90 days or overdue. A daily APScheduler job (07:45 UTC) sends automated email reminders at 365, 180, 90, 30, 14, 7, and 0 days before expiry and daily for the first 7 days overdue. New DB column `users.promise_last_enrolled_on` (migration 0027); `GET` and `PATCH /api/v1/auth/me/provider-settings` now include `promise_last_enrolled_on` and `promise_days_remaining`.

---

## [1.10.0] — 2026-06-03

### Added
- **CAQH 90-day attestation reminder**: providers can record their last CAQH ProView attestation date in Settings. A live expiry preview shows the next due date in green (>14 days), amber (1–14 days), or red (overdue). The dashboard shows an amber or red banner when attestation is due within 14 days or overdue. A daily APScheduler job (07:30 UTC) sends automated email reminders at 30, 14, 7, and 0 days before expiry and daily for the first 7 days overdue. New DB column `users.caqh_last_attested_on` (migration 0026); `GET` and `PATCH /api/v1/auth/me/provider-settings` now include `caqh_last_attested_on` and `caqh_days_remaining`.

---

## [1.9.0] — 2026-06-03

### Added
- **Audit log filters**: four filter controls on the Audit Logs page — action type (exact match), user email (partial match), from date, and to date. Logs are no longer auto-loaded on mount; the admin applies filters first. Shows entry count and a "limit reached" notice at 200 entries. Backend adds `action`, `user_email`, `start_date`, `end_date` query params to `GET /admin/audit-logs`; email filter uses case-insensitive partial match via `ilike`; date range is inclusive on both ends.

---

## [1.8.1] — 2026-06-03

### Added
- **MANUAL.md**: provider-facing user manual covering all features through v1.8.0 — getting started, managing clients, documenting visits, MA 91 signatures, claims & billing, reports dashboard, settings, and reference tables for billing codes, MCO submission channels, and PA HealthChoices zones
- **ADMIN_GUIDE.md**: admin-only guide covering account management, billing/escrow, admin-only settings (ZipZign API key), audit logs, and a full reference table of audit action types
- **Auto-update hook**: PostToolUse reminder now includes instructions (3) to update MANUAL.md and ADMIN_GUIDE.md when new provider-facing or admin-facing features are shipped

### Fixed
- **Audit log blank page**: the audit log page now shows an error message if the API call fails (previously failed silently, showing an empty table with no explanation) and a "No entries yet" message when the log is genuinely empty
- **INET column rejecting non-IP strings**: `audit_logs.ip_address` changed from PostgreSQL INET to TEXT (migration 0025); the `get_client_ip` fallback no longer returns the string `"unknown"` (returns NULL instead), and the daily remittance sync no longer passes `"scheduler"` as an IP address — both would have caused silent insert failures on any request where the real client IP was unavailable

---

## [1.8.0] — 2026-06-02

### Added
- **Central EOB scanner on Reports page**: providers can scan a full paper remittance once from `/reports` and see all extracted claim lines matched against their entire client roster; highlighted rows link to the matched client, with "Apply ↓" buttons to update claim status in bulk without visiting each client individually
- **Provider-level claims endpoint**: `GET /api/v1/claims` returns all claims for the authenticated provider (no patient-id filter), used by the central EOB scanner to cross-reference service dates against existing claim records

---

## [1.7.0] — 2026-06-02

### Changed
- **Multi-claim EOB scan**: the `remittance_eob` OCR prompt now extracts every claim line on a remittance page as an array (patient name, service date, procedure code, billed/paid amounts, status, denial reason, plus check number and payment date at the header level) — previously only one claim per scan
- **EOB review panel**: instead of auto-applying the single extracted claim, the visit form now shows a review table listing all N extracted claims; rows matching the current patient are highlighted and can be applied individually; rows for other patients show an "other patient" label with a note to navigate to their visit page
- **Auto-apply**: when exactly one EOB row matches the current patient by name, it is still applied automatically (preserving the fast path for single-patient EOBs)
- **Backward compat**: if the OCR response is in the old single-claim format, it is applied directly with no review step

---

## [1.6.0] — 2026-06-02

### Added
- **Daily Availity remittance sync**: APScheduler job runs at 07:00 UTC (≈ 02:00 ET) daily, fetches 30-day rolling remittances for all providers with Availity credentials, parses claim payment lines, and updates matched claim records with paid amount, normalized status, and denial reason codes
- **Manual EOB scan**: providers can photograph paper remittances from manual MCOs (UPMC, HPP, FFS); Claude OCR extracts status, paid amount, and denial reason, auto-updating the manual claim record
- **Denial reason visibility**: denial reason (e.g. "CO-45: Charge exceeds fee schedule") now displays in the claim status panel for both Availity and manual claims
- **Internal trigger endpoint**: `POST /internal/trigger-remittance-sync` with `X-Internal-Secret` header for ops/testing
- **`remittance_eob` OCR page type**: new OCR prompt for scanning insurance EOBs and remittance advice documents

### Changed
- `ManualClaimUpsert` accepts optional `denial_reason` field for paper EOB updates

### Migration
- **0024**: adds `denial_reason TEXT NULL` and `remittance_id UUID NULL FK` to `claims`

---

## [1.5.2] — 2026-06-02

### Added
- **Reports card on dashboard**: dashboard now shows a "Reports" card alongside "Clients", linking to `/reports` with a short description

---

## [1.5.1] — 2026-06-02

### Fixed
- **Manual claim billed amount**: when a provider logs a manual claim status (UPMC For You, Health Partners Plans, etc.), `billed_amount` is now automatically derived from the visit type's billing rate (`$100` prenatal/postnatal, `$1,000` labor, `$175` crisis/loss) instead of being left `null`; existing manual claims with a `null` billed amount are also backfilled on the next status update

---

## [1.5.0] — 2026-06-02

### Added
- **Provider Stats & Reports dashboard** (`/reports`): new page showing total active clients, visits completed vs. documented, claim pipeline tiles (Submitted/Processing/Paid/Denied with counts and amounts), revenue summary with collection rate, and a per-MCO breakdown table
- **`GET /api/v1/stats/summary`**: server-side aggregation endpoint — no PHI returned; counts are derived from `patients`, `visits`, and `claims` tables in a single set of SQL queries
- **MCO breakdown table**: merges claim data with `mco_contracts` from provider settings; contracted MCOs always appear (even with zero claims) with a green ✓ badge and contract date; uncontracted MCOs that appear in claims data are also shown without the badge
- **Reports nav link**: "Reports" added to the provider sidebar between Clients and Settings

---

## [1.4.0] — 2026-06-02

### Added
- **ACCESS card fallback scan**: when scanning an MCO card that doesn't include the Medicaid recipient ID, an amber prompt appears directing the provider to scan the client's Pennsylvania ACCESS card; scanning the ACCESS card populates the Medicaid ID field and dismisses the prompt — applies to both the new-client form and the edit-profile form
- **ACCESS card OCR prompt**: new `access_card` page type extracts `medicaid_id` and `name` from the PA DHS EBT-style ACCESS card; accepted by the `/ocr/handbook` endpoint
- **Medicaid ID in edit-profile scan**: the edit-profile MCO card scan handler now also captures `medicaid_id` when present (previously ignored), and includes it in the PATCH body

---

## [1.3.0] — 2026-06-02

### Added
- **Claim status visibility — color-coded badges on visit form**: existing Availity claims now show a colored pill badge (amber=Submitted, blue=Processing, green=Paid, red=Denied) with claim ID, paid amount when present, and submission/last-checked dates; replaces the plain green box
- **Manual claim status logging**: for manual MCOs (UPMC For You, Health Partners Plans, Highmark Wholecare, FFS), a "Log claim status" form on the visit page lets providers record Submitted / Paid / Denied with date and optional paid amount; saving is idempotent (update, not duplicate)
- **Claim status dots on client overview cards**: visit cards in the client overview show a small colored dot when a claim exists for that visit slot (green=paid, amber=submitted, blue=processing, red=denied); no dot means no claim yet
- **Migration 0023**: adds `visit_type VARCHAR(30)` and `is_manual BOOLEAN` columns to the `claims` table; `visit_type` links each claim back to its visit slot for accurate per-visit display

### Fixed
- **Claim matched by visit_type**: the visit form now filters claims by `visit_type` instead of taking the first claim returned; providers with multiple patients or visits no longer see the wrong claim status

---

## [1.2.3] — 2026-06-02

### Added
- **Show/hide toggle on login password field**: eye icon button inside the password input reveals or masks the entered password

---

## [1.2.2] — 2026-06-02

### Fixed
- **CMS 1500 Box 11c blank for FFS patients**: FFS (Fee-for-Service) has no MCO plan name; field now left blank instead of showing "Medicaid"

### Added
- **Keystone First in MCO Contracts section**: providers can now record a Keystone First contract separately from AmeriHealth Caritas (they have different payer IDs: 23284 vs 22248)

---

## [1.2.1] — 2026-06-02

### Fixed
- **Highmark Wholecare claim channel corrected to `manual`**: was incorrectly routed through Availity REST API; Highmark Wholecare uses NaviNet for claims, not Availity
- **UHC Community Plan channel corrected to `availity`**: dedicated `uhc_client.py` with PKCE OAuth2 removed; UHC Community Plan accepts Availity EDI clearinghouse (payer ID `04567`)
- **Keystone First payer ID `23284` added**: was entirely absent from `MCO_PAYER_IDS`, breaking eligibility checks and claim submission for all Keystone First patients
- **UHC Community Plan payer ID corrected to `04567`**: was `87726` (commercial UHC only); `04567` is the correct Medicaid Community Plan EDI payer ID
- **Geisinger Health Plan payer ID corrected to `75273`**: was unverified alphabetic code `GEISP`
- **Highmark Wholecare payer ID corrected to `25169`**: was unverified alphabetic code `HMKWC`
- **UPMC For You and Health Partners Plans removed from `MCO_PAYER_IDS`**: these MCOs are `manual` channel — no Availity payer ID needed or valid
- **UPMC For You portal URL corrected** to `https://www.upmchealthplan.com/providers/online`
- **Health Partners Plans portal URL corrected** to `https://www.healthpartnersplans.com/home/providers/claims-and-billing/claim-submissions/` (old URL was a dead domain)
- **Highmark Wholecare portal entry added** to `MCO_PORTAL_LINKS` (needed now that channel is `manual`)
- **OCR Medicaid card scan**: Keystone First is now recognized as a separate MCO from AmeriHealth Caritas; removed the alias that incorrectly collapsed "Keystone First" → "AmeriHealth Caritas"
- **Settings page UHC credentials section removed**: UHC no longer requires separate API credentials; section was presenting providers with unnecessary configuration

---

## [1.2.0] — 2026-06-02

### Added
- **MCO Contracts section on Settings page**: providers can now check off each PA Medicaid MCO they are contracted with and optionally record the contract effective date; data stored as a JSON array in a new `mco_contracts_json` column on `users` (migration 0022); section appears in the Settings form between PA HealthChoices Zone and Availity Credentials

---

## [1.1.0] — 2026-06-02

### Fixed
- **CMS 1500 all radio buttons (Box 11a sex, Box 1 Medicaid, Box 3 sex, Box 27 assignment) blank when any signature overlay was applied**: `_overlay_signature()` was constructing a new `PdfWriter()` and adding only the page via `add_page()`, which discards the AcroForm document catalog stored in the PDF `/Root` object; radio buttons rely on `/AS` appearance state referencing `/AP/N/<state>` entries that require the AcroForm in the catalog — without it, all radio button widget appearances are absent; text fields were unaffected because `update_page_form_field_values` bakes their appearance directly into each widget's `/AP/N` stream; fixed by using `writer.append(base_reader)` (preserves the full document catalog) followed by `writer.pages[0].merge_page(overlay_page)` (merges only the overlay content stream) — identical final visual result, catalog intact
- **CMS 1500 Box 33 billing provider name configurable in Settings**: added `billing_provider_name` field (migration 0021) so the exact name as registered in PROMISe can be stored separately from the account full name; Box 33 (`doc_name`) uses this field with a fallback to `full_name`; Settings page "Billing provider information" section has a new input with help text "Must match exactly as registered in the PROMISe provider portal"
- **CMS 1500 Box 11c insurance plan name not appearing in PDF**: code was writing to `insurance_name` (a field near the top of the form, y≈753pt) instead of `ins_plan_name` (the actual Box 11c field, y≈482pt); also map MCO value "FFS" to "Medicaid" since Fee-for-Service patients are covered by PA Medicaid directly with no MCO intermediary
- **CMS 1500 Box 26 now carries internal visit identifier**: changed from last-8-chars of Medicaid ID to first 8 hex characters of the visit UUID (e.g. `A1B2C3D4`); the MCO echoes this field back on the 835 remittance so claims can be matched to specific visits in the database; falls back to last 8 of Medicaid ID when no visit record exists
- **CMS 1500 claim preview blocked on iOS ("This content is blocked")**: iOS Safari does not render PDFs inside `<iframe>` elements — the browser shows a blocked-content error; on mobile (`< md` breakpoint) the iframe is now hidden and replaced with an "Open PDF ↗" link that opens the blob URL in a new tab where iOS handles it natively
- **CMS 1500 Box 24F and Box 28 charge amounts format corrected**: the form has a pre-printed decimal separator so the value must be entered in cents (e.g. $100.00 → "10000", $1000.00 → "100000"); was incorrectly entering integer dollars ("100") then "100.00" before that
- **CMS 1500 Box 11a and Box 3 sex blank for pre-migration patients**: `patient_data.get("gender", "F")` returns `None` when the key exists with a null value — patients created before migration 0015 may have `NULL` gender since `server_default` only applies to new rows; changed to `patient_data.get("gender") or "F"` so `None` and empty string both fall back to Female
- **CMS 1500 Box 12 date mismatched Box 31**: `pt_date` was populated from the MA 91 signing timestamp while `physician_date` (Box 31) uses the service/visit date; since both boxes now carry the provider signature they should show the same date — `pt_date` now uses the service date
- **CMS 1500 signature boxes reassigned**: Box 12 and Box 31 now both carry the provider signature image; Box 13 carries the client MA 91 signature image; updated text-field clearing logic to match (`pt_signature` clears when provider image present, `ins_signature` clears when MA 91 image present); Box 13 overlay uses AcroForm field rect coordinates x=412, y=410, w=173, h=25
- **CMS 1500 signature images placed outside Box 12 and Box 31**: `_overlay_signature()` was called with hardcoded coordinates (x=27, y=257 and x=27, y=182) that placed both images in the middle of the form body; corrected to the exact AcroForm field rect positions extracted from the blank PDF — Box 12 `pt_signature` at x=56, y=410 (w=180, h=25 pts) and Box 31 `physician_signature` at x=20, y=50 (w=156, h=25 pts)
- **CMS 1500 signature images never appearing**: three bugs combined to prevent actual signatures from rendering — (1) `reportlab` was missing from `requirements.txt`, causing `_overlay_signature()` to silently catch the `ImportError` and return the unchanged PDF on every call; (2) AcroForm text fields (`pt_signature`, `physician_signature`) render as PDF annotations on top of the page content stream, hiding the image overlay beneath them — fixed by clearing those fields to `""` when real signature bytes are available so the widget renders blank and the underlying image shows through; (3) overlay height was 18 pts (≈¼ inch) — too small for a readable signature, increased to 30 pts with width widened to 200 pts; also added `log.warning()` to `_overlay_signature` so future failures are visible in Railway logs instead of swallowed silently

### Added
- **Policy group number extracted from Medicaid card scan**: the `medicaid_card` OCR prompt now extracts `policy_group` (group/plan number printed on the card); stored in a new `policy_group VARCHAR NULL` column on `patients` (migration 0020); CMS 1500 Box 11 (Insured's Policy/Group Number) uses the extracted group number when available and falls back to the Medicaid ID when the card has no separate group field; `policy_group` is surfaced in `PatientCreate`, `PatientUpdate`, and `PatientRead` schemas and handled in the new-client scan, edit-profile scan, and PATCH body on both frontend pages; client profile header displays "Policy / Group: …" when set; edit form includes a labeled text input so providers can view and correct the value
- **USPS ZIP+4 lookup as authoritative fallback**: new `usps_service.py` calls the USPS v3 REST API (`apis.usps.com/addresses/v3/address`) using OAuth2 client credentials; `_enrich_zip4()` in `claims.py` tries Radar first and falls back to USPS when Radar has no ZIP+4 for an address; OAuth token is cached in-process for up to 8 hours; requires `USPS_CLIENT_ID` and `USPS_CLIENT_SECRET` Railway variables (Consumer Key / Secret from an app created at developers.usps.com)
- **`GET /api/v1/addresses/zip4` endpoint**: authenticated endpoint that accepts an `address` query parameter and returns `{"address": "<enriched>"}` with ZIP+4 appended when available; uses the same Radar → USPS pipeline as PDF generation; used by the address autocomplete for real-time enrichment after suggestion selection
- **Address autocomplete enriches via backend ZIP+4 endpoint**: after the user selects a suggestion, `AddressAutocomplete.tsx` calls the new backend endpoint (server-side Radar secret key + USPS fallback) instead of the previous frontend-only Radar forward geocode; coordinates are unchanged, only the ZIP+4 suffix is added; requires no additional frontend environment variables

### Fixed
- **CMS 1500 Box 24J NPI in wrong sub-row**: the rendering provider NPI was written to `local1a` (the upper shaded qualifier sub-row) instead of `local1` (the lower main data sub-row where the actual NPI number belongs); also added qualifier `"1"` (NPI type) to `local1a` per CMS 1500 instructions
- **`_enrich_zip4` no-ZIP+4 case now logs INFO**: when Radar returns 200 but has no ZIP+4 for the address, an INFO log now explains the address must be updated manually with the full 9-digit ZIP; previously the fallback was silent
- **CMS 1500 Box 5 ZIP truncated to 5 digits**: `_parse_address()` had `[:5]` on all three ZIP extraction branches, stripping the `+4` extension from nine-digit ZIP codes; removed the truncation so addresses stored with ZIP+4 now flow through to Box 5 intact
- **ZIP+4 never obtained from Radar.io**: Radar's autocomplete endpoint returns only 5-digit ZIP in suggestions; after the user selects a suggestion `AddressAutocomplete` now calls `geocodeAddress` (Radar forward geocode, rooftop-level) in the background and updates the stored address label with the ZIP+4 value when available; `geocodeAddress` also returns a `label` field so the same enrichment applies at form-submit time for manually typed addresses
- **CMS 1500 Box 5/33 still showing 5-digit ZIP for existing patients**: frontend enrichment only applies to newly entered addresses; added server-side `_enrich_zip4()` in `download_cms1500` that calls Radar forward geocode (backend `RADAR_API_KEY`) immediately before `generate_pdf()` so both patient address (Box 5) and provider address (Box 33) receive ZIP+4 on every PDF regardless of what is stored in the database; falls back silently when key is absent
- **Radar ZIP+4 enrichment silently failing with 403**: `_enrich_zip4()` was catching all exceptions without logging so a 403 "Host not in allowlist" error from Radar (caused by using the publishable key instead of the secret key) appeared as a no-op; added explicit HTTP status check with a `log.warning()` that explains the key type requirement (`prj_live_sk_…` secret key required, not the publishable key); also switched to using Radar's `formattedAddress` field directly rather than rebuilding the string from components
- **CMS 1500 Box 11 always blank**: `ins_policy` (Insured's Policy/Group Number) was never included in the text fields dict; for PA Medicaid the Medicaid ID serves as the policy number and is now written to Box 11 on every generated PDF; Box 11a DOB/sex fields were already correct when patient DOB is stored

### Added
- **CMS 1500 multi-box update**: fills significantly more boxes on the generated PDF — Box 7 (insured address mirrors patient), Box 11a (insured DOB/sex mirrors patient), Box 11c (MCO name), Box 11d (other insurance YES/NO radio), Box 12 (MA 91 patient signature image + date), Box 13 ("Signature on File"), Box 17 (referring provider name — was previously empty), Box 17b (referring provider NPI — was swapped with Box 17), Box 25 (provider SSN with SSN radio checked; stored encrypted, never returned in API), Box 26 (last 8 of Medicaid ID as patient account number), Box 31 (provider signature image overlaid via reportlab+PIL), Box 32 (alternate location from visit if set), Box 33 phone split into area code and number; signature images for Box 12 (MA 91 canvas) and Box 31 (provider signature) are fetched from Supabase Storage and embedded as overlay layers on the AcroForm PDF
- **Referring provider name field on patient profile**: `referring_provider_name` column (migration 0019, VARCHAR 100) added to `patients`; editable in new client form and edit profile form; displayed in the client profile header; passed to CMS 1500 Box 17
- **Other insurance flag on patient profile**: `has_other_insurance` boolean column (migration 0019, default false) added to `patients`; toggle checkbox in new client form and edit profile form; controls Box 11d YES/NO radio in the CMS 1500 PDF
- **Provider SSN (Box 25)**: `provider_ssn_encrypted` column (migration 0019) added to `users`; entered as a password field in Settings "Billing Credentials" section; stored using Fernet encryption, never returned after save; a "●●●●●●●●● saved" placeholder and green badge confirm when set; passed to Box 25 of the CMS 1500 PDF
- **Provider signature (Box 31)**: `provider_signature_path` column (migration 0019) added to `users`; drawn on a 400×120 px `SignaturePad` canvas in Settings; saved via `POST /api/v1/auth/me/provider-signature` which uploads PNG to Supabase Storage and persists the path; fetched and overlaid on CMS 1500 Box 31 at PDF generation time
- **MA 89 OCR scan on prenatal_1 visit**: when `visitType === 'prenatal_1'` an indigo-highlighted "MA 89 — Physician Certification Form" scan section appears above the SOAP section; Claude Haiku extracts `referring_provider_name` and `referring_provider_npi` and immediately PATCHes the patient record via `handleMa89Scanned`; a confirmation line shows the saved doctor name and NPI; the `ma_89` page type added to `ocr_service.py` prompts and the OCR endpoint validation
- **CMS 1500 preview modal expanded**: the preview table now shows Boxes 7, 11a, 11c, 11d, 12, 13, 17, 17b, 25, 26, 31, 32 with live data, green/amber status indicators for provider SSN and signature, and a red warning when Box 17b (referring NPI) is missing

### Changed
- **Address autocomplete switched from Photon to Radar.io (with Photon fallback)**: `geocodeAddress()` and `suggestAddresses()` in `geo.ts` now use Radar.io when `NEXT_PUBLIC_RADAR_API_KEY` is set (100k free requests/month, structured `stateCode` field, no state-name lookup table needed); when the key is absent both functions automatically fall back to Photon (komoot.io, no key required) so autocomplete works in all environments out of the box; CSP `connect-src` allows both `api.radar.io` and `photon.komoot.io`; `NEXT_PUBLIC_RADAR_API_KEY` added to `.env.example`

### Fixed
- **CMS 1500 Box 1 — Medicaid checkbox never checked**: `_set_radio()` was iterating over page `/Annots` looking for the radio-group parent by `/T` field name, but in this PDF's AcroForm the parent (carrying `/T`) lives in the `/AcroForm/Fields` array while the page annotations are the child widgets (which have no `/T`); the loop always found nothing; rewrote to walk the AcroForm fields tree directly and removed the unused `page_idx` parameter; all four radio groups (`insurance_type`, `sex`, `rel_to_ins`, `assignment`) now set correctly
- **CMS 1500 Box 5 — city/state/zip not separated**: `_parse_address()` handled "Street, City, ST ZIP" but failed when city and state had no comma between them (e.g. "Philadelphia PA 19103" as a single comma-part); added a "City ST ZIP" combined-pattern match before the existing "ST ZIP" check so city is extracted into `pt_city` regardless of whether the stored address includes a comma before the state abbreviation
- **Address autocomplete silently broken after Radar.io switch**: `suggestAddresses` and `geocodeAddress` returned immediately when `NEXT_PUBLIC_RADAR_API_KEY` was not set, leaving the dropdown blank on Settings and client profile pages; fixed by falling back to Photon when no Radar key is configured
- **Provider address field cut off in Settings**: `AddressAutocomplete` in the "Billing provider information" section was missing the `inputClassName` prop, so the input rendered unstyled and too narrow; added `w-full` class so the address field spans the full column width

### Fixed
- **Address autocomplete dropdown not appearing**: CSP `connect-src` still listed `nominatim.openstreetmap.org` after switching to Photon, causing the browser to silently block every autocomplete fetch; replaced with `photon.komoot.io` in `next.config.js`

### Added
- **Provider billing address and phone in Settings**: providers can now enter their practice address (with autocomplete, green geocoded-pin indicator) and phone number in Provider Settings; these fields are stored per-user in new `provider_address` and `provider_phone` columns (migration 0018); the address auto-populates CMS 1500 Box 33 (billing provider street/city/state/ZIP) and the phone populates the Box 33 phone field, replacing the previous placeholder "NPI: xxx Taxonomy: xxx" text in that field

### Fixed
- **CMS 1500 Box 33 always blank**: billing provider address and phone were never passed to the PDF generator; Box 33 `doc_street` was hardcoded to empty string and `doc_location` was overloaded with NPI/taxonomy text; now uses provider's stored address (parsed via the existing `_parse_address()` helper) and phone number
- **Autocomplete suggestions missing city**: `suggestAddresses()` in `geo.ts` now filters out Nominatim results that have no `city`, `town`, `village`, `hamlet`, or `municipality` component, guaranteeing every suggestion shown to the user produces a complete "Street, City, ST ZIP" label that `_parse_address()` can parse into a valid CMS 1500 city field

### Fixed
- **MCO portal URLs corrected to official submission sites**: UPMC For You now links to `provider.upmc.com`, Health Partners Plans to `hppserve.com`, and FFS to `promise.dhs.pa.gov/portal/provider` (was previously linking to generic provider-info pages rather than the actual claim submission portals)

### Added
- **MCO-Aware Claim Submission Routing**: claim submission now branches by MCO instead of routing everything through Availity; `MCO_SUBMISSION_CHANNEL` in `billing_constants.py` maps each of the 8 PA MCOs to one of three channels — `availity` (AmeriHealth Caritas, Keystone First, Geisinger, Highmark Wholecare, Aetna Better Health), `uhc` (UnitedHealthcare Community Plan — direct OAuth2 PKCE REST API), or `manual` (UPMC For You, Health Partners Plans, FFS — clearinghouse-only); the claims service raises a descriptive error for manual MCOs so providers know to download the CMS 1500 and use the payer portal; for UHC a new `UHCClient` class mirrors `AvailityClient` with OAuth2 PKCE (S256) token caching; `check_claim_status` also routes by channel; migration 0017 adds `uhc_client_id_encrypted` and `uhc_client_secret_encrypted` to the `users` table; Settings page adds a UHC API Credentials section with Client ID / Client Secret inputs and a "Connected ✓" badge; the visit form claim section shows the correct UI per channel: manual MCOs render a "Preview & Download CMS 1500" button plus a portal link (UPMC, HPP, FFS) instead of a submit button; UHC and Availity MCOs show "Submit to UnitedHealthcare" or "Submit to Availity" respectively in the modal; a warning is shown when UHC is the channel but credentials are not yet configured

- **CMS 1500 Block 17b — Referring Provider NPI**: `referring_provider_npi` column added to `patients` table (migration 0016, max 10 chars); same referring doctor applies to all visits for a given patient so it is stored per-patient and reused across all claims; the visit form claim section shows an inline NPI input that auto-saves to the patient record on blur and is pre-populated on every subsequent visit; a warning badge shows when the field is empty since missing Block 17b causes claim rejection; the client profile edit form includes the field as well so it can be corrected outside the visit form; the field is passed through the CMS 1500 PDF generator as `ref_physician` (AcroForm field name, Block 17b) and shown in the preview modal table
- **CMS 1500 Block 23 — Prior Authorization Number**: `prior_auth_number` column added to `visits` table (migration 0016); Geisinger Health Plan requires a prior auth number for reimbursement; the visit form claim section shows a Block 23 input that saves with each visit; the field is passed through the CMS 1500 PDF generator as `prior_auth` (Block 23) and shown in the preview modal table; the Geisinger prior auth input renders with an amber border when the MCO is Geisinger and the field is empty
- **MCO-specific billing warnings in claim section**: a contextual blue info panel appears in the claim section for UPMC For You (30-minute minimum reminder), AmeriHealth Caritas (MA 91 7-year retention reminder), and Geisinger Health Plan (prior auth Block 23 reminder)

### Fixed
- **CMS 1500 PDF embedded preview in modal**: clicking "Preview CMS 1500 & Submit" now fetches the authenticated PDF immediately and renders it in a 520 px iframe inside the modal, above the field summary table; spinner shown while loading; blob URL revoked on modal close to prevent memory leaks; "Download PDF" reuses the already-fetched blob when available; modal widened to `max-w-4xl` to better fit letter-sized layout; `frame-src 'self' blob:` added to the Content-Security-Policy in `next.config.js` so the browser permits `blob:` URLs inside iframes (previously blocked by the `default-src 'self'` fallback with a "This content is blocked" error)
- **CMS 1500 PDF download "Not authenticated" error**: replaced the `<a href>` direct-link approach (which never sends an Authorization header) with a `fetch()`-based download that attaches the Bearer token, converts the response to a blob, and triggers a programmatic download
- **Diagnosis codes showing two values**: `billing_constants.py` and the frontend `VISIT_BILLING` constant now use a single ICD-10 code per visit type — Z32.2 (prenatal), Z39.1 (postnatal), Z33.1 (labor), Z39.2 (crisis/loss) — matching the ICD-10 billing reference; `diag.join(', ')` in the CMS 1500 modal and the claim payload now shows one code
- **Patient city missing from CMS 1500 PDF**: `_parse_address()` in `cms1500_service.py` replaced with a robust parser that handles both the simple "Street, City, ST ZIP" format and the full Nominatim geocoder format ("Street, Neighborhood, City, County, State, ZIP, United States"); state full-name → abbreviation lookup table added so "Pennsylvania" correctly maps to "PA"

### Added
- **PA Medicaid claim submission with CMS 1500 PDF**: visit form now includes a "PA Medicaid Claim" section that shows procedure code, modifier, rate, and diagnosis codes — all auto-determined from visit type via `billing_constants.py` (T1032/U7/$100 prenatal, T1032/U8/$100 postnatal, T1033/$1,000 labor, T1032/U9/$175 crisis/loss); "Preview CMS 1500 & Submit" opens a modal listing all form box values; "Download PDF" generates and downloads the official CMS 1500 (02/12) AcroForm PDF filled with patient, visit, and provider data; "Submit to Availity" posts the claim via `POST /patients/{id}/claims`; after submission a status panel with claim ID and "Refresh status" replaces the submit UI; `GET /patients/{id}/visits/{vt}/cms1500.pdf` endpoint generates the filled PDF server-side using `pypdf` to fill the official blank form's named fields (insurance_type → Medicaid radio, sex, diagnosis1–4, service line dates/POS/CPT/modifier, charge, NPI, taxonomy 374J00000X); audit action `GENERATE_CMS1500` logged on each download
- **Billing constants module** (`backend/app/core/billing_constants.py`): single source of truth for procedure codes, modifiers, rates, default ICD-10 diagnosis codes, and clinical notes per visit type; imported by the claims service, CMS 1500 service, and mirrored in the frontend `VISIT_BILLING` constant
- **Patient gender field**: `patients.gender` column (migration 0015, server_default `'F'`) defaults to Female — appropriate since all doula clients are perinatal patients; editable in the new client form and the edit profile form (select: Female / Male / Unknown); used in CMS 1500 Box 3 sex checkbox and passed through the Availity claim body
- **Crisis / Bereavement Visits section**: client detail page now has a 4th section below postnatal showing "Crisis / Bereavement Visits (N of 2 used this year)"; an "Add Crisis/Loss Visit" button navigates to `crisis_loss_1` or `crisis_loss_2` (hidden once both are used); these visit types are added to the DB check constraint (migration 0015) and to the `VisitType` union and `VISIT_SLOTS` in the frontend; `getPrevSlotInGroup` correctly skips the crisis_loss group (no sequential enforcement)
- **ClaimCreate schema updated**: `visit_type` field drives all billing fields automatically — `billed_amount`, `diagnosis_codes`, and `procedure_codes` are auto-calculated from `billing_constants` if not explicitly overridden; `location_type` maps to place-of-service code 02 (telehealth) or 12 (home)

### Internal
- `backend/app/static/cms1500_blank.pdf`: official CMS 1500 (02/12) blank AcroForm PDF committed to the repo; `pypdf>=4.0.0` added to `requirements.txt`

- **SOAP field helper text always visible**: each SOAP field label now shows its guidance text inline (e.g., "Subjective — How is the client feeling today?…") so the hint remains readable while typing; the "Draft SOAP Note" button is placed immediately beside the "SOAP Note" heading rather than pushed to the far right
- **Forgot / reset password flow**: "Forgot password?" link on the login page opens `/forgot-password` (email input); backend generates a SHA-256-hashed single-use token stored in a new `password_reset_tokens` table (migration 0014) with a 1-hour expiry and sends a reset email via Resend; `/reset-password?token=...` validates the token, enforces existing password complexity rules, updates `password_hash`, and marks the token used; the forgot-password endpoint always returns 200 regardless of whether the email exists (prevents user enumeration); audit entries `REQUEST_PASSWORD_RESET` and `RESET_PASSWORD` logged on each action
- **Admin welcome email fix**: when a new admin account is created via "Create & Send Email", the email subject is now "Welcome to DoulaShield — Your Account Details" (not "...Deposit Link") and the body says "account" instead of "provider account"; achieved by adding a `role` parameter to `send_welcome_and_deposit()` in `email_service.py`
- **Role selector at account creation**: the "Create Account" modal now has a Provider / Admin toggle above the email field; selected role is passed to both the "Create Account Only" and "Create & Send Email" flows; admin accounts automatically skip Stripe deposit link generation; header button relabeled "+ Add User" and modal title updated to "Create Account"
- **Role toggle on admin users page**: each row (except the currently logged-in admin) now has a "Make Admin" / "Make Provider" button that calls `PATCH /api/v1/admin/users/{id}` with the new role; after toggle the row updates immediately and the provider's sidebar navigation changes on their next page load
- **Deactivate / Reactivate on admin users page**: each row (except the current admin) now has a "Deactivate" / "Reactivate" button; deactivated accounts receive a 401 on their next request; self-lockout is prevented by hiding both buttons on the logged-in admin's own row
- **Admin billing exemption**: new accounts created with `role="admin"` automatically receive `deposit_paid=True` and `escrow_balance_remaining=0.00` — admins are never prompted for the $99 deposit or the $400 escrow balance; the Escrow & Billing section on the Settings page is hidden entirely for admin users; existing admin accounts need a one-time SQL update: `UPDATE public.users SET deposit_paid = true, escrow_balance_remaining = 0 WHERE role = 'admin'`
- **Partner revenue split** (`STRIPE_PARTNER_ACCOUNT_ID` / `STRIPE_PARTNER_SHARE`): every deposit and subscription payment is automatically split via Stripe Connect transfers — 35% transferred to Partner B's connected account immediately after each `checkout.session.completed` (deposit) or `invoice.payment_succeeded` (subscription) webhook event; configurable share and account ID via env vars; transfer disabled gracefully when `STRIPE_PARTNER_ACCOUNT_ID` is empty; each transfer produces a `PARTNER_TRANSFER` audit log entry
- **Two-option Create Provider modal**: admin can now choose "Create Account Only" (account created, one-time credential panel shows the temp password for manual sharing) or "Create & Send Email" (existing flow — credentials delivered directly to the provider's inbox, admin never sees the password); both options generate a cryptographically secure 14-char temp password server-side
- **Send Welcome Email** table-row action (`POST /admin/billing/send-welcome-email`): generates a fresh temp password, updates the provider's `password_hash`, optionally creates a Stripe Checkout link, and sends the combined welcome + deposit email; available for any provider where deposit is not yet paid; functions as both a first-time send (for accounts created without email) and a password-reset + re-invite
- **Create Provider + send invite** (`POST /admin/billing/create-and-invite`): admin fills in email and optional full name; backend generates a cryptographically secure 14-char temp password, creates the provider account, generates a Stripe Checkout link (if configured), and sends one combined welcome email containing the login credentials and deposit payment button — the admin never handles or sees the password
- **Change Password** section on the Settings page: providers can update their own password after first login by entering their current password, new password, and confirmation; validated against the existing 12-char complexity rules; `POST /auth/me/change-password` endpoint with `CHANGE_PASSWORD` audit log entry

### Stripe billing integration: escrow agreement sign flow, automated $99 deposit collection, and $39/month subscription management
  - **Backend**: migration 0013 adds billing columns to `users` (`stripe_customer_id`, `escrow_agreed_at/version`, `deposit_paid/at`, `escrow_balance_remaining`, `stripe_subscription_id`, `subscription_status`) and creates `escrow_deductions` table; new `stripe_service`, `email_service`, and `billing` API router
  - **Deposit flow**: admin clicks "Send Deposit Email" → backend creates a Stripe Checkout session with `setup_future_usage=off_session` (saves card for future charges) and `metadata.user_id`, then sends the link via Resend; when the provider pays, `checkout.session.completed` webhook auto-links `stripe_customer_id` and sets `deposit_paid=True` — no manual copy-paste required
  - **Fallback**: "Link Customer ID" modal lets admins manually paste a `cus_…` ID for providers whose deposit was collected outside Stripe (cash/check)
  - **Subscriptions**: "Start Subscription" admin action creates a Stripe recurring subscription that auto-charges the saved card each month; disabled until deposit is paid
  - **Escrow deductions**: each new remittance automatically triggers an off-session Stripe charge — 50% of the remittance amount (or full remaining balance if remittance ≥ $400); deduction recorded in `escrow_deductions` table
  - **Webhook handler** (`POST /billing/webhook`): handles `checkout.session.completed`, `customer.subscription.*`, `invoice.payment_failed`, and `payment_intent.payment_failed`; all events produce audit log entries
  - **Settings page**: scrollable escrow agreement text with checkbox + "Sign Agreement" button; after signing, shows balance remaining, clearance status, and subscription badge
  - **Admin users page**: new Deposit / Balance / Subscription columns; per-row "Send Deposit Email", "Link Customer ID", and "Start Subscription" action buttons with green/amber/gray status badges

### Internal
- `frontend/tsconfig.json` and `frontend/next-env.d.ts` updated by `next build` (mandatory: jsx → react-jsx, target → ES2017, added `.next/dev/types` include path); subsequent build updated routes import path in `next-env.d.ts`

### Added
- PA HealthChoices zone and multi-county selector in Provider Settings — providers select their primary geographic zone (SE / SW / LC / NE / NW), then check one or more counties they serve within that zone from a scrollable checkbox list; an info panel shows the active MCOs for the selected zone; zone and counties list are persisted to the user profile (migrations 0011, 0012) as a JSON array in a TEXT column
- Visit date auto-populates from the start timestamp when "Start Visit" or "Start Telehealth" is tapped, eliminating the need to type the date manually; also falls back to the stored `visit_started_at` when reloading a visit that was started but never form-saved
- Sequential visit enforcement: within prenatal and postnatal groups, a provider cannot navigate to the next visit until the previous one has a recorded `visit_ended_at`; blocked slots show a lock icon and "Complete X first" message on the client overview and render a non-clickable `<div>` instead of a link; navigating directly to a blocked visit URL shows an amber warning with a link back to the previous visit
- Prenatal 1 in-person requirement: the Telehealth toggle is disabled (greyed out, tooltip "First prenatal visit must be in-person") on the Prenatal 1 visit form; stored `location_type` values are not applied on load for this visit type
- Visit slot 4-state display on client overview: complete (gray + green checkmark), in-progress (amber + clock icon + "In progress"), blocked (gray + lock icon + prev label), pending (blue + arrow)
- Visit end timestamp: "End Visit" button appears in the started banner (both in-person and telehealth) after a visit is started; tapping it records `visit_ended_at` immediately to the backend and displays end time + duration (e.g., "✓ Ended at 11:15 AM · Duration: 47m"); end time pre-populates on reload
- Live visit timer: after starting a visit, a ticking MM:SS stopwatch shows in amber with a "X min to 30" countdown until the Medicaid 30-minute minimum is met, then turns green; "End Visit" freezes the timer to the final duration
- 30-minute billing warning: if a visit is ended under 30 minutes, the duration displays in amber with ⚠ and a billing warning panel ("Medicaid requires at least 30 minutes for T1032/T1033 reimbursement") appears above the Save button (non-blocking)

### Fixed
- MA 91 telehealth e-signature document showed "N/A" for Date of Service — the signature request body only sent `patient_email` and `patient_name`; the backend fell back to the saved DB record which has no `visit_date` until the form is explicitly saved; fixed by passing `watch('visit_date')` from the live form so the date is always correct in the document
- Visit form "Save visit" returned "Failed to save visit" — `birth_time`, `visit_started_at`, and `visit_ended_at` send `""` when untouched; `z.string().optional()` passes them through Zod but the backend Pydantic schema types them as `time | None` / `datetime | None`, which reject `""` with a 422 ValidationError; fixed with `z.preprocess` to coerce `""` → `undefined` so those fields are omitted from the JSON body
- Visit form "Save visit" button did nothing — hidden inputs for `provider_latitude`, `provider_longitude`, and `location_type` initialize to `""` in the DOM when untouched; RHF passes those empty strings to Zod on submit, causing `z.number().optional()` and `z.enum([...])` to fail silently (no UI shows errors for hidden fields), so `onSubmit` was never called and no PUT was ever sent; fixed with `z.preprocess` to coerce `""` → `undefined` for numeric fields and `defaultValues: { location_type: 'in_person' }` on `useForm` so the enum field starts valid
- Alternate location (amber >500 ft panel) was not persisting on save — the visible input used `{...register('alternate_location')}` but lived outside the `<form>` tag, so RHF's uncontrolled ref never captured the typed value in the submitted payload; fixed by converting to a controlled pattern (`value`/`onChange` + `setValue`) and adding a matching `<input type="hidden" {...register('alternate_location')} />` inside the form
- No feedback after saving a visit — the form navigated immediately on success with no confirmation; now shows a green "✓ Visit saved successfully." banner for 1.5 s before navigating to the client overview
- Settings page called `useAuth()` in addition to the layout, causing two concurrent `/auth/refresh` requests; if the refresh token is single-use the second call triggered `logout()` (user=null), hiding the ZipZign API key field and role badge — settings page now reads from `useAuthStore()` directly and gates its data fetch on `isAuthenticated` so it only fires after the layout has hydrated the token
- Settings page stuck on "Loading…" indefinitely when auth resolved to unauthenticated — removed the settings-data loading gate; page now renders as soon as `authLoading` clears and settings data fills in asynchronously
- Role badge, ZipZign admin field, and settings data were invisible after login because the login page never called `setUser()` — it only stored the access token and relied on the layout's `useAuth()` hook to hydrate user/role via a `/refresh` round-trip; with `SameSite=Strict` on the refresh cookie that round-trip fails for cross-origin Vercel→Railway requests, leaving `user=null` for the entire session — login page now fetches `/auth/me` immediately after obtaining the access token and calls `setUser()` before navigating, so `isAuthenticated=true` and `user.role` are available instantly
- "Draft SOAP Note" button always returned "Translation failed" — the `_SOAP_TRANSLATE_PROMPT` template contained unescaped `{"subjective"}` etc. which Python's `.format()` interpreted as format placeholders, raising `KeyError: '"subjective"'` before the Claude call was ever made; fixed by doubling the literal JSON braces to `{{` / `}}`

---

## [1.0.1] — 2026-05-29

### Fixed
- Migration 0003: replaced `CREATE TYPE IF NOT EXISTS` (PostgreSQL 16+ only) with a `DO $$ BEGIN IF NOT EXISTS … END $$` pg_type check — Supabase runs PostgreSQL 15 which does not support the `IF NOT EXISTS` clause on `CREATE TYPE`
- ZipZign error messages now include the actual HTTP status and response body (401 → "API key rejected", 400 → ZipZign's error detail) instead of a generic message, making diagnosis possible without reading Railway logs
- Admin users could not see the ZipZign API key field in Settings because the auth store `user` was not hydrated before the component rendered — `useAuth()` is now called in the app layout so user + role are available on every page; Settings also gates on `authLoading` before rendering role-sensitive fields

### Added
- Role badge in the sidebar footer (purple "Admin" / blue "Provider") shown below the user's email address
- Role badge in the Settings page heading so users always know which role they are operating under
- ZipZign "Disconnect" button in Settings: when a key is saved, a red "Disconnect" link appears inline next to the label; clicking it immediately clears the stored key and removes the Connected badge
- ZipZign API key placeholder updated to "Enter a new key to replace the saved one" when connected, making it clear the field accepts updates

---

## [1.0.0] — 2026-05-29

First production release.

### Infrastructure
- HIPAA-compliant FastAPI backend on Railway; Next.js 15 frontend on Vercel; Supabase PostgreSQL with Row Level Security
- JWT auth (15-min access tokens in memory, 7-day refresh cookie); TOTP MFA; bcrypt(12) passwords
- Fernet symmetric encryption for Medicaid ID and provider credentials
- Immutable audit log (PostgreSQL rules block UPDATE/DELETE on `audit_logs`)
- Rate limiting on login (10 req/min, slowapi + Redis); session timeout 15 min with 60-sec modal
- Security headers: HSTS, CSP, X-Frame-Options; CORS locked to single origin
- Alembic migrations (0001–0009) made idempotent with `IF NOT EXISTS` guards
- Version number exposed in `GET /health` response and sidebar footer

### Patient & Visit Management
- Patient CRUD with soft-delete (admin only); Fernet-encrypted name and Medicaid ID
- 13-slot structured visit tracker (6 prenatal, 1 labor, 6 postnatal) with SOAP notes per visit
- Client address with Nominatim geocoding, address autocomplete, and geocode-verified indicator
- Date of birth field; eligibility status display
- Email field on client profile; `PATCH /patients/{id}` for profile updates

### Scanning & AI
- Image OCR via Claude Haiku 4.5 — Medicaid card and handwritten handbook page scanning; images stored in Supabase Storage (private bucket)
- MCO name normalised to 7 canonical Pennsylvania MCO names on scan
- AI-powered SOAP note clinical translation (plain language → Medicaid audit-ready clinical documentation); provider review required before saving

### Integibility & Claims (Availity)
- Per-provider Availity OAuth credentials (Fernet-encrypted); Redis token cache (55-min TTL)
- Eligibility verification (270/271); claims (837P); prior authorizations (278); remittance advice (835); document submission; provider directory search

### Telehealth & Signatures
- Per-visit location type toggle (in-person / telehealth); alternate location field when provider is >500 ft from client
- Telehealth meeting link in Settings; "Start Telehealth" opens doxy.me and fires a `mailto:` with the room link to the client
- MA 91 Pennsylvania Medicaid certification: canvas signature pad (in-person) and ZipZign e-signature (telehealth)
- ZipZign API key stored as admin-only shared credential

### Bug Fixes
- Added `psycopg2-binary` to fix Alembic startup crash on Railway
- Added `sslmode=require` to Alembic psycopg2 connection URL (Supabase requires SSL)
- Fixed ZipZign base URL (`api.zipzign.com` → `zipzign.com`), endpoint (`/api/documents`), request body, webhook event names, metadata parsing, and HMAC signature verification

---

## [2026-05-29] — Fix ZipZign API integration against live API docs

### Fixed
- **Correct endpoint**: changed from `POST {base}/requests` to `POST https://zipzign.com/api/documents`
- **Correct base URL**: `ZIPZIGN_BASE_URL` default changed from `https://zipzign.com/api/v1` to `https://zipzign.com`
- **Correct request body**: removed non-existent `document` wrapper, `title`, `sender`, `webhook_url` fields; replaced with `"type": "signable"` at top level; removed invalid `"role"` field on signers; added `notify_emails` so provider is emailed when patient signs; added patient-facing `message` in the invite email
- **Correct webhook event name**: handler now checks for `"document.signed"` (was `"signed"`); removed `"declined"` handler (ZipZign has no such event)
- **Correct webhook metadata parsing**: `metadata` is nested under `payload["document"]` as an array of `{key, value}` dicts, not a top-level flat dict
- **Correct webhook signature verification**: replaced naive string comparison with proper HMAC-SHA256 verification using `t=<unix_ms>,v1=<hex>` Stripe-style format; rejects events older than 5 minutes
- **Setup note**: ZipZign webhook URL (`https://{BACKEND_URL}/api/v1/signatures/webhook`) must be registered once in the ZipZign dashboard; the signing secret returned at registration goes into `ZIPZIGN_WEBHOOK_SECRET` env var

---

## [2026-05-29] — Fix Railway healthcheck: add sslmode=require for Alembic psycopg2 connection

### Fixed
- Added `sslmode=require` to the psycopg2 connection URL in `backend/alembic/env.py` when not already present — Supabase rejects all PostgreSQL connections without SSL; psycopg2 does not add it automatically, causing `alembic upgrade head` to hang/fail and preventing uvicorn from starting

---

## [2026-05-29] — Make all Alembic migrations idempotent

### Fixed
- Rewrote `upgrade()` in migrations 0002–0009 to use raw SQL with `ADD COLUMN IF NOT EXISTS`, `CREATE TABLE IF NOT EXISTS`, `CREATE TYPE IF NOT EXISTS`, `CREATE INDEX IF NOT EXISTS`, and `DO $$` guards for `CREATE POLICY` — prevents crashes when the DB schema is already ahead of Alembic's version table (which happens when SQL was applied manually but Alembic's `alembic_version` row was not updated)
- Also rewrote `downgrade()` functions to use `DROP … IF EXISTS` for symmetry

---

## [2026-05-29] — Fix Railway startup crash: add psycopg2-binary

### Fixed
- Added `psycopg2-binary==2.9.10` to `backend/requirements.txt` — Alembic's synchronous `create_engine` uses the `postgresql://` dialect which requires psycopg2; without it the `alembic upgrade head` step in the Dockerfile CMD failed immediately, preventing the server from ever starting

---

## [2026-05-29] — Client Email Field & Telehealth Room Link via Email

### Fixed
- ZipZign base URL corrected from non-existent `api.zipzign.com` to `zipzign.com/api/v1`; now configurable via `ZIPZIGN_BASE_URL` env var

### Added
- **Email field on client profile** — optional email address stored per client; shown in the profile header and editable via "Edit profile"
- **Email field on new client form** — providers can enter a client email when creating a new record
- **Telehealth room link sent to client automatically** — clicking "Start Telehealth" now opens doxy.me (so the provider can log in and start their room) and opens the provider's default email client with a pre-filled message containing the room link for the client to join; no backend email service required
- **No-email warning** — if no email is on file for the client, the telehealth panel shows an amber note prompting the provider to add one
- **MA 91 email pre-filled** — the patient email field in the MA 91 telehealth e-signature section is now pre-populated from the stored client email
- Migration 0009: adds nullable `email` (TEXT) column to `patients` table

---

## [2026-05-29] — ZipZign API Key Moved to Admin-Only Shared Credential

### Changed
- **ZipZign API key is now a single shared credential** — only the admin user enters it in Settings; all providers use the same key automatically. Per-provider `zipzign_api_key_encrypted` columns remain in the DB but are no longer written or read for non-admin users
- **Settings page** — ZipZign API key input is now hidden for provider-role users; the "✓ Connected" badge and contact email field remain visible for all roles
- `signature_service.py` — `request_telehealth_signature` now queries for any admin user with a configured key instead of using the requesting provider's key; error message updated accordingly
- `eligibility_service.py` — `zipzign_connected` in `ProviderSettingsRead` now reflects whether the admin has a key configured, not the current user's own key (applied to both `get_provider_settings` and `update_provider_settings`)

---

## [2026-05-29] — MA 91 Encounter Form Certification Signature

### Added
- **MA 91 signature section** on every visit form — displays the official Pennsylvania Medicaid certification text and collects patient signature before billing
- **In-person canvas signature pad** — patient draws signature directly on provider's phone/tablet using `signature_pad`; PNG saved to Supabase Storage (`clients/{patient_id}/ma91-{visit_id}.png`)
- **Telehealth e-signature via ZipZign** — generates a hosted MA 91 PDF from HTML, emails it to the patient; patient signs without creating an account; ZipZign webhook updates visit `ma91_status` to `signed` or `declined`
- **MA 91 status badges** — green "✓ Signed", amber "⏳ Signature request sent", red "✗ Patient declined" shown on visit form
- **Contact email + ZipZign API key** in Provider Settings — contact email used as From address; API key Fernet-encrypted at rest; "Connected ✓" badge shown when configured
- `POST /patients/{id}/visits/{type}/sign-in-person` — saves base64 PNG canvas signature to Supabase Storage; audits `SIGN_MA91_IN_PERSON`
- `POST /patients/{id}/visits/{type}/request-telehealth-signature` — calls ZipZign API to send e-signature request; audits `REQUEST_TELEHEALTH_MA91`
- `POST /signatures/webhook` — receives ZipZign signed/declined events; verifies shared secret; audits `MA91_WEBHOOK_RECEIVED`
- `signature_service.py` — handles storage upload, ZipZign HTTP call, webhook processing, and MA 91 HTML generation
- Migration 0008: adds `ma91_signed_at`, `ma91_signature_path`, `ma91_signed_by_name`, `ma91_zipzign_request_id`, `ma91_status` to `visits`; adds `contact_email`, `zipzign_api_key_encrypted` to `users`
- `BACKEND_URL` and `ZIPZIGN_WEBHOOK_SECRET` config vars for webhook verification

---

## [2026-05-28] — AI-Powered SOAP Note Clinical Translation

### Added
- **"Draft SOAP Note" button** on visit form — sends plain-language SOAP fields to Claude Haiku 4.5, which translates them into professional clinical documentation meeting Pennsylvania Medicaid Type 13 audit standards (T1032/T1033)
- **Guided placeholder text** on each SOAP textarea: specific questions prompt doulas on what to write (e.g., "How is the client feeling today? Did she report any specific concerns?")
- **AI draft review panel** — translated text is shown inline for provider review; "Apply to Form" populates the textareas; "Dismiss" discards without applying. No AI output is saved without provider review.
- `POST /ocr/soap-translate` endpoint — accepts the 4 SOAP fields, returns clinical translations, emits `TRANSLATE_SOAP_NOTE` audit log entry
- `translate_soap()` / `_run_soap_translate()` in `ocr_service.py` — same `asyncio.to_thread` pattern as OCR; `max_tokens=2048`; prompt enforces no hallucination, Z-codes only, T1032/T1033 justification

---

## [2026-05-28] — Visit Location Type: In-Person vs Telehealth

### Added
- **Location type toggle** on visit form — "In Person" or "Telehealth" buttons at top of each visit
- **Telehealth panel** — when Telehealth is selected, shows provider's configured meeting link; "Start Telehealth" opens link in new tab and records `visit_started_at`; prompts to configure link in Settings if not set
- **Alternate location field** — when provider is >500 ft from client on an in-person visit, amber warning now includes a text field to describe the actual meeting location (e.g., clinic, hospital); saved as `alternate_location`
- **Location icons on visit slot cards** — blue video icon for telehealth visits, grey pin icon for in-person; older records without `location_type` show no icon
- **Telehealth meeting link in Settings** — new "Telehealth" section; platform-agnostic URL field (Doxy.me recommended: free, HIPAA-compliant, no patient download required)

### Backend
- Migration 0007: adds `location_type` (varchar 20) and `alternate_location` (text) to `visits`; `telehealth_link` (text) to `users`
- `ProviderSettingsUpdate` / `ProviderSettingsRead` schemas include `telehealth_link`
- `eligibility_service.py` `get_provider_settings` / `update_provider_settings` handle `telehealth_link`

---

## [2026-05-28] — Availity API Expansion

### Added
- **`AvailityClient`** (`services/availity_client.py`) — shared async HTTP client with per-provider OAuth token caching (55-min Redis TTL); centralises `MCO_PAYER_IDS` mapping; exposes `get()`, `post()`, `post_multipart()`. Replaces duplicated HTTP boilerplate in `eligibility_service.py`.
- **Claims** (`POST /patients/{id}/claims`, `GET /patients/{id}/claims`, `POST /claims/{id}/status-check`) — submits 837P claims to Availity, tracks status; `claims` table with `availity_claim_id`, `status`, `billed_amount`, `paid_amount`, `raw_response`
- **Prior Authorization** (`POST /patients/{id}/prior-authorizations`, `GET`, `POST /{id}/status-check`) — submits and tracks 278 prior auth requests; `prior_authorizations` table
- **Remittance Advice** (`POST /remittances/fetch`, `GET /remittances`) — fetches 835 EOBs from Availity; upserts by `availity_remit_id`; `remittances` table
- **Document Submission** (`POST /documents/submit`) — multipart upload to Availity; supports PDF, JPEG, PNG, XML up to 10 MB
- **Provider Directory** (`GET /directory/search`) — searches Availity provider directory; no DB persistence; audits `DIRECTORY_SEARCH`
- Migration 0006: creates `claims`, `prior_authorizations`, `remittances` tables with RLS

### Changed
- `eligibility_service.py` now instantiates `AvailityClient` instead of managing its own HTTP/token logic

---

## [2026-05-28] — Date of Birth, Provider Settings & Eligibility Verification

### Added
- **Date of birth** field on patient profile — displayed in header, editable via "Edit profile", auto-populated from Medicaid card and prenatal page OCR scans
- **Eligibility check** on client profile — "Check eligibility" button calls Availity 270/271 API; shows green "Active" or red "Inactive" badge + last-checked date; "Re-check" refreshes
- **Provider Settings page** (`/settings`) — NPI field, Availity Client ID / Client Secret (write-only; shows "Connected ✓" badge), saves to `PATCH /api/v1/auth/me/provider-settings`
- `POST /patients/{id}/eligibility-check` endpoint — decrypts provider credentials, calls Availity, saves `eligibility_status` + `eligibility_checked_at` on patient, audits `CHECK_ELIGIBILITY`
- Migration 0005: adds `date_of_birth`, `eligibility_status`, `eligibility_checked_at` to `patients`; adds `npi`, `availity_client_id_encrypted`, `availity_client_secret_encrypted` to `users`

### Changed
- Medicaid card OCR prompt now extracts `date_of_birth`
- Prenatal page OCR prompt now extracts `date_of_birth` from page header

---

## [2026-05-28] — Medicaid Card Scanner in Edit Profile

### Added
- `ImageUploadScanner` added to the "Edit profile" inline form — scan a replacement Medicaid card to pre-fill name, MCO, address, and update `medicaid_card_image_path`

---

## [2026-05-28] — MCO Name Normalization

### Changed
- Medicaid card OCR prompt normalizes scanned MCO names to the 7 canonical Pennsylvania MCO names (AmeriHealth Caritas, UPMC For You, Geisinger Health Plan, Health Partners Plans, Aetna Better Health, UnitedHealthcare Community Plan, Highmark Wholecare) plus FFS. Maps known aliases: Keystone First → AmeriHealth Caritas, Gateway Health → Highmark Wholecare, HPP → Health Partners Plans.

---

## [2026-05-28] — Camera-Only Mobile Scan Button

### Changed
- `ImageUploadScanner` now uses `capture="environment"` on the file input — opens rear camera directly on mobile (iOS/Android) instead of showing the file picker. Desktop behavior unchanged. Button label updated to "Take photo".

---

## [2026-05-28] — Geocode Verified Indicator

### Added
- Green map-pin icon appears inside address input fields when the address has been geocoded (lat/lng confirmed)
- Green map-pin icon shown inline before the client's address in the profile header when coordinates are on file
- `geocoded` prop added to `AddressAutocomplete` component

---

## [2026-05-28] — Address Autocomplete

### Added
- `AddressAutocomplete` component — debounced Nominatim suggestions dropdown (≥3 chars, 400 ms delay, up to 5 results); `onMouseDown` selection fires before blur; click-outside closes dropdown
- `suggestAddresses()` in `lib/geo.ts` — queries Nominatim, returns `{ label, lat, lng }[]`
- Address fields on new-client form and edit-profile form now use autocomplete; selecting a suggestion sets `latitude`/`longitude` immediately; `geocodeAddress()` fallback still runs on submit if no suggestion was chosen

### Fixed
- CSP updated to allow `nominatim.openstreetmap.org`
- Address field properly registered with React Hook Form in edit profile

---

## [2026-05-28] — Start Visit, Client Address & Provider Location

### Added
- **Address field** on patient profile — stored plaintext; geocoded to lat/lng via Nominatim on save
- **"Edit profile" inline form** on client detail page — edit name, MCO, DOB, and address without leaving the page
- **"Start Visit" panel** on visit form — records provider GPS coordinates and timestamp; immediately PUTs `visit_started_at`, `provider_latitude`, `provider_longitude` to the visit record
- **Distance check** — Haversine distance between provider and client address shown on green banner; amber warning if >500 ft
- `haversineFeet()` and `geocodeAddress()` in `lib/geo.ts`
- Migration 0004: adds `address`, `latitude`, `longitude` to `patients`; adds `visit_started_at`, `provider_latitude`, `provider_longitude` to `visits`

### Fixed
- CORS allowlist updated to include `PUT` method for visits upsert

---

## [2026-05-28] — Structured 13-Visit Tracker

### Added
- **13-slot visit grid** replaces 3-card layout on client overview — 6 prenatal, 1 labor, 6 postnatal slots; completed slots show checkmark + visit date; pending slots are clearly actionable
- **Unified visit form** (`/clients/[id]/visits/[type]`) — single page handles prenatal, postnatal (entry + SOAP), and labor (birth details + SOAP) based on `slot.isLabor`
- `VISIT_SLOTS` / `VISIT_GROUPS` / `getSlotConfig()` in `lib/visit-config.ts` — single source of truth for visit metadata and OCR page type mapping
- `visits` table — `UNIQUE(patient_id, visit_type)` enforces one record per slot; PostgreSQL upsert via `INSERT ... ON CONFLICT DO UPDATE`
- `GET /patients/{id}/visits`, `GET /patients/{id}/visits/{type}`, `PUT /patients/{id}/visits/{type}` endpoints
- Migration 0003: creates `public.visits` table with RLS

---

## [2026-05-28] — Image OCR Scanning & Mobile Layout

### Added
- **Image OCR scanning** — providers photograph Medicaid cards and handwritten handbook pages; Claude Haiku 4.5 extracts structured data and pre-fills forms for review before saving
- **Document storage** — scanned images stored in Supabase Storage (`client-documents` bucket, private) and linked to each record for HIPAA audit documentation
- **`GET /ocr/image`** — returns a 60-second signed URL for stored images; access audited
- **Mobile-first responsive layout** — hamburger drawer navigation on phones/tablets; side-by-side sidebar on desktop (≥1024px)
- **Responsive form fixes** — birth log and prenatal log forms stack vertically on mobile
- `ImageUploadScanner` reusable component — multipart upload with inline spinner; no image preview (avoids rendering PHI in browser)
- Migration 0002: adds `source_image_path` to `soap_notes`, `prenatal_postnatal_logs`, `birth_logs`; adds `medicaid_card_image_path` to `patients`

### Infrastructure
- Add `ANTHROPIC_API_KEY` to Railway Variables
- Create `client-documents` private bucket in Supabase Storage

---

## [2026-05-28] — Initial Deployment

### Added
- HIPAA-compliant FastAPI backend deployed to Railway
- Next.js 15 frontend deployed to Vercel
- Supabase PostgreSQL database with Row Level Security
- JWT authentication with bcrypt password hashing
- TOTP-based MFA setup and enforcement
- Role-based access control (provider / admin)
- Fernet symmetric encryption for Medicaid ID field
- Immutable audit log (PostgreSQL rules block UPDATE/DELETE)
- Rate limiting on login endpoint (10 req/min via slowapi + Redis)
- Session timeout: 15-minute inactivity timer with 60-second warning modal
- Access tokens stored in memory (Zustand), never localStorage
- Security headers: HSTS, CSP, X-Frame-Options
- Patient CRUD with soft-delete (admin only)
- SOAP notes (create, list, update)
- Prenatal / postnatal log entries
- Birth log entries
- Admin: user management, audit log viewer
- Medicaid ID available only via separate privileged endpoint with dedicated audit entry
- Migration 0001: initial schema with all PHI tables and RLS policies
