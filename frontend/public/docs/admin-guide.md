# DoulaShield Admin Guide

**v1.41.0 · Last updated 2026-06-28**

This guide covers everything admins can do that providers cannot. For day-to-day provider features (documenting visits, submitting claims, etc.) refer to `MANUAL.md`.

---

## Table of Contents

1. [Introduction](#introduction)
2. [Leads (CRM)](#leads-crm)
3. [Managing Provider Accounts](#managing-provider-accounts)
   - [Onboarding New Providers (Demo Mode)](#onboarding-new-providers-demo-mode)
4. [Executive Dashboard](#executive-dashboard)
5. [PCB Enrollment Services](#pcb-enrollment-services)
6. [Billing & Escrow](#billing--escrow)
7. [Billing Providers (Group NPIs)](#billing-providers-group-npis)
8. [Admin-Only Settings](#admin-only-settings)
9. [Audit Logs](#audit-logs)
10. [Reference: Audit Action Types](#reference-audit-action-types)

---

## Introduction

Admin users share the provider interface (Clients, Visits, Claims) and have two additional sections in the sidebar: **Users** and **Audit Logs**. Admins are exempt from the $99 enrollment deposit, the $400 deferred balance, and the monthly subscription — their billing status is pre-cleared on account creation.

At the bottom of the sidebar, under the **Help** heading, admins see two documentation links: **User Manual** (provider-facing features) and **Admin Guide** (this document). Providers only see the User Manual link. The Admin Guide page is restricted to admin accounts and redirects anyone else to the dashboard.

### Onboarding Tour

When an admin logs in for the first time after accepting the Terms of Service, a 6-step guided tour starts automatically. It spotlights the key admin areas in the sidebar: Billing Providers, Users, Enrollment Services, and Leads. The tour ends back on the dashboard. Click **Next →** to advance, **← Back** to revisit, or **Skip tour** to dismiss immediately. The tour appears only once per account.

### "Get Started" Checklist

After the tour, a **Get Started** card appears on the admin dashboard with four setup tasks:

| Task | Where |
|---|---|
| Create a billing provider entity | Admin → Billing Providers |
| Set agency name & group NPI | Admin → Billing Providers |
| Add providers to your agency | Admin → Users |
| Connect Availity credentials | Admin → Billing Providers |

Each item auto-checks when the underlying data is in place. The card hides when all four are complete or when you click **Dismiss**.

### Browser Notifications

Admins receive browser push notifications for key events. Allow notifications when prompted on first login.

| Event | When it fires |
|---|---|
| **New doula lead** | A lead submits an inquiry via the website quiz, webinar, or contact form |
| **Leads not yet contacted** | Daily at 08:40 UTC when one or more leads have been in *New* status for over 48 hours |

Click any notification to go directly to the relevant page. Billing admins receive two additional notifications:

| Event | When it fires |
|---|---|
| **New claim pending review** | A provider submits a claim that lands in your billing queue |
| **Claims pending review** | Daily at 08:35 UTC when any claim has been in *Pending* status for 3 or more days |

---

## Leads (CRM)

Go to **Admin → Leads** to manage prospective providers and agencies. Leads enter the system from three sources and move through a pipeline until they are converted into active DoulaShield accounts.

### Lead Sources

| Source | How it arrives |
|---|---|
| **Webinar** | Prospect registers for a demo webinar via the marketing site (`POST /api/v1/public/leads/webinar`) |
| **Quiz** | Prospect completes the "Are you ready for Medicaid billing?" quiz on the marketing site |
| **Contact Form** | Prospect submits a general interest form on the marketing site |
| **Setup Call** | Prospect books a "Setup Call" on Cal.com — DoulaShield receives the booking via webhook |
| **Manual** | Admin adds a lead directly from an in-person conversation or referral |

When a public form is submitted, DoulaShield emails a notification to the address in `ADMIN_NOTIFICATION_EMAIL` with the lead's name, email, phone, organization, and a direct link to the Leads dashboard.

### Cal.com Integration

DoulaShield connects to Cal.com to automatically capture booked setup calls as leads.

**One-time setup:**

1. In Cal.com go to **Settings → Developer → Webhooks → Add Webhook**.
2. Set the URL to `https://your-backend.railway.app/api/v1/public/leads/cal`.
3. Enable these trigger events: **BOOKING_CREATED**, **BOOKING_RESCHEDULED**, **BOOKING_CANCELLED**, **RECORDING_READY**, **TRANSCRIPT_READY**.
4. Copy the webhook secret Cal.com generates and add it to your backend Railway environment as `CAL_COM_WEBHOOK_SECRET`.
5. Set `NEXT_PUBLIC_SETUP_CALL_URL` in your frontend Railway environment to your Cal.com booking page URL (e.g. `https://cal.com/yourname/setup-call`). This enables the "Book Setup Call →" button in the lead edit panel.

**How it works:**

- When a prospect books a Setup Call, Cal.com fires a webhook and DoulaShield automatically creates or updates the matching lead.
- If the prospect's email already exists as a lead (from a webinar, quiz, or any other source), that existing lead is updated — no duplicate is created.
- The lead's status is automatically set to **Demo Scheduled** and the follow-up date is set to the booking time.
- If the prospect is brand new, a lead is created with source **Setup Call** and status **Demo Scheduled**, and the admin notification email fires.
- If a booking is rescheduled, the follow-up date updates automatically.
- If a booking is cancelled, the lead's status reverts to **Qualified** and the follow-up date is cleared.
- The Cal.com booking card (date, booking status, meeting link) appears in the lead edit panel under the source data section.

**"Book Setup Call →" button:**

The lead edit panel shows a **Book Setup Call →** link when `NEXT_PUBLIC_SETUP_CALL_URL` is configured. Clicking it opens your Cal.com booking page with the lead's email and name pre-filled, so the prospect only needs to pick a time slot.

**Send Invite Email button:**

Next to the "Book Setup Call →" link is a **Send Invite Email** button (visible when `NEXT_PUBLIC_SETUP_CALL_URL` is configured). Clicking it sends the lead an email with the Cal.com booking link so they can pick a time slot on their own — useful when you are not on a live call. The button updates to **Invite Sent ✓** after a successful send and resets when you open a different lead. The email copy is automatically tailored to the lead's provider type (agency vs. individual).

**Call Script:**

Below the Book Setup Call button is a collapsible **Call Script** section. Click "▶ Call Script" to expand it. The script shown depends on the lead's Provider Type:

- **Individual** — opens with an intro note, then lists four topics (credentialing stage, NPI setup, Medicaid enrollment steps, billing questions) each with a short gray context note explaining the PA Medicaid-specific detail. Below the topics is a "Questions to Ask" block with six specific questions to work through on the call.
- **Agency** — same structure: intro note, five topics (provider roster, agency NPI, credentialing status per provider, billing workflow, claim flow through DoulaShield), a closing statement, and a "Questions to Ask" block with seven questions.
- **Unknown** — shows **Individual** and **Agency** tab pills so you can switch to whichever is relevant once you confirm the lead type on the call.

The section collapses automatically when you open a different lead.

### Lead Statuses

Statuses move a lead through the sales pipeline. Update them in the lead edit panel.

| Status | Meaning |
|---|---|
| **New** | Just arrived — not yet contacted |
| **Contacted** | Admin has reached out |
| **Qualified** | Lead is a good fit and ready for a demo |
| **Demo Scheduled** | Demo booked |
| **Converted** | Lead has become an active DoulaShield account |
| **Not Interested** | Lead has declined or gone cold |

### Leads Table

The table shows all leads, newest first. Columns: Name / Organization, Email, Phone, Source (color badge), Provider Type, Status (color badge), Created date, Follow-up date, and Actions.

**Filtering:** Use the dropdowns and search box at the top to filter by source, status, provider type, or free-text search (name, email, or organization). Click **Apply** or press Enter.

**Stats bar:** Four cards above the table show Total Leads, New This Week, Converted count, and Conversion Rate (converted ÷ total × 100 %).

### Adding a Lead Manually

Click **+ Add Lead** (top-right). Fill in first name, last name, email (required), phone, organization, provider type, and any notes. The lead is created with source = "Manual" and status = "New."

### Editing a Lead

Click **Edit** on any row to open the slide-out panel. You can update:

- **Name fields** and **phone** — in case the prospect provided updated contact information
- **Organization** and **provider type** — clarified after the first conversation
- **Status** — advance the lead through the pipeline
- **Follow-up date** — sets a visible reminder in the table; you will need to check back manually (no automated email is sent for follow-up dates)
- **Notes** — running log of calls, emails, and next actions

Click **Save Changes** to persist. The panel also shows any source data (quiz answers, webinar topic, contact message) in a read-only JSON block. For Cal.com leads, a structured **Cal.com Booking** card appears above the raw data, showing the scheduled date and time, booking status, and a "Join Meeting →" link if a video call URL is attached.

### Converting a Lead to a Provider Account

When a lead reaches **Qualified** or **Demo Scheduled**, a green **Convert →** button appears in the table row and in the edit panel.

Clicking Convert:

1. Creates a new provider account using the lead's email and name
2. Generates a secure temporary password
3. Creates a Stripe Checkout link for the $99 credentialing deposit (if Stripe is configured)
4. Sends the welcome email to the lead with login credentials and the deposit button
5. Sets `converted_user_id` on the lead and advances status to **Converted**

A confirmation dialog shows the new user ID and the deposit URL. After conversion, the lead row shows "Converted" and the Convert button disappears. You can find the new account in **Admin → Users**.

If the lead's email already exists in the system the convert will be blocked with an error — search for the existing account in Users instead.

### Deleting a Lead

Any lead can be deleted regardless of source. Open the lead's edit panel and click **Delete Lead** at the bottom. A confirmation prompt appears before the record is permanently removed.

---

## Managing Provider Accounts

### Finding Users

The Users table has a **search box** and a **role dropdown** at the top.

- **Search** — type any part of an email address or full name to filter the list in real time.
- **Role** — select **Provider**, **Admin**, or **Billing Admin** to show only that role. Defaults to **All roles**.

When either filter is active, a count badge shows how many users match out of the total (e.g. "3 of 47"). Clear the search box and reset the role to "All roles" to return to the full list.

### Creating a Provider Account

From **Users → + Add Provider**, fill in the email address and (optionally) the provider's full name. The modal offers two buttons:

**Create & Send Email** — Creates the account, generates a temporary password, creates a Stripe deposit link, and sends one combined email to the provider with their login credentials and a **Pay $99 Deposit →** button. The admin never sees the temporary password.

**Create Account Only** — Creates the account and generates a temporary password, but sends no email. The modal transitions to a **one-time credential panel** showing the email and password in a selectable monospace field. A **Copy Password** button copies it to the clipboard. Share the credentials with the provider by phone or secure message. Click **Done** to close — the password is not retrievable after this screen.

### The One-Time Credential Panel

After **Create Account Only**, the panel shows:

```
Account created for provider@example.com

  Email     provider@example.com
  Password  aB3!xKp9mNqZ7r

⚠ Save this password — it will not be shown again.

[Copy Password]                          [Done]
```

If the provider loses their credentials before logging in, use **Send Welcome Email** (below) to issue new ones.

### Sending or Resending the Welcome Email

A **Send Welcome Email** button appears on any row — provider or admin — where the user has **never signed in** (their account was created but they have not yet logged in for the first time). Clicking it:

1. Generates a new temporary password (the old one stops working)
2. For providers: creates a fresh Stripe Checkout link for the $99 deposit
3. Sends the welcome email to the user; admins receive role-appropriate copy without a deposit button
4. Shows a toast: "Welcome email sent to {email}"

Once a user signs in for the first time the button disappears automatically. This covers accounts created via **Create Account Only** who haven't been contacted yet, and any user who lost their credentials before their first login.

### Terms of Service Acceptance (Provider First Login)

The first time a provider logs in, before they can access any page, they are shown the full DoulaShield Terms of Service in a full-screen gate. They must scroll to the bottom and check "I have read and agree to the DoulaShield Terms of Service" before the **I Agree & Continue** button becomes active. Clicking it stamps `tos_accepted_at` on their account and logs an `ACCEPT_TOS` event in the HIPAA audit trail.

The gate applies to **all roles** — provider, billing_admin, and admin. It is suppressed only when you are impersonating another user — you will not be required to accept on their behalf.

If a provider contacts you saying they are stuck on a ToS screen, that is expected behavior and not an error — they need to scroll through the document and check the box.

The **Last Emailed** column in the Users table shows the date the most recent welcome email was sent, so you can tell at a glance whether an account has been contacted and how recently. Accounts created via **Create Account Only** show "—" until a welcome email is sent.

### Role Toggle (Provider ↔ Admin)

Each row (except your own) has a **Make Admin** or **Make Provider** button. Clicking it immediately changes the user's role. The affected user sees the change on their next page load — admin nav links appear or disappear accordingly.

You cannot toggle your own role (self-lockout prevention). Your row shows no role or deactivation buttons.

### Deactivating and Reactivating Accounts

Each row has a **Deactivate** button (red outline). Deactivated providers receive a 401 on their next API call and are effectively locked out. The button changes to **Reactivate** (green outline) — click to restore access.

You cannot deactivate your own account.

### Self-Lockout Prevention

Your own row in the Users table has no Deactivate, Make Admin, or Make Provider buttons. This prevents an admin from accidentally locking themselves out or removing their own admin access.

---

### Impersonating Another User ("View As")

The **View as** button (amber outline) appears on any provider or admin row that is not your own account and that you are not currently impersonating someone else from. It lets you enter a fully-scoped impersonation session — every data fetch is filtered to that user's records, and their role is active for the duration.

**How to start:**

1. In the Users table, find the row for the provider or admin you want to view as.
2. Click **View as**.
3. An amber banner appears at the top of every page: *👁 Viewing as **Name** — admin impersonation session*.
4. You are redirected to the Dashboard. For provider impersonation all sidebar links, clients, visits, claims, and reports show only that provider's data. For admin impersonation, admin navigation (Users, Audit Logs) remains accessible.

**What changes during impersonation:**

- The access token is replaced with a short-lived JWT carrying the target user's role. All API calls use this token.
- When impersonating a **provider**: admin navigation links disappear; navigating directly to `/admin/users` redirects to `/dashboard`.
- When impersonating an **admin**: admin navigation links remain visible — you see the app exactly as that admin does.
- Your original admin session is held in memory and is never written to disk or storage.

**How to exit:**

Click **Exit** in the amber banner. This calls `POST /api/v1/auth/impersonate/end` to write the `IMPERSONATE_END` audit entry, then restores your admin token and user from memory — no re-login required.

**Page refresh during impersonation:**

Refreshing the page ends the impersonation session (in-memory state is cleared). Your admin session is restored automatically via your httpOnly refresh cookie. This is by design — impersonation is intentionally session-scoped.

**HIPAA audit trail:**

Every impersonation start writes an `IMPERSONATE_START` entry with your admin ID, the target user's ID, and their email address. Every exit writes `IMPERSONATE_END`. Both entries appear in the Audit Logs view.

**Limitations:**

- `billing_admin` accounts cannot be impersonated (their agency-scoped access does not transfer meaningfully to a session).
- You cannot impersonate your own account.
- You cannot start a nested impersonation session while already impersonating someone else — the **View as** button is hidden during an active impersonation.
- PHI you access during impersonation is logged under the target user's UUID, which is correct — you are accessing their records.

---

### Onboarding New Providers (Demo Mode)

New providers land on an empty dashboard and need to practice the full workflow — adding a client, documenting a visit, collecting an MA 91 signature, submitting a claim, and uploading an EOB — before they start billing real clients. Demo Mode lets them do this safely without sending any claims to Availity.

**Enabling Demo Mode:**

1. Find the provider's row in the Users table.
2. Click **Demo Off** (the gray toggle button). A confirmation modal explains that claim submissions will be simulated.
3. Click **Enable Demo Mode**. The button turns green and reads **Demo On**.

While demo mode is on, every claim submission the provider makes is intercepted: a `DEMO-XXXXXXXX` tracking ID is generated, the claim appears in Reports with status "Processing," and no data is sent to Availity. Status polls on demo claims also return immediately without contacting Availity. EOB upload and all other features (SOAP notes, MA 91 signatures, audit packets, ZipZign, CMS 1500 download) function normally.

**Disabling Demo Mode:**

Click **Demo On** → **Disable Demo Mode**. Two things happen automatically:

1. Real Availity submissions resume on the provider's next claim.
2. All clients the provider added while demo mode was on are **automatically deactivated** and disappear from their Clients list. Demo claims attached to those clients are also gone from view. No manual cleanup needed.

Demo clients are tracked by an internal flag set at creation time, so only clients created during demo mode are removed — any real clients the provider had before demo was enabled are unaffected.

**Sharing the Walkthrough Guide:**

When you enable demo mode, the walkthrough guide is **automatically emailed** to the provider. The email contains the six workflow steps, sample SOAP notes, and the 10 patient records — no manual forwarding needed.

You can also open the guide yourself at any time by clicking **Walkthrough Guide** on the provider's row. Screen-share it during onboarding or take a screenshot and send it. The card contains:

- **Six workflow steps** from adding a client through uploading an EOB remittance scan to close the claim as paid.
- **Sample SOAP notes** for a Prenatal 1 visit (Subjective / Objective / Assessment / Plan) that the provider can copy and adapt.
- **10 fake patients** with realistic names, 10-digit Medicaid IDs, all nine supported MCOs (including FFS for the manual billing path), dates of birth, Philadelphia-area addresses, and a recognizable placeholder NPI (`9999999999`).
- **Download Sample Remittance Advice (EOB)** — a realistic PA Medicaid remittance PDF showing five claim outcomes (two paid, one partially adjusted CO-45, two denied CO-4 and CO-96) with reason code explanations and recommended actions. The provider downloads it and uploads it in step 6 to complete the full EOB scan flow during practice.

The provider enters this data into the real UI themselves — walking through the entry process is part of the training.

The same guide is available to the provider directly: a green **Walkthrough Guide** link appears in their sidebar under the Help section while demo mode is on. They can open it at any time without needing to contact you.

---

## Executive Dashboard

The Executive Dashboard is visible only to admin accounts with **Executive Access** enabled. It provides platform-wide analytics for founders and executive staff — not scoped to any single provider or agency.

### Granting Executive Access

Go to **Admin → Users**, find an admin-role account, and click **Grant Executive** in its actions row. The button appears only on `admin`-role accounts (not on providers or billing admins). The user will immediately see two new sidebar links: **Executive Dashboard** and **MCO Partnership Report**. Their role badge will read "Admin · Executive". Click **Revoke Executive** to remove access.

### Executive Dashboard — `/admin/executive`

The dashboard has six sections. A date-range preset bar at the top (Today / This Week / This Month / This Year / All Time) filters the claims, visits, and leads sections. SaaS KPIs and cohort data are always all-time.

**Platform Health**

Tiles showing: total active providers, active subscriptions, estimated MRR (individual subscriptions at $39 + agency subscriptions based on provider headcount at $55/seat), new providers this month, providers active in the last 30 and 90 days, and subscription churn count.

Below the tiles: three First-Claim Latency tiles (avg days from account creation to first submitted claim, median days, and count of active providers who have never submitted a claim) — a high "never billed" count indicates onboarding friction worth addressing.

A **Provider Cohort Retention** table shows the last 12 monthly signup cohorts — how many providers from each month are still actively logging in (within 30 days). A declining retention percentage across cohorts is the early churn signal to watch.

**Active Subscription Revenue**

Four summary tiles: estimated MRR (computed from active seat counts × known rates), total active subscriptions across both channels, total active agency seats, and number of agencies with the Enrollment Tier enabled.

Below the tiles, two side-by-side breakdown cards show subscription status for each channel:

- **Individual Providers** — count of active, trialing, past-due, and canceled individual subscriptions.
- **Agencies** — same status breakdown plus the total seat count across all active/trialing agency subscriptions.

A note below the section confirms that MRR is estimated from DB seat counts and the configured per-seat rates, not pulled live from Stripe. Set `INDIVIDUAL_MONTHLY_PRICE_CENTS` and `ENROLLMENT_TIER_MONTHLY_PRICE_CENTS` in Railway to enable the individual and tier components of the estimate; until set, those components show $0. Stripe remains the authoritative source of billing amounts.

**Lead Funnel**

Counts by lead source, pipeline stage distribution, lead-to-conversion rate, average days from lead creation to conversion, and provider type split. Use this to evaluate which referral channels produce the best-converting leads.

**Claims & Revenue**

Platform-wide totals: total billed, total collected, overall collection rate, overdue claims (service date > 180 days with no submission), and average revenue per active provider.

**Revenue by Visit Type** table breaks down each procedure code (T1033 Labor, T1032 U7 Prenatal, T1032 U8 Postnatal, T1032 U9 Crisis/Bereavement) with the hardcoded rate, total platform claims, total billed and paid, and collection rate. Use this to identify which visit types have collection problems.

**Claim Aging** table shows unpaid claims bucketed by age: 0–30, 31–60, 61–90, 91–120, 121–180, and 180+ days. Claims in the 121–180 bucket are highlighted amber; 180+ are red. High concentrations in the 91–180 range by MCO indicate slow-paying payers worth addressing in contract negotiations.

**Enrollment Pipeline**

Enrollment tier penetration (agencies with tier enabled vs. all active agencies), service counts by stage, and a **Stage Completion Time** table showing avg and median days to complete each enrollment stage. The slowest stage is the credentialing bottleneck to focus operational improvements on.

**Compliance Health**

MA91 consent compliance rate across all visits, overdue and urgent claims counts (highlighted red/amber when non-zero), and platform-wide resubmitted claims count.

### Demo Mode — Recording Webinars and Client Demos

The **○ Demo Mode** button in the dashboard header lets you present a fully populated Executive Dashboard during a demo webinar or prospective-client walkthrough, without exposing real provider data.

**How to run a demo:**

1. Go to **Admin → Users** and click **Seed Demo Dashboard** in the page header. This creates 26 realistic demo leads (spread across referral, Facebook, website, Instagram, and word-of-mouth sources) and — if you have any providers in Demo Mode — 8 demo enrollment services across PCB, enrollment, and MCO contracting stages. All records are marked `is_demo=true` and take about 1 second to create.
2. Return to the Executive Dashboard and click **○ Demo Mode**. The button turns amber and a banner confirms demo mode is active. All five dashboard sections now include the seeded records alongside any real data.
3. Click **✦ Generate Strategic Report** — the AI report will generate a full seven-section analysis based on the realistic demo numbers.
4. If you want to reset the demo data during a presentation (e.g., to show a "fresh" slate), click **Re-seed Demo Data** inside the amber banner.
5. Click **Exit Demo Mode ✕** or **● Demo Mode On** when done. The dashboard immediately returns to real data only.

Demo records are never shown on the live dashboard by default. Seeded leads and enrollment services do not affect billing, claim submission, or any provider-facing screens — they exist only in the admin analytics layer.

### Demo Mode — Demoing the Billing Admin Role

The seed also creates a fully populated demo billing agency so you can walk a prospective client through the **Billing Admin** portal, which is a separate login with its own three-tab view: My Providers, Agency Claims, and Agency Settings.

**What the seed creates for the billing admin demo:**

- **DoulaShield Demo Agency** — a demo billing agency with the Enrollment Tier enabled and an Active subscription status. This is the agency the demo billing admin manages.
- **Demo Billing Admin account** — a login at `demo-billing-admin@doulashield.internal` with password `DoulaShield-Demo-2024!`. This account cannot access any real data — it is scoped entirely to the demo agency.
- **Demo Provider** — the DoulaShield Demo Provider ghost account is assigned to the demo agency, so the billing admin's **My Providers** tab shows a provider with enrollment stages (PCB, Enrollment, MCO Contracting) and the 8 demo enrollment services seeded in the main demo.
- **4 Demo Providers** — each at a distinct enrollment stage so the roster looks realistic:
  - **Tamara Williams** — Stage 2 Enrollment in progress (PROMISe application submitted)
  - **Keisha Johnson** — PCB Certification in progress (education/training pathway)
  - **Maria Santos** — MCO Contracting in progress (fully enrolled, working on MCO networks)
  - **Ashley Thompson** — PCB Certification complete (experienced pathway)
- **4 Demo Patients** — two assigned to Tamara (Destiny Carter, Brianna Williams) and two to Maria (Jasmine Robinson, Aaliyah Thompson), spanning AmeriHealth Caritas and Keystone First MCOs.
- **10 Demo Claims** — a mix of `pending_billing_review` and `approved` claims using the actual PA Medicaid doula fee schedule: **$1,000** for labor/birth (T1033) and **$100** for each prenatal or postnatal visit (T1032). Each claim links to a full visit record with SOAP notes so the billing admin can open any claim and see the complete clinical documentation, including visit date, subjective/objective/assessment/plan, and MA 91 signature status.

**How to run a billing admin demo:**

1. Click **Seed Demo Dashboard** in Admin → Users. This seeds everything in one step.
2. Open a second browser tab (or an incognito window) and go to the DoulaShield login page.
3. Log in with:
   - **Email:** `demo-billing-admin@doulashield.internal`
   - **Password:** `DoulaShield-Demo-2024!`
4. You are now in the billing admin portal. Walk through:
   - **My Providers** — shows the demo provider with enrollment stage summary and credential expiry dates.
   - **Agency Claims** — shows the 6 demo claims. Click a claim row to review the CMS 1500 detail, download the audit packet, and walk through the submission flow.
   - **Enrollment Services** — (visible because the demo agency has the Enrollment Tier enabled) shows the 8 demo enrollment services with task checklists.
   - **Agency Settings** — shows agency address and Availity credential fields.

**Re-seeding:** Clicking **Seed Demo Dashboard** again deletes all demo patients and claims and creates fresh ones. The demo agency and billing admin account persist between seeds so the login credentials never change. If you want to reset the billing admin password, re-seed and it remains `DoulaShield-Demo-2024!`.

**Security note:** The demo billing admin account has `is_demo=true` and is scoped only to the demo agency — it cannot see any real providers, patients, or claims. The ghost provider's password is set to a non-authenticatable value so it cannot be logged into directly.

### Generate Strategic Report

The **✦ Generate Strategic Report** button in the top-right of the dashboard generates an AI-written analysis of all the platform data visible on the screen, applying the current date filter. Click it once — the report streams in word by word above the dashboard tiles (typically 10–20 seconds).

The report covers seven sections:

1. **Executive Summary** — overall health verdict, biggest strength, biggest threat
2. **Platform Health Assessment** — growth trajectory, login vs. billing engagement gap, activation friction
3. **Revenue & Collections** — collection rate vs. the 80–85% industry benchmark, dollar exposure in aging buckets, visit type mix
4. **MCO Contract Intelligence** — which MCOs to prioritise for renegotiation and why, with specific figures (denial rates, days-to-pay, collection gaps)
5. **Operational Risks** — top 3 risks rated HIGH/MEDIUM/LOW, the metric that reveals each one, and a mitigation step
6. **Strategic Recommendations** — top 5 prioritised recommendations, each citing the specific metric it addresses and the KPI it moves
7. **Quick Wins** — 3–5 actions achievable within 30 days

When generation completes, a **Print / Save PDF** button appears. Clicking it opens the browser print dialog with the dashboard tiles and sidebar hidden — only the report content prints. Use browser "Save as PDF" to create a shareable document for board decks or partner meetings.

The report uses the same date filter as the dashboard. To generate an all-time report, select **All Time** before clicking Generate.

### MCO Partnership Report — `/admin/executive/mco-report`

The MCO report aggregates platform-wide claims data by payer — the core data for MCO contract negotiations.

**MCO Negotiation Data** table columns:

| Column | What it tells you |
|---|---|
| Covered Patients | Members of this MCO served by DoulaShield providers — the "covered lives" number MCO Medical Directors ask for |
| Providers | Count of DoulaShield providers serving this MCO's members |
| Claims / Total Billed / Total Paid | Raw volume and dollar footprint |
| Collection % | Green if ≥80%, amber if ≥60%, red below that — a high rate is a quality-of-billing story |
| Denial % | Red if >20% — leverage for renegotiation (MCO processing problems, not provider billing quality) |
| Resubmitted / Resub % | Measure of billing team follow-through on denied claims |
| Avg Days to Pay | Amber if >45 days — evidence for requesting faster payment terms |

**Service Delivery Profile** shows in-person vs. telehealth split with percentages — useful for MCOs designing program benefit structures.

**Referring Physicians** table lists the top 50 NPIs referring patients to DoulaShield providers, sorted by patient count, with the count of doulas serving those patients. Use this as a warm-intro story when approaching a health system: "Physicians on your medical staff are already informally referring patients to our doulas."

**Export PDF** opens a formatted, print-ready version of the full report — MCO Negotiation Data, Service Delivery Profile, and Referring Physicians — in a new browser tab set to landscape layout, then immediately opens the browser print dialog. Choose "Save as PDF" to download. The colour coding (green/amber/red) is preserved in the PDF. If Demo Mode is active, a "DEMO" badge appears in the PDF header. Use this for board decks, partner pitch packets, and MCO pre-negotiation briefings.

**Export CSV** downloads a spreadsheet of the MCO negotiation table for use in partner presentations.

---

## Enrollment Services (Four-Stage Credentialing)

DoulaShield manages the full credentialing pipeline for doula providers across four stages. Go to **Admin → Enrollment Services** to create and track services for each stage. The page shows four tabs — PCB Certification, NPPES / NPI Setup, Enrollment (Stage 2), and MCO Contracting (Stage 3) — each with a count of active services.

Each stage auto-generates a task checklist. Upload documents per task, enter any required data, mark tasks complete, and use the stage-specific "Mark Complete" button when all tasks are done.

**Provider info copy bar:** When you expand a service, a compact bar appears at the top showing the provider's name, email, and NPI (if on file) as clickable chips. Click any chip to copy the value to your clipboard — useful when filling in NPPES, PROMISe™, CAQH, or MCO portal fields without switching tabs or retyping.

**Document download:** Each document uploaded by a provider appears as a clickable link in the task card. Clicking it fetches a secure download link and opens the file so you can save it locally and upload it to an external portal (CMS, CAQH, PROMISe™, etc.).

**Notes copy button:** When a task's notes field has a recorded value (ATN, CAQH ID, contract number, etc.), a small clipboard icon appears next to the field. Click it to copy the value directly to your clipboard.

**Next-stage shortcut buttons:** After you mark a stage complete (PCB, NPPES, or Stage 2), the completion banner shows a one-click shortcut — "Start NPPES Setup →", "Start Stage 2 →", or "Start MCO Contracting →". Clicking it opens the New Enrollment Service form with the provider and next stage already selected, then scrolls to it. This is the recommended way to advance a provider to the next stage — faster and avoids accidentally leaving the provider unselected.

**Walkthrough guide:** Click the **How It Works** button (top-right of the Enrollment Services page) to open a full visual walkthrough of all four stages. It shows each stage's task list, gate prerequisites, step-by-step admin actions, and key rules — useful during onboarding or whenever you need a quick reference without leaving the page.

For task-by-task document instructions (what to collect, what to verify, how to navigate PROMISe™ and CAQH), see **Help → Enrollment Guide** in the sidebar.

**Assigning a service to the billing agency:** Click **Assign to Agency** on the right side of any service row to hand that service off to the agency's billing admin. The provider must already be linked to a billing agency — assign the provider first if needed. Once assigned, the button becomes a filled **✓ Assigned to Agency** badge and the service gains an "Assigned by DoulaShield" label in the billing admin's My Providers panel. Assigning automatically enables the Enrollment Tier on the billing provider if it is not already active, so the billing admin can manage the service immediately without a separate admin step. Click the button again to unassign (the Enrollment Tier remains enabled). Use this when you have started a service to get enrollment underway and want the billing admin to take over day-to-day task tracking.

---

### Stage 1 — PCB Certification

The first stage. Creates a Pennsylvania Certification Board (PCB) credentialing checklist for the provider.

**Choosing a Pathway:**

| Pathway | Who it's for | Requirements |
|---|---|---|
| **Education/Training** | Newly trained doulas | 24+ training hours, 1+ HIPAA hr, CPR cert, 3 client evals |
| **Experienced** | Currently practicing doulas | Proof of active practice, CPR cert, 3 client evals (last year), 3 recommendation letters (last year) |

When in doubt, use Education/Training — it is available to all applicants regardless of experience.

**Creating a Stage 1 service:**
1. Click **+ New Enrollment Service**.
2. Select "PCB Certification" as the stage.
3. Select the provider and choose a pathway.
4. Click **Create Service** — the task checklist is generated automatically (6 tasks for Education/Training, 8 for Experienced).

**Task notes:**
- **Training hours field** — enter total documented hours when uploading training certs. DoulaShield blocks completion if under 24.
- **HIPAA hours field** — enter hours covering HIPAA/confidentiality (must be ≥ 1).
- Upload documents per task (PDF, JPEG, PNG, up to 20 MB). Uploading advances a "not started" task to "in progress."

**Completing Stage 1:** PCB has no API — submit the application packet at pacertboard.org/doula when all tasks are done. When the certificate arrives (typically 4–6 weeks):
1. Upload the certificate as a document.
2. Click **Mark PCB Certification Complete** and enter the issue date.
3. DoulaShield writes `pcb_last_certified_on` to the provider's profile. This unlocks Stage 2.

---

### NPPES / NPI Setup

The second stage. Tracks the 10-step federal NPI application and CMS surrogate link to obtain the doula's 10-digit National Provider Identifier (NPI) and activate DoulaShield's ability to manage the provider's CMS records on their behalf.

**Prerequisite:** Provider must have a PCB certification date on record.

---

#### One-Time Agency Setup (Do This Once for DoulaShield — Not Per Provider)

Before DoulaShield can act as a surrogate for any provider, the agency itself must be registered and verified in the CMS I&A system. These steps are completed once by the Authorized Official (AO) and apply to all providers thereafter.

**Step 1 — Create your personal I&A account and pass RIDP:**
Go to nppes.cms.hhs.gov/IAWeb and create an individual account. This account belongs to you as a person, not the business. Complete **Remote Identity Proofing (RIDP)** by answering timed, automated security questions based on your personal credit history.

**Step 2 — Register DoulaShield as a 3rd Party Organization:**
In your personal dashboard → My Profile → scroll to the bottom → **Add an Employer**. Enter DoulaShield's legal business name and Employer Identification Number (EIN). When the system asks you to classify the organization, select **3rd Party Organization** (CMS's category for billing agencies, credentialing consultants, and staffing companies). Do **not** select "Organizational Provider" — that category is reserved for entities that physically furnish medical services (hospitals, clinics, group practices). DoulaShield is a credentialing firm and is legally ineligible for a Type 2 NPI; the 3rd Party Organization pathway uses your EIN instead. Select **Authorized Official (AO)** as your role.

**Step 3 — Submit the IRS CP575 to EUS:**
New third-party agencies start in "Pending" status. To activate the agency profile, email or upload DoulaShield's **IRS CP575 letter** (the document that assigned the EIN) to the CMS External User Services (EUS) help desk at eus.cms.gov. Write your I&A Tracking ID on the letter before sending. EUS manually reviews and activates the business profile — allow 5–10 business days. Once activated, DoulaShield becomes an active Third-Party Organization and the per-provider steps below apply to every new provider.

**Staff delegation:** As AO you can invite employees as Staff End Users inside the DoulaShield business profile. They automatically inherit access to all linked provider files in PECOS, so you do not repeat the surrogate setup per team member.

---

#### Per-Provider Steps (Repeat for Each New Provider)

**Creating an NPPES service:**
1. Click **+ New Enrollment Service** → select "NPPES / NPI Setup".
2. Select the provider. Click **Create Service**.

Eleven tasks are auto-generated, in order:

| Task | What to do |
|---|---|
| Create I&A System Account | **Recommended: 10-minute screen-share with the provider.** Go to nppes.cms.hhs.gov/IAWeb → "Create or Manage an Account." The provider must personally answer **RIDP** questions (timed, credit-history based — DoulaShield cannot do this for them). Once they pass RIDP and create a username, DoulaShield's pending surrogate invitation appears immediately on their dashboard — they can click Approve on the spot, activating the link within 24 hours. If a screen-share isn't possible or they fail RIDP, skip ahead to Pathway B after the NPI is issued. <br>**To start the call:** click **Start doxy.me Screen-Share** on this task card. This emails the provider a "Join Screen-Share →" invitation linking to your doxy.me room and opens doxy.me in a new tab for you to log in. (Requires your doxy.me room link to be saved on your own Settings page first — if it's missing, the button will tell you to add it.) |
| Start NPI Application | Log in with I&A credentials → "Submit New NPI Application" → Entity type: **Type 1 (Individual)**. |
| Complete Provider Profile | Enter exact legal name from the doula's Social Security card (mismatch = immediate rejection). Enter DOB, state and country of birth. Answer "No" to Sole Proprietor unless the doula has a registered EIN. |
| Enter Business Addresses | **Mailing address** (P.O. Boxes allowed) and **Practice Location** (P.O. Boxes forbidden). In-home doulas use their home office address for the practice location. |
| Assign Taxonomy Code | Click "Add Taxonomy" → enter **176B00000X** (Doula). No state license number needed for PA doulas — PCB certification covers this for Type 13. |
| Contact Person & Identifiers | Leave Other Identifiers and Endpoint blank. Enter agency's credentialing manager as Contact Person (NPPES calls them if the SSN or address needs correction). |
| Attest and Submit | Read the Certification Statement, check the box, click Submit. NPI is typically issued via email within 1–5 business days. Record the NPI number in the task notes. |
| Link DoulaShield as CMS Surrogate | Log into DoulaShield's CMS I&A account at nppes.cms.hhs.gov/IAWeb → My Connections → + → **Add Surrogate**. Search by the provider's Type 1 NPI. Select **PECOS** and **NPPES** checkboxes. Submit. The connection shows as Pending. DoulaShield has no NPI — the system links DoulaShield's EIN-backed 3rd Party Organization account to the provider's clinical profile. If the provider prefers to send the invitation from their end, they search for DoulaShield by **Legal Business Name or EIN** (not NPI). |
| **Pathway A — Electronic Approval** *(optional, fastest)* | If the provider approved during the screen-share call: mark complete immediately. If they created their account but haven't approved yet: send them to nppes.cms.hhs.gov/IAWeb → My Connections → click **Approve** next to DoulaShield's request. Goes live within 24 hours, no paper needed. **If complete, skip Pathway B.** If no I&A account or failed RIDP, leave incomplete and proceed to Pathway B. |
| **Pathway B — Paper Surrogacy Approval Form** *(use if Pathway A not possible)* | In DoulaShield's I&A account → My Connections → click the provider's **Tracking ID** link → select **Optional Surrogacy Confirmation** → print the form. Provider signs the top box; DoulaShield's AO signs the second box. Back in I&A → **Add a Document** → upload the signed form → select document type → submit. Allow 5–10 business days for EUS to manually link the accounts. Upload a scan here as your record. |
| Confirm Surrogacy Active in CMS | Log into DoulaShield's I&A → My Connections. Provider status should show **Linked** (not Pending). Pathway A activates within 24 h; Pathway B takes 5–10 business days. If still Pending after 10 days, call EUS at 1-855-267-1515. |

**Completing NPPES Setup:** Once all 11 tasks are marked complete and the NPI email arrives:
1. Click **Mark NPI Setup Complete**.
2. Enter the 10-digit NPI number.
3. DoulaShield writes the NPI to the provider's profile and unlocks Stage 2.

---

### Stage 2 — Enrollment (PROMISe™, Liability, CAQH)

**Prerequisite:** Provider must have a PCB certification date on record **and** an NPI on file. The API blocks Stage 2 creation if either is missing. Providers who already have an NPI recorded (e.g., from a previous system) can skip the NPPES stage — the gate checks the field, not whether a service was created.

**Creating a Stage 2 service:**
1. Click **+ New Enrollment Service** → select "Enrollment — Stage 2".
2. Select the provider. Click **Create Service**.

Seven tasks are auto-generated:

| Task | What it collects |
|---|---|
| W-9 Form | IRS W-9 with provider's legal name and TIN |
| Government-Issued Photo ID | Driver's license, state ID, or passport (front + back) |
| Liability Insurance Face Sheet | Declarations page showing coverage limits and dates |
| PROMISe™ Type 13 Application | Medicaid provider enrollment — ATN from DHS portal; provider must personally attest and submit |
| Request Practice Manager Access in CAQH | Submit access request by provider NPI in CAQH Practice Manager |
| Provider Authorizes DoulaShield in CAQH | Provider logs into CAQH and checks DoulaShield in their Authorizations tab |
| Complete CAQH Profile & Provider Attests | Admin fills 12-section profile; provider clicks Attest; record CAQH ID + attestation date |

**PROMISe™ — NPI Type determines Provider Type and attestation rules:**

Before opening the portal, check the NPI type indicator on the task row (appears as a pill badge — "Individual / Type 1 NPI" or "Agency / Type 2 NPI"). This determines which provider type to select and who must personally click Submit.

| | **Type 1 NPI — Individual** | **Type 2 NPI — Agency** |
|---|---|---|
| Provider Type | 13 (Non-Traditional Provider) | 89 (Atypical Provider — Organization) |
| Tax ID | Individual SSN or sole-proprietor EIN | Organization EIN (IRS SS-4 / CP575) |
| Taxonomy | **374J00000X** (Doula) | **374J00000X** (Doula) |
| Who clicks Submit | **Provider must personally click Submit** — screen-share required | Authorized representative confirms; DoulaShield staff may click Submit |

**Individual provider path (Type 1):** Build the entire application first, then bring the provider in at the end for attestation. You cannot legally click Submit on their behalf.

- Confirm the provider's Type 1 NPI is active in NPPES and carries taxonomy code **374J00000X**. PROMISe™ cross-checks the federal registry in real time — a missing or mismatched taxonomy stalls progress on screen one.
- Gather the ZIP+4 of the service address from usps.com/zip4 before starting. The 9-digit code locks the state-assigned Service Location Code (0001) so it matches future MCO claims.
- At **promise.dhs.pa.gov**: select "Enroll as a New Provider" → Provider Type **13** → Specialty **130**. Enter SSN or EIN exactly as it appears on the IRS W-9. On the credentials page, enter the PCB certificate number and exact issuance date, and upload the certificate PDF.
- Two common kickback causes: (a) **W-9 name mismatch** — the "Legal Billing Entity" field must match Line 1 of the W-9 exactly; (b) **Employment gaps** — any gap of 30+ days in the past 5 years requires a one-sentence explanation in the system notes field before advancing.
- When the application is complete, bring the provider onto a screen-share. They read the compliance terms, check the boxes, type their legal name, and click Submit.

**Agency path (Type 2):** DoulaShield may submit after the authorized representative has reviewed and verbally confirmed the contents.

- Select Provider Type **89** (Atypical Provider — Organization), Specialty **130**. Enter the agency's EIN from the IRS SS-4 letter and the Type 2 group NPI.
- List each rostered doula's PCB certificate number and date on the credentials page. Upload a consolidated PDF of all certificates.
- Complete the ownership/controlling interest disclosure for all owners with ≥ 5% ownership and all managing employees.

**After submission (both paths):** Copy the ATN (Application Tracking Number) from the confirmation screen immediately — it is the only way to check status via the public portal. Enter it in the dedicated **ATN field** on the task row (not just notes). Upload a screenshot of the confirmation page. Processing takes 30–60 days. The ATN will be shown to the provider on their Enrollment Status screen once you mark the task complete.

**CAQH Practice Manager — one-time agency setup (do once before any Stage 2 services):**

Before you can add providers in CAQH, DoulaShield must have an active Practice Manager account:
1. Go to proview.caqh.org and register an organization account using DoulaShield's agency NPI and EIN.
2. Under organization settings, register DoulaShield as the employer/business entity.
3. Submit the IRS CP575 (EIN confirmation letter) to CAQH if requested to verify the business entity.

This account is shared — one login manages all providers. Store the credentials in the admin password manager.

**CAQH per-provider workflow:**

The three CAQH tasks must be completed in order. The authorization step (task 2) is the key blocker — without it, searching for the provider by NPI returns no results in Practice Manager. Use the **Start doxy.me Screen-Share** button on the authorization task to schedule a 2-minute call and walk the provider through it. Once the provider authorizes, admin fills the 12-section profile (task 3). Admin edits are saved as "Suggested Import" and are not live until the provider logs in and clicks **Attest**. Attestation expires every 120 days; CAQH emails the provider a reminder before expiry.

**Completing Stage 2:** Click **Mark Enrollment Complete** when all tasks are done. Enter:
- PROMISe™ enrollment date (required)
- PROMISe™ Provider ID / ATN (optional — enter when received from DHS)
- CAQH ProView ID (optional)
- Liability insurance expiry date (optional)

DoulaShield writes `promise_last_enrolled_on` and `liability_insurance_expires_on` to the provider's profile and unlocks Stage 3.

---

### Stage 3 — MCO Contracting

**Prerequisite:** A completed Stage 2 enrollment service for the same provider. The API blocks Stage 3 creation otherwise.

**Creating a Stage 3 service:**
1. Click **+ New Enrollment Service** → select "MCO Contracting — Stage 3".
2. Select the provider. Click **Create Service**.

Ten tasks are auto-generated:

| Task | What it collects |
|---|---|
| 5-Year Work History | Employers, dates, reason for leaving; gaps must be explained |
| Resume / CV | Current resume highlighting doula experience and certifications |
| AmeriHealth Caritas — Application + LOI | Credentialing application and Letter of Intent |
| Keystone First — Application + LOI | Credentialing application and LOI |
| UPMC For You — Application + LOI | Credentialing application and LOI |
| Geisinger Health Plan — Application + LOI | Credentialing application and LOI |
| Highmark Wholecare — Application + LOI | Credentialing application and LOI |
| UnitedHealthcare Community Plan — Application + LOI | Credentialing application and LOI |
| Aetna Better Health — Application + LOI | Credentialing application and LOI |
| Health Partners Plans — Application + LOI | Credentialing application and LOI |

Each MCO task has a **"Contract signed"** date field — enter the date when the signed contract is received from the MCO, then mark the task complete. Individual contract dates are preserved in task data for reference.

**Completing Stage 3:** Click **Mark MCO Contracting Complete** when all tasks are done. Enter the final contracting completion date. MCO credentialing typically takes 60–120 days per MCO — submit all applications simultaneously.

---

### Provider Credential Summary

After all three stages are complete, the provider's Settings page shows:
- PCB certification date (`pcb_last_certified_on`)
- PROMISe™ enrollment date (`promise_last_enrolled_on`)
- CAQH ProView attestation date (`caqh_last_attested_on`, renewed by provider every 120 days)
- Liability insurance expiry (`liability_insurance_expires_on`)
- Contracted MCOs and contract dates (`mco_contracts`)

---

## Billing & Escrow

The billing columns on the Users table show the financial status of each provider:

| Column | Values |
|---|---|
| **Deposit** | Green "✓ Paid" — deposit received; Amber "Pending" — Stripe customer exists but payment not confirmed; Gray "—" — no Stripe record yet |
| **Balance** | Dollar amount of deferred balance remaining (starts at $400.00, collected automatically from MCO remittances at 50% per check) |
| **Subscription** | Green "Active", Amber "Past Due", Gray "None" |

### Generating a Stripe Deposit Link ($99)

1. In the Users table, find the provider row.
2. Click **Send Deposit Email** in the actions area (visible when deposit is not yet paid).
3. DoulaShield creates a Stripe Checkout link and emails the provider the combined welcome + deposit message.
4. When the provider pays, the Stripe webhook fires automatically: `stripe_customer_id` is saved to the DB, `deposit_paid` is set to true, and the Deposit column turns green.

### Linking an Existing Stripe Customer Manually

If the $99 deposit was collected outside the app (cash, check, or a Stripe transaction you processed manually), click **Link Customer ID** on the provider row. Enter the `cus_...` Stripe customer ID from your Stripe Dashboard. This sets `deposit_paid = true` and links the card on file for future automatic charges.

### Starting a Monthly Subscription ($39/month)

1. Confirm the Deposit column shows "✓ Paid" (a saved payment method is required).
2. Click **Start Subscription** on the provider row.
3. DoulaShield creates a Stripe subscription using the saved card. The Subscription column updates to "Active."
4. Stripe charges $39 automatically on each billing cycle.

The **Start Subscription** button is disabled if the deposit has not been paid.

### Stripe Price ID Configuration

DoulaShield uses three Stripe price IDs, set as environment variables on the backend service (Railway → backend service → Variables):

| Variable | Used for |
|---|---|
| `STRIPE_DEPOSIT_PRICE_ID` | One-time $99 enrollment deposit for individual providers |
| `STRIPE_MONTHLY_PRICE_ID` | Recurring monthly subscription for individual providers |
| `STRIPE_AGENCY_MONTHLY_PRICE_ID` | Legacy flat-rate agency subscription (superseded by per-seat pricing) |
| `STRIPE_BILLING_PROVIDER_SEAT_PRICE_ID` | Per-seat agency subscription — $55/seat/month, 3-seat minimum |

Create each product and price in your Stripe Dashboard (Products → Add Product → Add Price), then copy the `price_1…` ID into the matching variable.

**Setting up per-seat billing for agencies ($55/doula, 3-seat minimum = $165/month floor):**
1. Stripe Dashboard → Products → Create product: "DoulaShield Agency Seat".
2. Add a recurring price: **$55.00 / month / per unit** (standard per-unit, not metered).
3. Copy the price ID into `STRIPE_BILLING_PROVIDER_SEAT_PRICE_ID` in your `.env`.
4. Leave `STRIPE_AGENCY_MONTHLY_PRICE_ID` blank for new deployments.

When `STRIPE_BILLING_PROVIDER_SEAT_PRICE_ID` is set, all new agency subscriptions are created at `max(3, current_provider_count)` seats. Assigning a provider to an agency with an active subscription auto-increments the seat count; removing one auto-decrements (minimum 3 enforced). Stripe handles prorated billing mid-cycle automatically.

### Admin Billing Exemption

Admin accounts are created with `deposit_paid = true` and `escrow_balance_remaining = $0.00`. The Escrow & Billing section is hidden on the admin Settings page. Admins are never charged deposits, subscription fees, or escrow deductions.

---

## Billing Providers (Group NPIs)

PA Medicaid doula agencies employ multiple rendering providers (doulas) but submit all claims through a single billing entity with a group NPI. The Billing Providers section lets you register that entity once and assign it to any number of doulas.

### What Billing Providers Do

When a doula is linked to a billing provider:

- **Box 33 / Box 33a** on the CMS 1500 use the billing entity's name and group NPI.
- **Box 24J** keeps the doula's individual NPI (rendering provider).
- **Box 25** uses the billing entity's EIN (if configured) rather than the doula's SSN.
- The **Availity 837P** claim body includes a `billingProvider` object with the group NPI alongside the doula as the rendering provider.

Doulas with no billing provider assigned continue to use their own NPI for both Box 24J and Box 33a — no change from the current behavior.

### Managing Billing Providers

Go to **Billing Providers** in the admin sidebar (between **Users** and **Audit Logs**). The page lists all registered billing entities with their name, NPI, and the number of doulas currently assigned.

#### Adding a Billing Provider

Click **+ Add Billing Provider**. Fill in:

| Field | Required | Notes |
|---|---|---|
| **Name** | Yes | Legal entity name as registered in PROMISe |
| **NPI** | Yes | 10-digit group NPI |
| **Taxonomy Code** | No | Defaults to `374J00000X` if left blank |
| **Address** | No | Used in Box 33 of the CMS 1500 |
| **City / State / ZIP** | No | Same — Box 33 address fields |
| **Phone** | No | Box 33 phone |
| **Tax ID (EIN)** | No | Stored Fernet-encrypted; used in Box 25 when configured |

Click **Save**. The new entity appears in the list immediately.

#### Editing a Billing Provider

Click **Edit** on any row. All fields are editable. Changes take effect on the next claim generated or submitted — already-submitted claims are not retroactively updated.

#### Starting an Agency Subscription

Click **Start Sub** on the row. DoulaShield creates a Stripe subscription billed to the agency. If `STRIPE_BILLING_PROVIDER_SEAT_PRICE_ID` is configured, the subscription is created at `max(3, current_provider_count)` seats — so an agency with 1 assigned provider starts at 3 seats ($165/month), and one with 5 starts at 5 seats ($275/month). The Subscription column updates to "Active." The button only appears when the agency does not already have an active or trialing subscription, and requires at least one provider assigned to the agency.

After the subscription is created, DoulaShield automatically sends a branded confirmation email to the agency's billing admin user (or the first assigned provider if no billing admin is set). The email shows the plan, seat count, and monthly total, and includes a **Manage Billing →** button that links directly to the Stripe Customer Portal where the agency can add a payment method and pay the first invoice. Stripe also sends its own invoice email to the same address. No card is required at the time the admin clicks Start Sub — the agency pays from the invoice.

#### Inviting Providers to an Agency (Bulk)

Click **Invite Providers** on any billing provider row. A modal opens with two tabs:

**Enter Manually** — type each provider's Full Name, Email, and Doula Type row by row. Click **+ Add another provider** for each additional row, then **Send Invites**.

**Upload CSV** — upload a spreadsheet exported from your existing records. The CSV is parsed in-browser and shown as a preview table before any accounts are created.

CSV columns:

| Column | Required | Notes |
|---|---|---|
| `name` | Yes | Provider full name |
| `email` | Yes | Must be unique in DoulaShield |
| `npi` | No | 10-digit NPI — pre-fills the provider's Settings |
| `doula_type` | No | Birth Doula / Postpartum Doula / Perinatal Doula / Other |
| `mco_1` … `mco_9` | No | MCO name — pre-fills MCO contracts in Settings |
| `mco_1_date` … `mco_9_date` | No | Contract effective date YYYY-MM-DD |

Click **Show column guide & valid values** in the modal to see the exact MCO name strings and doula type options. Click **Download template CSV** to get a ready-to-fill example file.

The preview table highlights rows with errors (red — missing name or email, excluded from import) and warnings (amber — unrecognised MCO name or malformed NPI, still importable). Review them before clicking **Import N Provider(s)**.

For each importable row DoulaShield:
1. Checks whether the email is already registered — if so, that row is **skipped** and listed in the results.
2. Creates a provider account with a randomly generated temporary password.
3. Assigns the account to the agency and pre-populates NPI and MCO contracts from the CSV.
4. Sends a welcome email with login credentials (no deposit link — agency providers bill through the agency).
5. Automatically adjusts the agency's Stripe seat quantity if a subscription is active.

The result panel shows which providers were added and which were skipped, along with the skip reason. Billing admins can also import or invite providers themselves from the **My Providers** page (see below).

#### Deleting a Billing Provider

Click **Delete** on the row. Any doulas currently assigned to this entity will have `billing_provider_id` set to NULL automatically (ON DELETE SET NULL), reverting them to self-billing. Confirm the deletion in the prompt — it cannot be undone.

### Assigning a Billing Provider to a Doula

In the **Users** table, find the provider row. The **Billing Provider** column contains a dropdown listing all registered billing entities plus a "— None —" option. Select the appropriate billing entity. The change takes effect immediately — no save button required.

To remove an assignment, select **— None —** from the dropdown.

### Viewing the Assignment from the Provider's Side

Providers cannot change their own billing provider assignment. When a billing provider is assigned, the provider's **Settings** page shows a read-only green panel:

```
Billing through: Agency Name
NPI 1234567890 · Box 33a on CMS 1500
Your NPI (9876543210) appears in Box 24J as rendering provider.
```

If no billing provider is assigned, the panel shows a gray note: *No billing provider linked — your NPI used for both Box 24J and Box 33a.*

### Claim Review Queue

All claims from doulas assigned to an agency are routed to the agency review queue instead of being submitted to Availity directly. This lets the billing admin review and handle each claim before it reaches the payer — whether via Availity or through a manual channel (paper CMS 1500, MCO portal, phone).

**How it works:**
1. A doula assigned to the agency submits a claim from the visit form.
2. The claim is saved with status **Pending Review** (orange badge) and appears in the billing admin's **Agency Claims** page.
3. The billing admin clicks the row to expand it. The expanded panel loads a full claim review snapshot:
   - **Claim Details** — payer, procedure code, diagnosis code, billed amount, resubmit count, and MA 91 signature status (Signed ✓ or pending).
   - **Visit Notes** — the provider's SOAP note (subjective, objective, assessment, plan, entry, and birth notes). Unpopulated fields are omitted.
   - **Documents** — access and manage all documents related to the claim:
     - **Preview CMS 1500** — opens the completed CMS 1500 form in an inline modal (iframe on desktop, open-in-new-tab on mobile). Box 24J uses the doula's individual NPI; Box 33a uses the agency group NPI. A **Download PDF** button is available inside the modal.
     - **Audit Packet** — previews or downloads the full audit packet PDF (CMS 1500 + SOAP notes + eligibility + MA 91 + provider credentials).
     - **Source Image** — appears only when the provider scanned a source document (e.g., a handwritten SOAP note). Opens the image in a preview modal.
     - **Supporting Documents** — a list of documents the billing admin has uploaded to the claim. Each document shows its type label and a **Preview** button.
     - **Upload buttons** — `+ Prior Auth`, `+ Eligibility`, `+ EOB Received`, `+ Other`. Clicking any button opens a file picker (PDF, JPEG, or PNG, up to 20 MB). The file is stored and immediately appears in the supporting documents list.
   - **Submit to Availity ↗** — available when the claim is still in Pending Review. Submits electronically using the agency's shared Availity credentials.
   - **Log Manual Submission** — record that the claim was filed by another channel (paper, MCO portal, fax, phone). Choose Submitted / Paid / Denied, fill in paid amount or denial reason, and click **Save**. The claim status updates immediately.
4. The doula's visit page shows the updated status badge. Agency-assigned doulas cannot edit claim status themselves — all status changes go through the billing admin. They also cannot upload EOB remittance scans; that is handled exclusively by the billing admin.

The claim queue is active as soon as a doula is assigned to the agency, regardless of whether Availity credentials have been configured. Agencies that have not yet set up Availity can still handle claims manually using the **Log Manual Submission** action.

### Configuring Agency Availity Credentials

When a billing admin logs in, their sidebar shows **My Providers**, **Agency Claims**, and **Agency Settings**.

#### My Providers (`/billing-admin/providers`)

Shows the full provider roster for the billing admin's agency with enrollment progress and credential status.

**Roster table columns:** Name, Email, NPI, Deposit, a "Ready to bill / In progress / Not started" pill, and an expand toggle. Rows with any credential expiring within 60 days show an amber warning inline.

**Expanded row** (click any row to open): shows four stage cards (PCB Certification, NPPES / NPI Setup, PROMISe™ Enrollment, MCO Contracting), each with a ✓ / … / ○ badge, plus a credential expiry grid:

| Credential | Renewal cycle | Warning threshold |
|---|---|---|
| PCB Certification | 2 years | < 180 days |
| PROMISe™ Enrollment | 5 years | < 365 days |
| CAQH Attestation | 120 days | < 60 days |
| Liability Insurance | per policy | < 90 days |

Days remaining is color-coded: green (plenty of time), amber (approaching), red (expired or overdue).

**Invite New Providers** — below the roster is an invite section with the same two-tab interface (Enter Manually / Upload CSV) as the admin Invite Providers modal. Billing admins can enter providers row by row or upload a CSV with NPI and MCO contract data pre-populated. The results panel lists created vs. skipped entries with skip reasons.

**Enrollment Services** — each expanded provider row shows an enrollment management panel. Assigned services (flagged "Assigned by DoulaShield" by the platform admin) are always visible here, even if the agency has not purchased the Enrollment Tier. Billing admins can:

- **View assigned services** — services the platform admin has assigned appear automatically with an "Assigned by DoulaShield" indigo badge. Opening the provider row auto-expands the assigned service so the task list is immediately visible.
- **Mark tasks complete** — each task has a checkbox. Clicking it toggles between `complete` and `not_started`. The same validation rules apply as in the admin panel (e.g. training hours must be ≥ 24 before the `pcb_training_hours` task can be marked complete).
- **Save notes** — each incomplete task has a notes field and a Save button for tracking per-task context (surrogate dates, submission confirmations, etc.).
- **Start a new enrollment service** *(Enrollment Tier required)* — click "+ Start Service" to choose a stage (PCB Certification, NPPES/NPI Setup, PROMISe™ Enrollment, or MCO Contracting) and, if PCB, the pathway (Education & Training or Experienced). The same prerequisite checks as the admin workflow apply. This button is hidden unless the agency's Enrollment Tier is enabled.
- **Mark a stage complete** *(Enrollment Tier required)* — once every task in a service is checked complete, a "Mark [Stage] Complete →" prompt appears inside the expanded service panel. Clicking it opens a modal to record the required completion data: cert date for PCB, 10-digit NPI for NPPES, PROMISe™ enrollment date (plus optional PROMISe™ ID and CAQH ID) for Stage 2, or contracted date for MCO Contracting. On save, the provider's credential record is updated and the next stage is unlocked. A green completion banner then appears with a one-click "Start [Next Stage] →" shortcut so billing admins can move through the full pipeline (PCB → NPPES → Stage 2 → MCO Contracting) without leaving My Providers.

All enrollment actions are scoped to the billing admin's own agency — they cannot view or modify services belonging to providers in a different agency.

#### Weekly Compliance Summary Email

Every Monday morning, each billing admin with an active agency receives an automated compliance digest for their roster. The email subject is "Weekly Compliance Summary — Week of [date]" and lists all actionable items sorted by urgency:

- **Red** — credential expired (immediate action required)
- **Orange** — credential expiring soon (critical threshold: CAQH < 15 days, PCB < 30 days, PROMISe™ < 60 days, liability < 14 days)
- **Amber** — credential within warning threshold but not yet critical
- **Blue** — enrollment stage action needed (e.g. "NPI update pending", "PROMISe™ enrollment pending")

If all providers in the agency are fully current, no email is sent that week.

**Manual trigger (admin only):** `POST /admin/jobs/send-weekly-compliance` — available to platform admins for ad-hoc testing. Add `?dry_run=true` to get a count of emails that would be sent without actually sending them.

**Railway cron setup:** Add a cron service in Railway that runs every Monday at 08:00 UTC:
```
curl -X POST $BACKEND_URL/api/v1/internal/send-weekly-compliance \
  -H "X-Internal-Secret: $INTERNAL_SECRET"
```
Set `INTERNAL_SECRET` in the Railway environment variables for both the app and the cron service.

#### Agency Claims (`/billing-admin/claims`)

Shows the full claim queue for all providers assigned to the billing admin's agency. Each row displays Provider, Visit Type, Service Date, Status badge, Billed, Paid, Denial Reason, and Claim ID. Clicking a row expands an inline detail panel with the CMS 1500 billing fields, SOAP visit notes, MA 91 status, and a supporting documents section where the billing admin can upload prior authorizations, eligibility confirmations, EOBs, or other attachments.

**Date filter** — a row of preset pills at the top of the page (This Month, Last Month, Last 3 Months, Last 6 Months, Last 180 Days, Year to Date, Last Year, All Time, Custom) filters the claim list by `service_date` server-side. Selecting "Custom" reveals two date inputs for an arbitrary range. The stat cards (Total Claims, Total Billed, Total Paid, Paid / Denied) update to reflect whichever date range is active. The default on first load is All Time.

**Provider and status dropdowns** — apply on top of the date filter. Use these together to answer questions like "show me all denied claims this month for Provider X."

**Submitting claims** — claims in Pending Review status show a **Submit ↗** button. Clicking it sends the 837P transaction to Availity using the agency's stored credentials. The row status updates immediately. If Availity credentials are not yet configured, the submit button returns an error directing the billing admin to Agency Settings.

**Logging manual submissions** — for claims submitted outside Availity (paper CMS 1500, MCO portal), use **Log Manual Submission** to set the status to Submitted, Paid, or Denied with an optional paid amount, denial reason, and notes.

**Audit packet** — each expanded claim has a **Download Audit Packet** button that generates a bundled PDF containing the CMS 1500 image, SOAP notes, and MA 91 signature page — the standard documentation package for MCO audits.

#### Agency Settings (`/billing-admin/settings`)

The **Agency Settings** page lets the billing admin enter:

- **Availity NPI** — the 10-digit NPI used in Box 33a of all agency claims
- **Client ID** — the agency's Availity OAuth client ID
- **Client Secret** — the agency's Availity OAuth client secret (write-only; stored encrypted)

Once all three are saved, a **Connected ✓** badge appears and the claim review queue activates for all doulas assigned to the agency.

The billing admin can reach this page from the **Agency Settings** link in their sidebar.

### Admin View of Billing Admin Pages

Platform admins can view any agency's claim queue and settings directly — without logging in as the billing admin user. On the **Billing Providers** page, each agency row has two action links:

- **View Claims** — opens `/billing-admin/claims?bp_id=<agency-uuid>` showing that agency's full claim queue, including pending-review claims and their Submit ↗ buttons. The admin can submit claims on behalf of the agency using the agency's Availity credentials.
- **Settings** — opens `/billing-admin/settings?bp_id=<agency-uuid>` showing the agency's Availity NPI, Connected status, and credential update form.

An amber "**Viewing as admin: Agency Name**" banner appears at the top of both pages when accessed via `bp_id`, so it is clear you are in a cross-agency view. All API calls automatically pass the `bp_id` so the correct agency data is returned.

### The Billing Admin Role

When creating a user who will manage a billing provider entity:
1. In **Create Provider Account**, set **Role** to **Billing Admin**.
2. After account creation, assign the user to the appropriate billing provider via the **Billing Provider** column on the Users page.

Billing admins see only their own agency's claims and settings — they cannot access provider client records or admin pages. Their sidebar shows:

- **Agency Claims** — review and submit queued claims
- **Agency Settings** — configure Availity credentials and view agency info

When a new billing provider entity is created, any billing admin already linked to it receives an **agency onboarding email** confirming the agency name, Group NPI, and links to the Agency Claims and Agency Settings pages.

---

## Gmail Integration

DoulaShield connects to a shared Gmail account (`doulashield@gmail.com`) so all admins can see the same inbox and send emails from it. Whoever first completes the OAuth flow stores the tokens; every other admin uses those same tokens. Once connected, two surfaces become available:

- **Gmail inbox page** (`/admin/gmail` in the sidebar): shows your recent inbox with a search bar. Click any message row to expand and read the full body. Reply to any message or compose a new email directly from this page. Attachments appear as download buttons below the message body.
- **Lead edit panel — Emails section**: when you open a lead for editing, DoulaShield automatically fetches up to 10 Gmail threads involving the lead's email address. Click any thread to read the full message and download attachments.

### One-Time Google Cloud Setup

A developer must configure a Google Cloud project once before any admin can connect:

1. Go to [Google Cloud Console](https://console.cloud.google.com) → **APIs & Services** → **Library** → enable **Gmail API**.
2. **OAuth consent screen**: set to **External**. Under **Scopes** add both `https://www.googleapis.com/auth/gmail.readonly` and `https://www.googleapis.com/auth/gmail.send`. Under **Test users** add `doulashield@gmail.com` (required while the app is in testing mode).
3. **Credentials** → **Create Credentials** → **OAuth 2.0 Client ID** (Web application):
   - Under **Authorized redirect URIs** add: `https://your-backend.railway.app/api/v1/admin/gmail/callback`
4. Copy the **Client ID** and **Client Secret** into the backend Railway environment variables:
   ```
   GOOGLE_CLIENT_ID=<paste here>
   GOOGLE_CLIENT_SECRET=<paste here>
   ```
5. Run `alembic upgrade head` to apply migration 0052 (adds four Gmail columns to the `users` table).

### Setting Up the support@doulashield.com Alias (optional)

To have outgoing emails show `From: support@doulashield.com` instead of `doulashield@gmail.com`:

1. Sign into `doulashield@gmail.com` → **Settings → See all settings → Accounts and Import → Send mail as → Add another email address**.
2. Name: `DoulaShield Support`, Email: `support@doulashield.com`. Uncheck "Treat as an alias."
3. Gmail sends a verification code to `support@doulashield.com` — enter it to confirm.
4. Add `GMAIL_SEND_AS=support@doulashield.com` to the backend Railway environment variables.

If `GMAIL_SEND_AS` is left empty, emails go out as `doulashield@gmail.com`.

### Connecting the Shared Gmail Account

Any admin can authorize the shared account — only one needs to do it:

1. Go to **Gmail** in the admin sidebar.
2. Click **Connect Gmail** — you are redirected to Google's consent screen.
3. Sign in as `doulashield@gmail.com` and authorize read and send access.
4. You are redirected back to `/admin/gmail` and the inbox loads automatically.
5. All other admins now see the same inbox and can send from the same account without connecting again.

The connected email address appears at the top of the Gmail page.

**Re-authorizing after a scope upgrade:** If Gmail was previously connected with read-only access, you must disconnect and reconnect once to grant the send permission. Go to the Gmail page → Disconnect → Connect Gmail → authorize again.

### Using the Inbox

- **Search**: type any Gmail search query (sender, subject keywords, date ranges like `after:2025-01-01`) in the search bar and press Search. Click Clear to return to the full inbox.
- **Read a message**: click any row to expand it. The full email body, headers, and attachments load inline.
- **Download an attachment**: click the attachment button below the message body. The file downloads through the app — no separate Google login required.
- **Lead email history**: open any lead in the edit panel and scroll to the **Emails** section. It shows up to 10 threads involving that lead's email address.

### Composing and Replying

**Compose a new email**: click **Compose** in the top-right of the Gmail page. A modal opens with To, Subject, and Body fields. URLs typed in the body are automatically converted to clickable links in the recipient's inbox. Click **Attach files** to add PDFs, images, or other files. Click **Send** when ready.

**Reply to a message**: expand a message in the inbox, then click **Reply** below the message body. The modal pre-fills To and Subject (`Re: …`). Add your reply text and any attachments, then click **Send**. The reply is threaded to the original message in Gmail.

Outgoing emails are sent from `support@doulashield.com` (if configured) or `doulashield@gmail.com`.

### Disconnecting

Click **Disconnect** on the Gmail page. This clears the stored tokens for all admins at once. The Emails section disappears from lead panels, and Compose/Reply become unavailable, until someone reconnects. Disconnecting also attempts to revoke the token at Google so it can no longer be used.

---

## Admin-Only Settings

Two fields in **Settings** are visible only to admins:

**ZipZign API Key** — the shared API key for all telehealth MA 91 e-signature requests. Providers do not see this field. When saved, a **Connected ✓** badge appears on every provider's Settings page, and telehealth signature requests work for all providers automatically. Obtain the key from [zipzign.com](https://zipzign.com).

**Welcome email content** — the welcome email sent by **Create & Send Email** and **Send Welcome Email** uses a system template. The subject line automatically adjusts based on role:
- Provider accounts: "Welcome to DoulaShield — Your Account & Deposit Link"
- Admin accounts: "Welcome to DoulaShield — Your Account Details"

---

## Audit Logs

Go to **Audit Logs** in the sidebar. Every action that touches PHI, credentials, or system state is recorded here. Audit logs cannot be edited or deleted — the database enforces this at the rule level.

### What Is Logged

Every audit entry records: timestamp, user ID, action type, resource type, resource ID, IP address, and user agent. PHI never appears in the log body — only resource IDs (UUIDs).

Significant events include: login, MFA enrollment, patient record access, Medicaid ID reads, visit saves, signature collection, claim submission, claim resubmission, status checks, audit packet downloads, remittance fetches, password changes, escrow deductions, admin user management actions, and Stripe billing events.

### Medicaid Audit Packets

Each visit with a filed claim has a **📋 Download Audit Packet** button (visible to all users with access to the visit form). Clicking it downloads a single PDF assembling the cover/claim summary, member eligibility, full SOAP note, MA 91 signature, provider credentials, and the completed CMS 1500. Every download is logged as `GENERATE_AUDIT_PACKET`. When preparing for a PA Medicaid audit, you can pull the audit packet for any specific visit directly from the claim section of that visit's form.

### Filtering

Use the filter controls at the top of the Audit Logs page to narrow results by:
- **Action type** — e.g., `READ_MEDICAID_ID`, `SUBMIT_CLAIM`, `DEPOSIT_PAID`
- **User** — filter by provider email
- **Date range** — start and end date pickers

### Why Audit Logs Cannot Be Edited or Deleted

HIPAA requires an immutable audit trail. The database has a rule that blocks UPDATE and DELETE on the `audit_logs` table — even the service role cannot modify existing entries. Only INSERT is permitted. This means the log is a permanent record of every PHI access and system event.

---

## Reference: Audit Action Types

| Action | What triggered it | Resource type |
|---|---|---|
| `LOGIN` | Successful login | user |
| `MFA_ENROLL` | TOTP MFA enrolled | user |
| `REQUEST_PASSWORD_RESET` | Forgot-password flow initiated | user |
| `RESET_PASSWORD` | Password reset via email link | user |
| `UPDATE_PASSWORD` | Change-password form in Settings | user |
| `READ_MEDICAID_ID` | Provider viewed a patient's Medicaid ID | patient |
| `CREATE_PATIENT` | New client added | patient |
| `UPDATE_PATIENT` | Client profile edited | patient |
| `UPSERT_VISIT` | Visit form saved | visit |
| `SCAN_MEDICAID_CARD` | Medicaid card OCR scan | patient |
| `SCAN_HANDBOOK_PAGE` | Handbook page OCR scan | visit |
| `TRANSLATE_SOAP_NOTE` | AI clinical draft generated | patient |
| `SIGN_MA91_IN_PERSON` | In-person canvas signature saved | visit |
| `REQUEST_TELEHEALTH_MA91` | ZipZign signature request sent | visit |
| `MA91_WEBHOOK_RECEIVED` | ZipZign webhook (signed or declined) | visit |
| `SUBMIT_CLAIM` | Claim submitted to Availity | claim |
| `CHECK_CLAIM_STATUS` | Availity status refreshed | claim |
| `LOG_MANUAL_CLAIM` | Manual claim status recorded | claim |
| `GENERATE_CMS1500` | CMS 1500 PDF downloaded | claim |
| `FETCH_REMITTANCES` | Remittance fetch from Availity | user |
| `PARTNER_TRANSFER` | Stripe transfer to revenue-share partner | user |
| `CHECK_ELIGIBILITY` | Medicaid eligibility check via Availity | patient |
| `UPDATE_PROVIDER_SETTINGS` | Settings page saved | user |
| `DOWNLOAD_DOCUMENT_IMAGE` | Signed URL issued for stored image | patient |
| `CREATE_AND_INVITE_PROVIDER` | Admin created provider account and sent welcome email | user |
| `CREATE_PROVIDER_ACCOUNT_ONLY` | Admin created account without email | user |
| `SEND_WELCOME_EMAIL` | Admin resent welcome email | user |
| `START_SUBSCRIPTION` | Monthly subscription started | user |
| `DEPOSIT_PAID` | Stripe deposit webhook confirmed | user |
| `MANUAL_CUSTOMER_LINK` | Admin linked Stripe customer ID manually | user |
| `ESCROW_DEDUCTION` | Automatic escrow charge from remittance | user |
| `GENERATE_AUDIT_PACKET` | Medicaid audit packet PDF downloaded | claim |
| `RESUBMIT_CLAIM` | Denied claim resubmitted to Availity or status reset | claim |
| `CREATE_BILLING_PROVIDER` | Admin created a new billing provider entity | user |
| `UPDATE_BILLING_PROVIDER` | Admin updated a billing provider entity | user |
| `SUBMIT_CLAIM_TO_QUEUE` | Provider claim routed to agency pending-review queue | claim |
| `UPDATE_AGENCY_AVAILITY` | Billing admin saved agency Availity credentials | user |
| `SUBMIT_AGENCY_CLAIM` | Billing admin submitted a queued claim to Availity using agency credentials | claim |
| `ASSIGN_BILLING_PROVIDER` | Admin assigned a provider to a billing agency (individual subscription cancelled if active) | user |
| `ENROLLMENT_SERVICE_CREATED` | Admin created an enrollment service (any stage) for a provider | user |
| `PCB_CERTIFICATION_COMPLETE` | Admin recorded PCB certificate date; provider's pcb_last_certified_on updated | user |
| `ENROLLMENT_STAGE2_COMPLETE` | Admin completed Stage 2; provider's promise_last_enrolled_on and liability_insurance_expires_on updated | user |
| `ENROLLMENT_STAGE3_COMPLETE` | Admin completed Stage 3 MCO contracting | user |
