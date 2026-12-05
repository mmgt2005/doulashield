from __future__ import annotations

import asyncio

import resend

from app.core.config import settings


def _configured() -> bool:
    return bool(settings.RESEND_API_KEY)


async def send_welcome_and_deposit(
    provider_email: str,
    provider_name: str,
    temp_password: str,
    checkout_url: str | None,
    frontend_origin: str,
    role: str = "provider",
) -> None:
    """Sends a combined welcome email with login credentials and (for providers) the $99 deposit link."""
    if not _configured():
        raise RuntimeError("Email not configured — set RESEND_API_KEY")
    resend.api_key = settings.RESEND_API_KEY

    is_admin = role == "admin"
    subject = (
        "Welcome to DoulaShield — Your Account Details"
        if is_admin or not checkout_url
        else "Welcome to DoulaShield — Your Account & Deposit Link"
    )
    account_label = "account" if is_admin else "provider account"

    deposit_section = ""
    if checkout_url:
        deposit_section = f"""
  <p style="margin-top:24px;">To complete your enrollment, please pay the <strong>$99 credentialing deposit</strong>:</p>
  <p style="margin: 20px 0;">
    <a href="{checkout_url}"
       style="background:#2563eb;color:#fff;padding:12px 24px;border-radius:6px;
              text-decoration:none;font-weight:600;font-size:15px;">
      Pay $99 Deposit &rarr;
    </a>
  </p>
  <p style="color:#6b7280;font-size:13px;">This link expires in 24&nbsp;hours.</p>"""

    await asyncio.to_thread(
        resend.Emails.send,
        {
            "from": settings.EMAIL_FROM,
            "to": [provider_email],
            "subject": subject,
            "html": f"""
<!DOCTYPE html>
<html>
<body style="font-family: sans-serif; color: #1a1a1a; max-width: 480px; margin: 0 auto; padding: 24px;">
  <p style="font-size: 16px;">Hi {provider_name},</p>
  <p>Your DoulaShield {account_label} has been created. Here are your login details:</p>
  <table style="margin:16px 0;border-collapse:collapse;">
    <tr>
      <td style="padding:4px 12px 4px 0;font-size:13px;color:#6b7280;">Email</td>
      <td style="padding:4px 0;font-size:13px;font-weight:600;">{provider_email}</td>
    </tr>
    <tr>
      <td style="padding:4px 12px 4px 0;font-size:13px;color:#6b7280;">Password</td>
      <td style="padding:4px 0;font-size:13px;font-weight:600;font-family:monospace;">{temp_password}</td>
    </tr>
  </table>
  <p style="color:#6b7280;font-size:13px;">
    Please <a href="{frontend_origin}/login" style="color:#2563eb;">log in</a> and change your password
    from the Settings page.
  </p>
  {deposit_section}
  <hr style="border:none;border-top:1px solid #e5e7eb;margin:24px 0;">
  <p style="color:#9ca3af;font-size:12px;">The DoulaShield Team</p>
</body>
</html>
""",
        },
    )


async def send_walkthrough_email(provider_email: str, provider_name: str, frontend_origin: str) -> None:
    """Sent automatically when an admin enables demo mode for a provider."""
    if not _configured():
        raise RuntimeError("Email not configured — set RESEND_API_KEY")
    resend.api_key = settings.RESEND_API_KEY

    await asyncio.to_thread(
        resend.Emails.send,
        {
            "from": settings.EMAIL_FROM,
            "to": [provider_email],
            "subject": "Your DoulaShield Walkthrough Guide",
            "html": f"""
<!DOCTYPE html>
<html>
<body style="font-family: sans-serif; color: #1a1a1a; max-width: 600px; margin: 0 auto; padding: 24px;">
  <p style="font-size: 16px;">Hi {provider_name},</p>
  <p>Your DoulaShield account is in <strong>Demo Mode</strong>. You can practice the full billing
  workflow below — nothing will be sent to Availity while demo mode is on. When you're ready to go
  live, your admin will disable demo mode.</p>
  <p style="margin:0;"><a href="{frontend_origin}/login" style="color:#2563eb;">Log in to DoulaShield &rarr;</a></p>

  <h2 style="font-size:14px;font-weight:600;color:#374151;margin-top:28px;margin-bottom:8px;text-transform:uppercase;letter-spacing:.05em;">Workflow Steps</h2>
  <ol style="padding-left:20px;margin:0;line-height:1.9;font-size:14px;color:#374151;">
    <li><strong>Add a client</strong> — Clients &rarr; Add Client. Use any name from the table below.</li>
    <li><strong>Document a visit</strong> — Open the client &rarr; click a visit type (e.g. Prenatal 1) &rarr; Start Visit &rarr; End Visit &rarr; fill in SOAP notes.</li>
    <li><strong>Collect MA&nbsp;91 signature</strong> — Click &ldquo;Collect MA&nbsp;91 Signature&rdquo; and sign on-screen, or test ZipZign by sending to your own email.</li>
    <li><strong>Submit claim</strong> — Click &ldquo;Submit Claim.&rdquo; <strong>Demo Mode is on</strong>&mdash;the submission is simulated. No real claim goes to Availity. Status shows as Processing.</li>
    <li><strong>Explore Reports &amp; Audit Packet</strong> — Go to Reports to see the claim. Open the visit and click &ldquo;Download Audit Packet&rdquo; to see the full 7-section PDF.</li>
    <li><strong>Log payment (EOB)</strong> — When payment arrives, go to Reports &rarr; Scan Remittance / EOB &rarr; upload the payment document to mark the claim as paid.</li>
  </ol>

  <h2 style="font-size:14px;font-weight:600;color:#374151;margin-top:28px;margin-bottom:8px;text-transform:uppercase;letter-spacing:.05em;">Sample SOAP Notes (Prenatal 1)</h2>
  <table style="font-size:13px;border-collapse:collapse;width:100%;">
    <tr><td style="padding:3px 12px 3px 0;color:#6b7280;white-space:nowrap;vertical-align:top;">Subjective</td><td style="padding:3px 0;color:#111827;">First doula visit at 12 weeks. Morning sickness improving. Client interested in natural birth and breastfeeding support.</td></tr>
    <tr><td style="padding:3px 12px 3px 0;color:#6b7280;vertical-align:top;">Objective</td><td style="padding:3px 0;color:#111827;">BP 118/72. Client alert and engaged. Reviewed birth preferences and prenatal nutrition.</td></tr>
    <tr><td style="padding:3px 12px 3px 0;color:#6b7280;vertical-align:top;">Assessment</td><td style="padding:3px 0;color:#111827;">Low-risk pregnancy at 12 weeks progressing normally.</td></tr>
    <tr><td style="padding:3px 12px 3px 0;color:#6b7280;vertical-align:top;">Plan</td><td style="padding:3px 0;color:#111827;">Provide birth education materials. Schedule Prenatal 2 at 20 weeks. Follow up on iron levels.</td></tr>
  </table>

  <h2 style="font-size:14px;font-weight:600;color:#374151;margin-top:28px;margin-bottom:8px;text-transform:uppercase;letter-spacing:.05em;">10 Sample Patients</h2>
  <p style="font-size:12px;color:#6b7280;margin:0 0 8px;">Use any of these when adding clients. Referring NPI 9999999999 is a placeholder.</p>
  <table style="font-size:12px;border-collapse:collapse;width:100%;">
    <thead>
      <tr style="background:#f9fafb;">
        <th style="padding:6px 8px;text-align:left;border-bottom:1px solid #e5e7eb;color:#6b7280;">#</th>
        <th style="padding:6px 8px;text-align:left;border-bottom:1px solid #e5e7eb;color:#6b7280;">Name</th>
        <th style="padding:6px 8px;text-align:left;border-bottom:1px solid #e5e7eb;color:#6b7280;">Medicaid ID</th>
        <th style="padding:6px 8px;text-align:left;border-bottom:1px solid #e5e7eb;color:#6b7280;">MCO</th>
        <th style="padding:6px 8px;text-align:left;border-bottom:1px solid #e5e7eb;color:#6b7280;">DOB</th>
      </tr>
    </thead>
    <tbody>
      <tr><td style="padding:5px 8px;border-bottom:1px solid #f3f4f6;">1</td><td style="padding:5px 8px;border-bottom:1px solid #f3f4f6;">Jane Sample</td><td style="padding:5px 8px;border-bottom:1px solid #f3f4f6;font-family:monospace;">1234567890</td><td style="padding:5px 8px;border-bottom:1px solid #f3f4f6;">AmeriHealth Caritas</td><td style="padding:5px 8px;border-bottom:1px solid #f3f4f6;">01/15/1992</td></tr>
      <tr style="background:#f9fafb;"><td style="padding:5px 8px;border-bottom:1px solid #f3f4f6;">2</td><td style="padding:5px 8px;border-bottom:1px solid #f3f4f6;">Maria Rodriguez</td><td style="padding:5px 8px;border-bottom:1px solid #f3f4f6;font-family:monospace;">2345678901</td><td style="padding:5px 8px;border-bottom:1px solid #f3f4f6;">UPMC For You</td><td style="padding:5px 8px;border-bottom:1px solid #f3f4f6;">11/22/1988</td></tr>
      <tr><td style="padding:5px 8px;border-bottom:1px solid #f3f4f6;">3</td><td style="padding:5px 8px;border-bottom:1px solid #f3f4f6;">Ashley Williams</td><td style="padding:5px 8px;border-bottom:1px solid #f3f4f6;font-family:monospace;">3456789012</td><td style="padding:5px 8px;border-bottom:1px solid #f3f4f6;">Keystone First</td><td style="padding:5px 8px;border-bottom:1px solid #f3f4f6;">07/08/1995</td></tr>
      <tr style="background:#f9fafb;"><td style="padding:5px 8px;border-bottom:1px solid #f3f4f6;">4</td><td style="padding:5px 8px;border-bottom:1px solid #f3f4f6;">Sarah Johnson</td><td style="padding:5px 8px;border-bottom:1px solid #f3f4f6;font-family:monospace;">4567890123</td><td style="padding:5px 8px;border-bottom:1px solid #f3f4f6;">Geisinger Health Plan</td><td style="padding:5px 8px;border-bottom:1px solid #f3f4f6;">03/30/1990</td></tr>
      <tr><td style="padding:5px 8px;border-bottom:1px solid #f3f4f6;">5</td><td style="padding:5px 8px;border-bottom:1px solid #f3f4f6;">Emily Davis</td><td style="padding:5px 8px;border-bottom:1px solid #f3f4f6;font-family:monospace;">5678901234</td><td style="padding:5px 8px;border-bottom:1px solid #f3f4f6;">Aetna Better Health</td><td style="padding:5px 8px;border-bottom:1px solid #f3f4f6;">09/12/1993</td></tr>
      <tr style="background:#f9fafb;"><td style="padding:5px 8px;border-bottom:1px solid #f3f4f6;">6</td><td style="padding:5px 8px;border-bottom:1px solid #f3f4f6;">Destiny Brown</td><td style="padding:5px 8px;border-bottom:1px solid #f3f4f6;font-family:monospace;">6789012345</td><td style="padding:5px 8px;border-bottom:1px solid #f3f4f6;">Health Partners Plans</td><td style="padding:5px 8px;border-bottom:1px solid #f3f4f6;">05/05/1997</td></tr>
      <tr><td style="padding:5px 8px;border-bottom:1px solid #f3f4f6;">7</td><td style="padding:5px 8px;border-bottom:1px solid #f3f4f6;">Tamara Wilson</td><td style="padding:5px 8px;border-bottom:1px solid #f3f4f6;font-family:monospace;">7890123456</td><td style="padding:5px 8px;border-bottom:1px solid #f3f4f6;">Highmark Wholecare</td><td style="padding:5px 8px;border-bottom:1px solid #f3f4f6;">12/28/1991</td></tr>
      <tr style="background:#f9fafb;"><td style="padding:5px 8px;border-bottom:1px solid #f3f4f6;">8</td><td style="padding:5px 8px;border-bottom:1px solid #f3f4f6;">Keisha Moore</td><td style="padding:5px 8px;border-bottom:1px solid #f3f4f6;font-family:monospace;">8901234567</td><td style="padding:5px 8px;border-bottom:1px solid #f3f4f6;">UnitedHealthcare Community Plan</td><td style="padding:5px 8px;border-bottom:1px solid #f3f4f6;">02/14/1986</td></tr>
      <tr><td style="padding:5px 8px;border-bottom:1px solid #f3f4f6;">9</td><td style="padding:5px 8px;border-bottom:1px solid #f3f4f6;">Brianna Taylor</td><td style="padding:5px 8px;border-bottom:1px solid #f3f4f6;font-family:monospace;">9012345678</td><td style="padding:5px 8px;border-bottom:1px solid #f3f4f6;">FFS</td><td style="padding:5px 8px;border-bottom:1px solid #f3f4f6;">08/22/1994</td></tr>
      <tr style="background:#f9fafb;"><td style="padding:5px 8px;">10</td><td style="padding:5px 8px;">Jasmine Anderson</td><td style="padding:5px 8px;font-family:monospace;">0123456789</td><td style="padding:5px 8px;">AmeriHealth Caritas</td><td style="padding:5px 8px;">06/11/1989</td></tr>
    </tbody>
  </table>
  <p style="font-size:12px;color:#6b7280;margin-top:8px;">All addresses: use any Philadelphia-area address. Referring NPI: 9999999999.</p>

  <hr style="border:none;border-top:1px solid #e5e7eb;margin:28px 0;">
  <p style="color:#9ca3af;font-size:12px;">The DoulaShield Team</p>
</body>
</html>
""",
        },
    )


async def send_password_reset_email(email: str, name: str, reset_url: str) -> None:
    if not _configured():
        raise RuntimeError("Email not configured — set RESEND_API_KEY")
    resend.api_key = settings.RESEND_API_KEY
    await asyncio.to_thread(
        resend.Emails.send,
        {
            "from": settings.EMAIL_FROM,
            "to": [email],
            "subject": "Reset your DoulaShield password",
            "html": f"""
<!DOCTYPE html>
<html>
<body style="font-family: sans-serif; color: #1a1a1a; max-width: 480px; margin: 0 auto; padding: 24px;">
  <p style="font-size: 16px;">Hi {name},</p>
  <p>We received a request to reset your DoulaShield password. Click the button below to set a new one.
  This link expires in <strong>1 hour</strong>.</p>
  <p style="margin: 28px 0;">
    <a href="{reset_url}"
       style="background:#2563eb;color:#fff;padding:12px 24px;border-radius:6px;
              text-decoration:none;font-weight:600;font-size:15px;">
      Reset Password &rarr;
    </a>
  </p>
  <p style="color:#6b7280;font-size:13px;">
    If you didn&rsquo;t request this, you can safely ignore this email &mdash; your password won&rsquo;t change.
  </p>
  <hr style="border:none;border-top:1px solid #e5e7eb;margin:24px 0;">
  <p style="color:#9ca3af;font-size:12px;">The DoulaShield Team</p>
</body>
</html>
""",
        },
    )


async def send_caqh_reminder_email(
    provider_email: str,
    provider_name: str,
    days_remaining: int,
) -> None:
    """Sends a CAQH re-attestation reminder. days_remaining <= 0 means overdue."""
    if not _configured():
        return
    resend.api_key = settings.RESEND_API_KEY

    abs_days = abs(days_remaining)
    day_word = "day" if abs_days == 1 else "days"

    if days_remaining <= 0:
        subject = "CAQH attestation overdue — action required"
        urgency_text = (
            f"Your CAQH ProView attestation expired <strong>{abs_days} {day_word} ago</strong>. "
            "MCOs may begin removing you from their provider directories, which will block claim reimbursement."
        )
        cta_color = "#dc2626"
    else:
        subject = f"CAQH attestation due in {days_remaining} {day_word}"
        urgency_text = (
            f"Your CAQH ProView attestation expires in <strong>{days_remaining} {day_word}</strong>. "
            "Re-attesting on time keeps you enrolled in MCO directories and ensures uninterrupted billing."
        )
        cta_color = "#d97706" if days_remaining <= 7 else "#2563eb"

    await asyncio.to_thread(
        resend.Emails.send,
        {
            "from": settings.EMAIL_FROM,
            "to": [provider_email],
            "subject": subject,
            "html": f"""
<!DOCTYPE html>
<html>
<body style="font-family: sans-serif; color: #1a1a1a; max-width: 480px; margin: 0 auto; padding: 24px;">
  <p style="font-size: 16px;">Hi {provider_name},</p>
  <p>{urgency_text}</p>
  <p style="margin: 28px 0; display: flex; gap: 12px; flex-wrap: wrap;">
    <a href="https://proview.caqh.org"
       style="background:{cta_color};color:#fff;padding:12px 24px;border-radius:6px;
              text-decoration:none;font-weight:600;font-size:15px;display:inline-block;">
      Re-attest on CAQH ProView &rarr;
    </a>
    <a href="{settings.FRONTEND_ORIGIN}/settings"
       style="background:#f3f4f6;color:#374151;padding:12px 24px;border-radius:6px;
              text-decoration:none;font-weight:600;font-size:15px;display:inline-block;border:1px solid #d1d5db;">
      Update in DoulaShield
    </a>
  </p>
  <p style="color:#6b7280;font-size:13px;">
    After re-attesting on CAQH ProView, update your "Last attested on" date in DoulaShield Settings
    so your 90-day clock resets.
  </p>
  <hr style="border:none;border-top:1px solid #e5e7eb;margin:24px 0;">
  <p style="color:#9ca3af;font-size:12px;">The DoulaShield Team</p>
</body>
</html>
""",
        },
    )


async def send_promise_reminder_email(
    provider_email: str,
    provider_name: str,
    days_remaining: int,
) -> None:
    """Sends a PROMISe™ re-enrollment reminder. days_remaining <= 0 means overdue."""
    if not _configured():
        return
    resend.api_key = settings.RESEND_API_KEY

    abs_days = abs(days_remaining)
    day_word = "day" if abs_days == 1 else "days"

    if days_remaining <= 0:
        subject = "PROMISe™ re-enrollment overdue — action required"
        urgency_text = (
            f"Your PA DHS PROMISe™ provider enrollment expired <strong>{abs_days} {day_word} ago</strong>. "
            "You may lose FFS billing privileges until re-enrollment is completed."
        )
        cta_color = "#dc2626"
    else:
        subject = f"PROMISe™ re-enrollment due in {days_remaining} {day_word}"
        urgency_text = (
            f"Your PA DHS PROMISe™ provider enrollment expires in <strong>{days_remaining} {day_word}</strong>. "
            "Re-enrolling on time preserves your FFS billing privileges and avoids a lapse in reimbursement."
        )
        cta_color = "#d97706" if days_remaining <= 30 else "#2563eb"

    await asyncio.to_thread(
        resend.Emails.send,
        {
            "from": settings.EMAIL_FROM,
            "to": [provider_email],
            "subject": subject,
            "html": f"""
<!DOCTYPE html>
<html>
<body style="font-family: sans-serif; color: #1a1a1a; max-width: 480px; margin: 0 auto; padding: 24px;">
  <p style="font-size: 16px;">Hi {provider_name},</p>
  <p>{urgency_text}</p>
  <p style="margin: 28px 0; display: flex; gap: 12px; flex-wrap: wrap;">
    <a href="https://promise.dhs.pa.gov"
       style="background:{cta_color};color:#fff;padding:12px 24px;border-radius:6px;
              text-decoration:none;font-weight:600;font-size:15px;display:inline-block;">
      Re-enroll on PROMISe&trade; &rarr;
    </a>
    <a href="{settings.FRONTEND_ORIGIN}/settings"
       style="background:#f3f4f6;color:#374151;padding:12px 24px;border-radius:6px;
              text-decoration:none;font-weight:600;font-size:15px;display:inline-block;border:1px solid #d1d5db;">
      Update in DoulaShield
    </a>
  </p>
  <p style="color:#6b7280;font-size:13px;">
    After completing re-enrollment on PROMISe&trade;, update your "Last enrolled on" date in
    DoulaShield Settings so your 5-year clock resets.
  </p>
  <hr style="border:none;border-top:1px solid #e5e7eb;margin:24px 0;">
  <p style="color:#9ca3af;font-size:12px;">The DoulaShield Team</p>
</body>
</html>
""",
        },
    )


async def send_pcb_reminder_email(
    provider_email: str,
    provider_name: str,
    days_remaining: int,
) -> None:
    """Sends a PCB Perinatal Certification renewal reminder. days_remaining <= 0 means overdue."""
    if not _configured():
        return
    resend.api_key = settings.RESEND_API_KEY

    abs_days = abs(days_remaining)
    day_word = "day" if abs_days == 1 else "days"

    if days_remaining <= 0:
        subject = "PCB Perinatal Certification expired — renewal required"
        urgency_text = (
            f"Your PA Certification Board (PCB) Perinatal Certification expired "
            f"<strong>{abs_days} {day_word} ago</strong>. "
            "Renew immediately to maintain your certified doula credentials."
        )
        cta_color = "#dc2626"
    else:
        subject = f"PCB Perinatal Certification renewal due in {days_remaining} {day_word}"
        urgency_text = (
            f"Your PA Certification Board (PCB) Perinatal Certification expires in "
            f"<strong>{days_remaining} {day_word}</strong>. "
            "Renewing on time ensures your certification remains current."
        )
        cta_color = "#d97706" if days_remaining <= 14 else "#2563eb"

    await asyncio.to_thread(
        resend.Emails.send,
        {
            "from": settings.EMAIL_FROM,
            "to": [provider_email],
            "subject": subject,
            "html": f"""
<!DOCTYPE html>
<html>
<body style="font-family: sans-serif; color: #1a1a1a; max-width: 480px; margin: 0 auto; padding: 24px;">
  <p style="font-size: 16px;">Hi {provider_name},</p>
  <p>{urgency_text}</p>
  <p style="margin: 28px 0; display: flex; gap: 12px; flex-wrap: wrap;">
    <a href="https://www.pacertboard.org"
       style="background:{cta_color};color:#fff;padding:12px 24px;border-radius:6px;
              text-decoration:none;font-weight:600;font-size:15px;display:inline-block;">
      Renew on PA Cert Board &rarr;
    </a>
    <a href="{settings.FRONTEND_ORIGIN}/settings"
       style="background:#f3f4f6;color:#374151;padding:12px 24px;border-radius:6px;
              text-decoration:none;font-weight:600;font-size:15px;display:inline-block;border:1px solid #d1d5db;">
      Update in DoulaShield
    </a>
  </p>
  <p style="color:#6b7280;font-size:13px;">
    After renewing, update your "Last certified on" date in DoulaShield Settings so your 2-year clock resets.
  </p>
  <hr style="border:none;border-top:1px solid #e5e7eb;margin:24px 0;">
  <p style="color:#9ca3af;font-size:12px;">The DoulaShield Team</p>
</body>
</html>
""",
        },
    )


async def send_liability_reminder_email(
    provider_email: str,
    provider_name: str,
    days_remaining: int,
) -> None:
    """Sends a liability insurance expiry reminder. days_remaining <= 0 means expired."""
    if not _configured():
        return
    resend.api_key = settings.RESEND_API_KEY

    abs_days = abs(days_remaining)
    day_word = "day" if abs_days == 1 else "days"

    if days_remaining <= 0:
        subject = "Liability insurance expired — renew immediately"
        urgency_text = (
            f"Your professional liability insurance expired <strong>{abs_days} {day_word} ago</strong>. "
            "You may not be covered for client visits until you renew your policy."
        )
        cta_color = "#dc2626"
    else:
        subject = f"Liability insurance expires in {days_remaining} {day_word}"
        urgency_text = (
            f"Your professional liability insurance expires in <strong>{days_remaining} {day_word}</strong>. "
            "Renew your policy before the expiration date to maintain continuous coverage for client visits."
        )
        cta_color = "#d97706" if days_remaining <= 7 else "#2563eb"

    await asyncio.to_thread(
        resend.Emails.send,
        {
            "from": settings.EMAIL_FROM,
            "to": [provider_email],
            "subject": subject,
            "html": f"""
<!DOCTYPE html>
<html>
<body style="font-family: sans-serif; color: #1a1a1a; max-width: 480px; margin: 0 auto; padding: 24px;">
  <p style="font-size: 16px;">Hi {provider_name},</p>
  <p>{urgency_text}</p>
  <p style="margin: 28px 0;">
    <a href="{settings.FRONTEND_ORIGIN}/settings"
       style="background:{cta_color};color:#fff;padding:12px 24px;border-radius:6px;
              text-decoration:none;font-weight:600;font-size:15px;display:inline-block;">
      Update Expiry Date in DoulaShield &rarr;
    </a>
  </p>
  <p style="color:#6b7280;font-size:13px;">
    After renewing your policy, update the expiration date in DoulaShield Settings and upload your
    new Declarations Page for your records.
  </p>
  <hr style="border:none;border-top:1px solid #e5e7eb;margin:24px 0;">
  <p style="color:#9ca3af;font-size:12px;">The DoulaShield Team</p>
</body>
</html>
""",
        },
    )


async def send_ma589_reminder_email(
    provider_email: str,
    provider_name: str,
    patient_name: str,
) -> None:
    """Notifies a provider that a patient is missing a signed MA 589 form."""
    if not _configured():
        return
    resend.api_key = settings.RESEND_API_KEY

    await asyncio.to_thread(
        resend.Emails.send,
        {
            "from": settings.EMAIL_FROM,
            "to": [provider_email],
            "subject": f"MA 589 required for {patient_name}",
            "html": f"""
<!DOCTYPE html>
<html>
<body style="font-family: sans-serif; color: #1a1a1a; max-width: 480px; margin: 0 auto; padding: 24px;">
  <p style="font-size: 16px;">Hi {provider_name},</p>
  <p>A prenatal visit has been documented for <strong>{patient_name}</strong>, but no signed
  <strong>MA 589 Medical Assistance Physician Certification</strong> has been recorded for this patient.</p>
  <p>Pennsylvania Medicaid requires a completed MA 589 before doula services can be billed. Please
  obtain and scan the signed form as soon as possible to avoid claim denial.</p>
  <p style="margin: 28px 0;">
    <a href="{settings.FRONTEND_ORIGIN}/clients"
       style="background:#2563eb;color:#fff;padding:12px 24px;border-radius:6px;
              text-decoration:none;font-weight:600;font-size:15px;display:inline-block;">
      View Client in DoulaShield &rarr;
    </a>
  </p>
  <p style="color:#6b7280;font-size:13px;">
    Once you have the signed form, open the Prenatal 1 visit and scan the MA 589 to record the date.
  </p>
  <hr style="border:none;border-top:1px solid #e5e7eb;margin:24px 0;">
  <p style="color:#9ca3af;font-size:12px;">The DoulaShield Team</p>
</body>
</html>
""",
        },
    )


async def send_claim_deadline_email(
    provider_email: str,
    provider_name: str,
    patient_initials: str,
    visit_type: str,
    service_date: str,
    days_remaining: int,
    deadline_type: str,
) -> None:
    """Sends a PA Medicaid claim filing deadline reminder.
    deadline_type: 'initial' (180-day), 'corrected' (365-day), or 'secondary' (60-day from EOB).
    days_remaining <= 0 means the deadline has passed.
    """
    if not _configured():
        return
    resend.api_key = settings.RESEND_API_KEY

    abs_days = abs(days_remaining)
    day_word = "day" if abs_days == 1 else "days"

    if deadline_type == "secondary":
        deadline_days = 60
        deadline_label = "secondary claim (60 days from EOB)"
    elif deadline_type == "corrected":
        deadline_days = 365
        deadline_label = "corrected claim (365-day limit)"
    else:
        deadline_days = 180
        deadline_label = "initial claim (180-day PA Medicaid limit)"

    is_best_practice_nudge = deadline_type == "initial" and days_remaining == 150

    if days_remaining <= 0:
        if deadline_type == "secondary":
            subject = f"Secondary claim filing deadline passed — {abs_days} {day_word} overdue"
        elif deadline_type == "corrected":
            subject = f"Corrected claim filing deadline passed — {abs_days} {day_word} overdue"
        else:
            subject = f"PA Medicaid claim filing deadline passed — {abs_days} {day_word} overdue"
        urgency_text = (
            f"The {deadline_label} for visit <strong>{visit_type}</strong> (patient {patient_initials}, "
            f"service date {service_date}) passed <strong>{abs_days} {day_word} ago</strong>. "
            "This claim may no longer be reimbursable. Contact PA Medicaid immediately if you believe "
            "an exception applies."
        )
        cta_color = "#dc2626"
    elif is_best_practice_nudge:
        subject = "Reminder: PA Medicaid recommends filing claims within 30 days of service"
        urgency_text = (
            f"It has been 30 days since the service date ({service_date}) for visit "
            f"<strong>{visit_type}</strong> (patient {patient_initials}). "
            "PA Medicaid recommends filing within 30 days, though the hard deadline is "
            f"<strong>{deadline_days} days</strong> from service date. File now to avoid delays."
        )
        cta_color = "#2563eb"
    else:
        if deadline_type == "secondary":
            subject = f"Secondary claim due in {days_remaining} {day_word} — 60-day EOB window"
        elif deadline_type == "corrected":
            subject = f"Corrected claim due in {days_remaining} {day_word} — file before deadline"
        else:
            subject = f"PA Medicaid claim due in {days_remaining} {day_word} — file to avoid forfeiture"
        urgency_text = (
            f"The {deadline_label} for visit <strong>{visit_type}</strong> (patient {patient_initials}, "
            f"service date {service_date}) expires in <strong>{days_remaining} {day_word}</strong>. "
            "File this claim now to ensure reimbursement."
        )
        cta_color = "#dc2626" if days_remaining <= 7 else ("#d97706" if days_remaining <= 30 else "#2563eb")

    await asyncio.to_thread(
        resend.Emails.send,
        {
            "from": settings.EMAIL_FROM,
            "to": [provider_email],
            "subject": subject,
            "html": f"""
<!DOCTYPE html>
<html>
<body style="font-family: sans-serif; color: #1a1a1a; max-width: 480px; margin: 0 auto; padding: 24px;">
  <p style="font-size: 16px;">Hi {provider_name},</p>
  <p>{urgency_text}</p>
  <p style="margin: 28px 0;">
    <a href="{settings.FRONTEND_ORIGIN}/clients"
       style="background:{cta_color};color:#fff;padding:12px 24px;border-radius:6px;
              text-decoration:none;font-weight:600;font-size:15px;display:inline-block;">
      View Claims in DoulaShield &rarr;
    </a>
  </p>
  <p style="color:#6b7280;font-size:13px;">
    Open the client&rsquo;s visit page in DoulaShield to submit or resubmit the claim. For manual MCOs
    (UPMC, HPP, FFS), download the CMS 1500 and submit through the payer&rsquo;s portal.
  </p>
  <hr style="border:none;border-top:1px solid #e5e7eb;margin:24px 0;">
  <p style="color:#9ca3af;font-size:12px;">The DoulaShield Team</p>
</body>
</html>
""",
        },
    )


async def send_filing_deadline_reminder_email(
    provider_email: str,
    provider_name: str,
    patient_name: str,
    days_remaining: int,
    service_date: str,
    claim_url: str,
) -> None:
    """Sends a timely-filing deadline reminder. days_remaining <= 0 means overdue."""
    if not _configured():
        return
    resend.api_key = settings.RESEND_API_KEY

    abs_days = abs(days_remaining)
    day_word = "day" if abs_days == 1 else "days"

    if days_remaining <= 0:
        subject = "Claim filing deadline overdue — action required"
        urgency_text = (
            f"The timely-filing deadline for <strong>{patient_name}</strong> "
            f"(service date {service_date}) passed <strong>{abs_days} {day_word} ago</strong>. "
            "This claim may no longer be reimbursable."
        )
        cta_color = "#dc2626"
    else:
        subject = f"Claim filing deadline in {days_remaining} {day_word}"
        urgency_text = (
            f"The timely-filing deadline for <strong>{patient_name}</strong> "
            f"(service date {service_date}) is in <strong>{days_remaining} {day_word}</strong>. "
            "Submit or resubmit the claim before the deadline to ensure reimbursement."
        )
        cta_color = "#d97706" if days_remaining <= 7 else "#2563eb"

    await asyncio.to_thread(
        resend.Emails.send,
        {
            "from": settings.EMAIL_FROM,
            "to": [provider_email],
            "subject": subject,
            "html": f"""
<!DOCTYPE html>
<html>
<body style="font-family: sans-serif; color: #1a1a1a; max-width: 480px; margin: 0 auto; padding: 24px;">
  <p style="font-size: 16px;">Hi {provider_name},</p>
  <p>{urgency_text}</p>
  <p style="margin: 28px 0;">
    <a href="{claim_url}"
       style="background:{cta_color};color:#fff;padding:12px 24px;border-radius:6px;
              text-decoration:none;font-weight:600;font-size:15px;display:inline-block;">
      View Claim &rarr;
    </a>
  </p>
  <p style="color:#6b7280;font-size:13px;">
    PA Medicaid MCOs typically enforce a 365-day timely-filing window from the date of service.
    Contact your MCO if you need to request a filing deadline exception.
  </p>
  <hr style="border:none;border-top:1px solid #e5e7eb;margin:24px 0;">
  <p style="color:#9ca3af;font-size:12px;">The DoulaShield Team</p>
</body>
</html>
""",
        },
    )


async def send_agency_onboarding_email(
    admin_email: str,
    admin_name: str,
    agency_name: str,
    agency_group_npi: str,
    frontend_origin: str,
) -> None:
    """Email sent to the billing admin when their agency is first created in DoulaShield."""
    if not _configured():
        return
    resend.api_key = settings.RESEND_API_KEY
    subject = f"Your DoulaShield billing agency is ready — {agency_name}"
    npi_display = agency_group_npi if agency_group_npi else "Not yet set"
    await asyncio.to_thread(
        resend.Emails.send,
        {
            "from": settings.EMAIL_FROM,
            "to": [admin_email],
            "subject": subject,
            "html": f"""
<!DOCTYPE html>
<html>
<body style="font-family: sans-serif; color: #1a1a1a; max-width: 480px; margin: 0 auto; padding: 24px;">
  <p style="font-size: 16px;">Hi {admin_name},</p>
  <p>Your DoulaShield billing agency has been set up and is ready to use.</p>
  <table style="margin:16px 0;border-collapse:collapse;width:100%;">
    <tr>
      <td style="padding:6px 12px 6px 0;font-size:13px;color:#6b7280;white-space:nowrap;">Agency Name</td>
      <td style="padding:6px 0;font-size:13px;font-weight:600;">{agency_name}</td>
    </tr>
    <tr>
      <td style="padding:6px 12px 6px 0;font-size:13px;color:#6b7280;white-space:nowrap;">Group NPI</td>
      <td style="padding:6px 0;font-size:13px;font-weight:600;">{npi_display}</td>
    </tr>
  </table>
  <p style="margin-top:20px;">Get started:</p>
  <ul style="margin:8px 0;padding-left:20px;font-size:14px;line-height:1.8;">
    <li>
      <a href="{frontend_origin}/billing-admin/claims" style="color:#2563eb;">View claim queue</a>
      &mdash; review and submit queued claims from your providers
    </li>
    <li>
      <a href="{frontend_origin}/billing-admin/settings" style="color:#2563eb;">Agency Settings</a>
      &mdash; add your Availity credentials to enable agency claim submission
    </li>
  </ul>
  <hr style="border:none;border-top:1px solid #e5e7eb;margin:24px 0;">
  <p style="color:#9ca3af;font-size:12px;">The DoulaShield Team</p>
</body>
</html>
""",
        },
    )


async def send_new_lead_notification(lead: object) -> None:
    """Notify admin when a new public lead submits a form."""
    if not _configured():
        return
    from app.core.config import settings
    admin_email = getattr(settings, "ADMIN_NOTIFICATION_EMAIL", "")
    if not admin_email:
        return
    resend.api_key = settings.RESEND_API_KEY

    source_labels = {
        "webinar": "Webinar Registration",
        "quiz": "Lead Magnet Quiz",
        "contact_form": "Contact Form",
        "manual": "Manual Entry",
    }
    source = getattr(lead, "source", "unknown")
    source_label = source_labels.get(source, source.replace("_", " ").title())
    first = getattr(lead, "first_name", "")
    last = getattr(lead, "last_name", "")
    email = getattr(lead, "email", "")
    phone = getattr(lead, "phone", None) or "—"
    org = getattr(lead, "organization_name", None) or "—"
    ptype = getattr(lead, "provider_type", "unknown")

    await asyncio.to_thread(
        resend.Emails.send,
        {
            "from": settings.EMAIL_FROM,
            "to": [admin_email],
            "subject": f"New Lead: {first} {last} — {source_label}",
            "html": f"""
<!DOCTYPE html>
<html>
<body style="font-family: sans-serif; color: #1a1a1a; max-width: 480px; margin: 0 auto; padding: 24px;">
  <h2 style="font-size:16px;margin:0 0 16px;">New DoulaShield Lead</h2>
  <table style="border-collapse:collapse;width:100%;">
    <tr><td style="padding:4px 12px 4px 0;font-size:13px;color:#6b7280;">Source</td><td style="padding:4px 0;font-size:13px;font-weight:600;">{source_label}</td></tr>
    <tr><td style="padding:4px 12px 4px 0;font-size:13px;color:#6b7280;">Name</td><td style="padding:4px 0;font-size:13px;">{first} {last}</td></tr>
    <tr><td style="padding:4px 12px 4px 0;font-size:13px;color:#6b7280;">Email</td><td style="padding:4px 0;font-size:13px;">{email}</td></tr>
    <tr><td style="padding:4px 12px 4px 0;font-size:13px;color:#6b7280;">Phone</td><td style="padding:4px 0;font-size:13px;">{phone}</td></tr>
    <tr><td style="padding:4px 12px 4px 0;font-size:13px;color:#6b7280;">Organization</td><td style="padding:4px 0;font-size:13px;">{org}</td></tr>
    <tr><td style="padding:4px 12px 4px 0;font-size:13px;color:#6b7280;">Provider Type</td><td style="padding:4px 0;font-size:13px;">{ptype.replace("_", " ").title()}</td></tr>
  </table>
  <p style="margin-top:20px;">
    <a href="{settings.FRONTEND_ORIGIN}/admin/leads"
       style="background:#2563eb;color:#fff;padding:10px 20px;border-radius:6px;
              text-decoration:none;font-weight:600;font-size:14px;display:inline-block;">
      View in DoulaShield &rarr;
    </a>
  </p>
  <hr style="border:none;border-top:1px solid #e5e7eb;margin:24px 0;">
  <p style="color:#9ca3af;font-size:12px;">The DoulaShield Team</p>
</body>
</html>
""",
        },
    )


async def send_weekly_compliance_summary(
    to_email: str,
    to_name: str,
    agency_name: str,
    week_of: str,
    items: list[dict],
) -> None:
    """Weekly compliance digest for billing admins.

    Each item in `items` is a dict with:
      - label: str  ("Maria's CAQH: 59 days to renew")
      - urgency: str  ("expired" | "critical" | "warning" | "action_needed")
    """
    if not _configured():
        return
    resend.api_key = settings.RESEND_API_KEY

    urgency_color = {
        "expired": "#dc2626",
        "critical": "#ea580c",
        "warning": "#d97706",
        "action_needed": "#3b82f6",
    }

    rows_html = ""
    for item in items:
        color = urgency_color.get(item.get("urgency", "warning"), "#d97706")
        rows_html += (
            f'<li style="padding:7px 0;font-size:14px;border-bottom:1px solid #f3f4f6;">'
            f'<span style="color:{color};margin-right:8px;font-size:10px;">&#9679;</span>'
            f'{item["label"]}'
            f"</li>\n"
        )

    count = len(items)
    plural = "item" if count == 1 else "items"

    await asyncio.to_thread(
        resend.Emails.send,
        {
            "from": settings.EMAIL_FROM,
            "to": [to_email],
            "subject": f"Weekly Compliance Summary — Week of {week_of}",
            "html": f"""
<!DOCTYPE html>
<html>
<body style="font-family: sans-serif; color: #1a1a1a; max-width: 480px; margin: 0 auto; padding: 24px;">
  <p style="font-size: 16px;">Hi {to_name},</p>
  <p>Here is your weekly compliance summary for <strong>{agency_name}</strong>.
  There {"is" if count == 1 else "are"} <strong>{count} {plural}</strong> needing attention this week.</p>

  <p style="font-weight:600;color:#374151;margin:20px 0 4px;">Week of {week_of}:</p>
  <ul style="padding-left:0;list-style:none;margin:0 0 20px;">
{rows_html}  </ul>

  <p style="margin: 20px 0;">
    <a href="{settings.FRONTEND_ORIGIN}/billing-admin/providers"
       style="background:#2563eb;color:#fff;padding:12px 24px;border-radius:6px;
              text-decoration:none;font-weight:600;font-size:14px;display:inline-block;">
      View Providers &rarr;
    </a>
  </p>
  <p style="color:#6b7280;font-size:13px;">
    You receive this summary every Monday. Log in to DoulaShield to update provider credentials
    or check enrollment progress.
  </p>
  <hr style="border:none;border-top:1px solid #e5e7eb;margin:24px 0;">
  <p style="color:#9ca3af;font-size:12px;">The DoulaShield Team</p>
</body>
</html>
""",
        },
    )


async def send_deposit_link(provider_email: str, provider_name: str, checkout_url: str) -> None:
    if not _configured():
        raise RuntimeError("Email not configured — set RESEND_API_KEY")
    resend.api_key = settings.RESEND_API_KEY
    await asyncio.to_thread(
        resend.Emails.send,
        {
            "from": settings.EMAIL_FROM,
            "to": [provider_email],
            "subject": "Complete Your DoulaShield Enrollment — $99 Deposit Required",
            "html": f"""
<!DOCTYPE html>
<html>
<body style="font-family: sans-serif; color: #1a1a1a; max-width: 480px; margin: 0 auto; padding: 24px;">
  <p style="font-size: 16px;">Hi {provider_name},</p>
  <p>To complete your DoulaShield enrollment, please pay the <strong>$99 non-refundable
  credentialing deposit</strong> using the secure link below.</p>
  <p style="margin: 28px 0;">
    <a href="{checkout_url}"
       style="background:#2563eb;color:#fff;padding:12px 24px;border-radius:6px;
              text-decoration:none;font-weight:600;font-size:15px;">
      Pay $99 Deposit &rarr;
    </a>
  </p>
  <p style="color:#6b7280;font-size:13px;">
    This link expires in 24&nbsp;hours. Once payment is received your account will be
    fully activated and you can begin using DoulaShield.
  </p>
  <hr style="border:none;border-top:1px solid #e5e7eb;margin:24px 0;">
  <p style="color:#9ca3af;font-size:12px;">The DoulaShield Team</p>
</body>
</html>
""",
        },
    )


async def send_billing_subscription_started(
    admin_email: str,
    admin_name: str,
    agency_name: str,
    seat_quantity: int | None,
    monthly_total_cents: int | None,
    portal_url: str | None,
) -> None:
    """Notify the billing agency contact that their DoulaShield subscription has been started."""
    if not _configured():
        return
    resend.api_key = settings.RESEND_API_KEY

    seat_row = ""
    if seat_quantity is not None:
        monthly_dollars = f"${monthly_total_cents / 100:,.2f}" if monthly_total_cents else "—"
        seat_row = f"""
    <tr>
      <td style="padding:6px 12px 6px 0;font-size:13px;color:#6b7280;white-space:nowrap;">Seats</td>
      <td style="padding:6px 0;font-size:13px;font-weight:600;">{seat_quantity} providers</td>
    </tr>
    <tr>
      <td style="padding:6px 12px 6px 0;font-size:13px;color:#6b7280;white-space:nowrap;">Monthly Total</td>
      <td style="padding:6px 0;font-size:13px;font-weight:600;">{monthly_dollars} / month</td>
    </tr>"""

    portal_section = ""
    if portal_url:
        portal_section = f"""
  <p style="margin: 28px 0;">
    <a href="{portal_url}"
       style="background:#2563eb;color:#fff;padding:12px 24px;border-radius:6px;
              text-decoration:none;font-weight:600;font-size:15px;">
      Manage Billing &rarr;
    </a>
  </p>
  <p style="color:#6b7280;font-size:13px;">
    Use the button above to add a payment method and pay your first invoice.
    Stripe will also email your invoice to this address shortly.
  </p>"""
    else:
        portal_section = """
  <p style="color:#374151;font-size:14px;">
    Stripe will email your first invoice to this address shortly.
    Follow the payment link in that email to activate your subscription.
  </p>"""

    await asyncio.to_thread(
        resend.Emails.send,
        {
            "from": settings.EMAIL_FROM,
            "to": [admin_email],
            "subject": f"DoulaShield subscription started — {agency_name}",
            "html": f"""
<!DOCTYPE html>
<html>
<body style="font-family: sans-serif; color: #1a1a1a; max-width: 480px; margin: 0 auto; padding: 24px;">
  <p style="font-size: 16px;">Hi {admin_name},</p>
  <p>Your DoulaShield subscription for <strong>{agency_name}</strong> has been started.
  Here's a summary:</p>
  <table style="margin:16px 0;border-collapse:collapse;width:100%;">
    <tr>
      <td style="padding:6px 12px 6px 0;font-size:13px;color:#6b7280;white-space:nowrap;">Agency</td>
      <td style="padding:6px 0;font-size:13px;font-weight:600;">{agency_name}</td>
    </tr>
    <tr>
      <td style="padding:6px 12px 6px 0;font-size:13px;color:#6b7280;white-space:nowrap;">Plan</td>
      <td style="padding:6px 0;font-size:13px;font-weight:600;">Agency Seat — $55 / provider / month</td>
    </tr>{seat_row}
  </table>
  {portal_section}
  <hr style="border:none;border-top:1px solid #e5e7eb;margin:24px 0;">
  <p style="color:#9ca3af;font-size:12px;">The DoulaShield Team</p>
</body>
</html>
""",
        },
    )


async def send_webinar_confirmation(lead: object, video_url: str = "") -> None:
    """Sends a registration confirmation to a webinar lead with a Watch Now link."""
    if not _configured():
        return
    resend.api_key = settings.RESEND_API_KEY

    lead_email = getattr(lead, "email", "")
    if not lead_email:
        return
    first_name = getattr(lead, "first_name", "") or "there"

    watch_btn = ""
    if video_url:
        watch_btn = f"""
  <p style="margin: 24px 0;">
    <a href="{video_url}"
       style="background:#2563eb;color:#fff;padding:12px 24px;border-radius:6px;
              text-decoration:none;font-weight:600;font-size:15px;display:inline-block;">
      Watch the Webinar Now &rarr;
    </a>
  </p>"""

    setup_btn = ""
    if settings.SETUP_CALL_URL:
        setup_btn = f"""
  <p style="margin: 16px 0;">
    <a href="{settings.SETUP_CALL_URL}"
       style="background:#f3f4f6;color:#374151;padding:12px 24px;border-radius:6px;
              text-decoration:none;font-weight:600;font-size:14px;display:inline-block;border:1px solid #d1d5db;">
      Book a Free Setup Call &rarr;
    </a>
  </p>"""

    await asyncio.to_thread(
        resend.Emails.send,
        {
            "from": settings.EMAIL_FROM,
            "to": [lead_email],
            "subject": "You're registered — watch the DoulaShield webinar",
            "html": f"""<!DOCTYPE html>
<html>
<body style="font-family: sans-serif; color: #1a1a1a; max-width: 520px; margin: 0 auto; padding: 24px;">
  <p style="font-size: 16px;">Hi {first_name},</p>
  <p>Thanks for registering! You now have access to the <strong>DoulaShield PA Medicaid Doula Billing</strong> webinar.</p>
  <p style="color:#374151;font-size:14px;">
    In the webinar you'll learn how to get credentialed, submit CMS-1500 claims through Availity, and never miss
    the 180-day PA Medicaid filing deadline — all without re-entering data you've already collected.
  </p>
  {watch_btn}
  {setup_btn}
  <p style="color:#6b7280;font-size:13px;">
    Questions? Reply to this email and we'll get back to you.
  </p>
  <hr style="border:none;border-top:1px solid #e5e7eb;margin:24px 0;">
  <p style="color:#9ca3af;font-size:12px;">You receive this because you registered for the DoulaShield webinar. The DoulaShield Team</p>
</body>
</html>""",
        },
    )


async def send_caqh_screenshare_invite(
    to_email: str, provider_name: str, doxy_me_url: str
) -> None:
    """Sends a doxy.me screen-share invitation to a provider for the CAQH ProView authorization step."""
    if not _configured():
        raise RuntimeError("Email not configured — set RESEND_API_KEY")
    resend.api_key = settings.RESEND_API_KEY

    await asyncio.to_thread(
        resend.Emails.send,
        {
            "from": settings.EMAIL_FROM,
            "to": [to_email],
            "subject": "DoulaShield — CAQH Authorization Assistance",
            "html": f"""
<!DOCTYPE html>
<html>
<body style="font-family: sans-serif; color: #1a1a1a; max-width: 480px; margin: 0 auto; padding: 24px;">
  <p style="font-size: 16px;">Hi {provider_name},</p>
  <p>Your DoulaShield credentialing specialist is ready for a quick screen-share session to help you
  authorize DoulaShield in your <strong>CAQH ProView account</strong>.</p>
  <p>During this call, you will:</p>
  <ul style="padding-left:20px;line-height:1.8;font-size:14px;color:#374151;">
    <li>Log into your CAQH ProView account at <strong>proview.caqh.org</strong></li>
    <li>Click the <strong>Authorize</strong> or <strong>Authorizations</strong> tab</li>
    <li>Check the box next to <strong>DoulaShield</strong> and click <strong>Authorize</strong></li>
  </ul>
  <p style="font-size:14px;color:#374151;">
    This one-time authorization lets DoulaShield fill in your credentialing profile on your behalf.
    The whole process takes about 2 minutes.
  </p>
  <p style="margin: 28px 0;">
    <a href="{doxy_me_url}"
       style="background:#2563eb;color:#fff;padding:12px 24px;border-radius:6px;
              text-decoration:none;font-weight:600;font-size:15px;">
      Join Screen-Share &rarr;
    </a>
  </p>
  <p style="color:#6b7280;font-size:13px;">
    Click the button above to join the video session. Your specialist will guide you through each step.
  </p>
  <hr style="border:none;border-top:1px solid #e5e7eb;margin:24px 0;">
  <p style="color:#9ca3af;font-size:12px;">The DoulaShield Team</p>
</body>
</html>
""",
        },
    )


async def send_quiz_results_email(lead: object, answers: dict) -> None:
    """Send quiz results to the prospect who just submitted the quiz form."""
    if not _configured():
        return
    resend.api_key = settings.RESEND_API_KEY

    first_name = getattr(lead, "first_name", "") or "there"
    lead_email = getattr(lead, "email", "")
    if not lead_email:
        return

    provider_type = getattr(lead, "provider_type", "unknown")

    setup_call_btn = ""
    if settings.SETUP_CALL_URL:
        setup_call_btn = f"""
    <a href="{settings.SETUP_CALL_URL}"
       style="background:#2563eb;color:#fff;padding:12px 22px;border-radius:6px;
              text-decoration:none;font-weight:600;font-size:14px;display:inline-block;margin-right:10px;margin-bottom:8px;">
      Book a Free Setup Call &rarr;
    </a>"""

    if provider_type == "agency":
        # ---- Agency compliance audit email ----
        webinar_url = settings.WEBINAR_REGISTER_URL_AGENCY or settings.WEBINAR_REGISTER_URL
        webinar_btn = ""
        if webinar_url:
            webinar_btn = f"""
    <a href="{webinar_url}"
       style="background:#f3f4f6;color:#374151;padding:12px 22px;border-radius:6px;
              text-decoration:none;font-weight:600;font-size:14px;display:inline-block;margin-bottom:8px;border:1px solid #d1d5db;">
      Register for a Webinar &rarr;
    </a>"""
        cta_section = f"""
  <p style="margin:28px 0 4px;">{setup_call_btn}{webinar_btn}</p>""" if (setup_call_btn or webinar_btn) else ""
        compliance_score = answers.get("compliance_score", "")
        compliance_band = answers.get("compliance_band", "Some gaps")

        band_colors = {"Strong": "#16a34a", "Some gaps": "#d97706", "At risk": "#dc2626"}
        band_bg = {"Strong": "#f0fdf4", "Some gaps": "#fffbeb", "At risk": "#fef2f2"}
        band_color = band_colors.get(compliance_band, "#d97706")
        band_bg_color = band_bg.get(compliance_band, "#fffbeb")

        band_advice = {
            "Strong": "Your agency is in great shape — most core requirements are in place. DoulaShield can automate the remaining checks and keep every credential current.",
            "Some gaps": "A solid foundation with a few gaps. The unchecked items below are where billing errors and audit risk concentrate. DoulaShield closes them.",
            "At risk": "Several core requirements are missing. Unchecked items below represent active billing risk and potential compliance exposure. DoulaShield can fix this.",
        }
        advice = band_advice.get(compliance_band, band_advice["Some gaps"])

        checklist_labels = [
            ("group_npi", "Group NPI configured"),
            ("billing_admin", "Billing admin assigned"),
            ("availity_configured", "Availity credentials set up"),
            ("promise_enrolled", "All providers PROMISe™-enrolled"),
            ("expiry_tracking", "Credential expiry tracking active"),
            ("client_verified", "Client Medicaid details verified before billing"),
            ("zip4_enriched", "ZIP+4 enriched for CMS-1500"),
            ("audit_logging", "Audit logging enabled"),
            ("surrogate_agreements", "Surrogate authorization agreements on file"),
        ]

        checklist_rows = ""
        for slug, label in checklist_labels:
            val = answers.get(slug, "no")
            if val == "yes":
                icon = '<span style="color:#16a34a;font-weight:700;">&#10003;</span>'
            else:
                icon = '<span style="color:#dc2626;font-weight:700;">&#10007;</span>'
            bg = "" if checklist_rows.count("<tr") % 2 == 0 else ' style="background:#f9fafb;"'
            checklist_rows += (
                f'<tr{bg}>'
                f'<td style="padding:7px 12px;font-size:13px;border-bottom:1px solid #f3f4f6;">{label}</td>'
                f'<td style="padding:7px 12px;font-size:14px;border-bottom:1px solid #f3f4f6;text-align:center;">{icon}</td>'
                f"</tr>\n"
            )

        html = f"""<!DOCTYPE html>
<html>
<body style="font-family: sans-serif; color: #1a1a1a; max-width: 560px; margin: 0 auto; padding: 24px;">
  <p style="font-size: 16px;">Hi {first_name},</p>

  <div style="margin:20px 0;padding:16px 20px;background:{band_bg_color};border-radius:8px;border:1px solid {band_color}30;">
    <div style="display:inline-block;background:{band_color};color:#fff;padding:3px 12px;border-radius:20px;font-size:12px;font-weight:700;letter-spacing:.04em;margin-bottom:10px;">
      {compliance_band.upper()}
    </div>
    <div style="font-size:28px;font-weight:700;color:{band_color};">{compliance_score}</div>
    <div style="font-size:13px;color:#374151;margin-top:4px;">Agency Compliance Score</div>
  </div>

  <p style="font-size:14px;color:#374151;">{advice}</p>

  <h3 style="font-size:13px;font-weight:600;color:#374151;text-transform:uppercase;letter-spacing:.05em;margin:24px 0 8px;">Compliance Checklist</h3>
  <table style="width:100%;border-collapse:collapse;font-size:13px;">
    <thead>
      <tr style="background:#f3f4f6;">
        <th style="padding:7px 12px;text-align:left;font-size:12px;color:#6b7280;font-weight:600;">Item</th>
        <th style="padding:7px 12px;text-align:center;font-size:12px;color:#6b7280;font-weight:600;width:60px;">Status</th>
      </tr>
    </thead>
    <tbody>
{checklist_rows}    </tbody>
  </table>
  {cta_section}
  <hr style="border:none;border-top:1px solid #e5e7eb;margin:28px 0;">
  <p style="color:#9ca3af;font-size:12px;">You receive this because you completed the Doula Agency Compliance Audit. The DoulaShield Team</p>
</body>
</html>"""

        subject = "Your Doula Agency Compliance Audit — DoulaShield"

    else:
        # ---- Individual provider self-assessment email ----
        webinar_btn = ""
        if settings.WEBINAR_REGISTER_URL:
            webinar_btn = f"""
    <a href="{settings.WEBINAR_REGISTER_URL}"
       style="background:#f3f4f6;color:#374151;padding:12px 22px;border-radius:6px;
              text-decoration:none;font-weight:600;font-size:14px;display:inline-block;margin-bottom:8px;border:1px solid #d1d5db;">
      Register for a Webinar &rarr;
    </a>"""
        cta_section = f"""
  <p style="margin:28px 0 4px;">{setup_call_btn}{webinar_btn}</p>""" if (setup_call_btn or webinar_btn) else ""
        assessment_result = answers.get("assessment_result", "")

        badge_colors = {
            "Stage 1 · Certification":   ("#d97706", "#fffbeb", "#92400e"),
            "Stage 2 · NPI setup":        ("#d97706", "#fffbeb", "#92400e"),
            "Stage 3 · PROMISe™":         ("#d97706", "#fffbeb", "#92400e"),
            "Stage 4 · MCO contracting":  ("#d97706", "#fffbeb", "#92400e"),
            "Ready to bill":              ("#2563eb", "#eff6ff", "#1e40af"),
            "Fully operational":          ("#16a34a", "#f0fdf4", "#14532d"),
        }
        badge_border, badge_bg, badge_text = badge_colors.get(
            assessment_result, ("#d97706", "#fffbeb", "#92400e")
        )

        recommendation = answers.get("recommendation", assessment_result)

        body_copy = {
            "Stage 1 · Certification":  "You're at the very beginning of the pipeline — which is exactly where DoulaShield is most useful. We'll guide your PCB application and handle everything that follows.",
            "Stage 2 · NPI setup":      "Your PCB certification is handled. The next hurdle is registering your NPI correctly, then PROMISe™ and MCO contracting. We take it from here.",
            "Stage 3 · PROMISe™":       "Certification and NPI are in place. PROMISe™ enrollment is where many doulas stall. We'll finish it and get you contracted with MCOs.",
            "Stage 4 · MCO contracting":"You're enrolled in PROMISe™ and just need MCO contracts to start billing. We handle the contracting and get your claims flowing.",
            "Ready to bill":            "You've cleared the credentialing pipeline. If claims are still bouncing or slow, DoulaShield's claims engine and audit-proof vault clean up the billing side.",
            "Fully operational":        "You've made it through the whole pipeline and you're billing successfully. DoulaShield can still cut your admin time, catch denials early, and keep every credential current.",
        }
        body = body_copy.get(assessment_result, "DoulaShield handles your PA Medicaid credentialing and billing end-to-end.")

        steps_copy = {
            "Stage 1 · Certification": [
                "Complete your PCB certification with our guided, pre-filled forms",
                "We register your NPI as your administrative delegate",
                "We handle PROMISe™ enrollment and MCO contracting for you",
            ],
            "Stage 2 · NPI setup": [
                "We register your NPPES / NPI as your delegate",
                "We complete your PROMISe™ provider enrollment",
                "We contract you with the right PA Medicaid MCOs",
            ],
            "Stage 3 · PROMISe™": [
                "We complete and track your PROMISe™ enrollment",
                "We contract you with PA Medicaid MCOs",
                "We set you up to submit CMS-1500 claims",
            ],
            "Stage 4 · MCO contracting": [
                "We contract you with the PA Medicaid MCOs you serve",
                "We generate and submit your CMS-1500 claims via Availity",
                "We track every claim through to reimbursement",
            ],
            "Ready to bill": [
                "Generate error-checked CMS-1500 claims automatically",
                "Submit 837P electronically through Availity",
                "Track submitted, paid, and denied claims in one queue",
            ],
            "Fully operational": [
                "Automate expiry reminders for NPI, CAQH, PROMISe™ &amp; PCB",
                "Keep an audit-proof vault of every claim and document",
                "Add providers under a group NPI as you grow",
            ],
        }
        steps = steps_copy.get(assessment_result, [])
        steps_html = "".join(
            f'<li style="padding:5px 0;font-size:14px;color:#374151;">{s}</li>'
            for s in steps
        )

        answer_labels = [
            ("pcb_certification",  "PCB Certification"),
            ("npi",                "NPI (NPPES)"),
            ("promise_enrollment", "PROMISe™ Enrollment"),
            ("mco_contracting",    "MCO Contracting"),
            ("cms1500_claim",      "CMS-1500 Claims"),
        ]
        answer_rows = ""
        for key, label in answer_labels:
            val = answers.get(key, "no answer")
            if val and val != "no answer":
                bg = "" if answer_rows.count("<tr") % 2 == 0 else ' style="background:#f9fafb;"'
                answer_rows += (
                    f"<tr{bg}>"
                    f'<td style="padding:7px 12px;font-size:13px;color:#6b7280;border-bottom:1px solid #f3f4f6;">{label}</td>'
                    f'<td style="padding:7px 12px;font-size:13px;border-bottom:1px solid #f3f4f6;">{val}</td>'
                    f"</tr>\n"
                )

        answers_section = ""
        if answer_rows:
            answers_section = f"""
  <h3 style="font-size:13px;font-weight:600;color:#374151;text-transform:uppercase;letter-spacing:.05em;margin:24px 0 8px;">Your Answers</h3>
  <table style="width:100%;border-collapse:collapse;">
    <tbody>
{answer_rows}    </tbody>
  </table>"""

        steps_section = ""
        if steps_html:
            steps_section = f"""
  <h3 style="font-size:13px;font-weight:600;color:#374151;text-transform:uppercase;letter-spacing:.05em;margin:24px 0 8px;">Your Next Steps</h3>
  <ul style="padding-left:20px;margin:0;">
    {steps_html}
  </ul>"""

        html = f"""<!DOCTYPE html>
<html>
<body style="font-family: sans-serif; color: #1a1a1a; max-width: 560px; margin: 0 auto; padding: 24px;">
  <p style="font-size: 16px;">Hi {first_name},</p>

  <div style="margin:20px 0;padding:16px 20px;background:{badge_bg};border-radius:8px;border:1px solid {badge_border}30;">
    <div style="display:inline-block;background:{badge_border};color:#fff;padding:3px 12px;border-radius:20px;font-size:12px;font-weight:700;letter-spacing:.04em;margin-bottom:10px;">
      {assessment_result.upper()}
    </div>
    <div style="font-size:18px;font-weight:700;color:{badge_text};">{recommendation}</div>
  </div>

  <p style="font-size:14px;color:#374151;">{body}</p>
  {steps_section}
  {answers_section}
  {cta_section}
  <hr style="border:none;border-top:1px solid #e5e7eb;margin:28px 0;">
  <p style="color:#9ca3af;font-size:12px;">You receive this because you completed the PA Medicaid Doula Billing Self-Assessment. The DoulaShield Team</p>
</body>
</html>"""

        subject = "Your PA Medicaid Billing Self-Assessment — DoulaShield"

    await asyncio.to_thread(
        resend.Emails.send,
        {
            "from": settings.EMAIL_FROM,
            "to": [lead_email],
            "subject": subject,
            "html": html,
        },
    )


async def send_setup_call_invite(
    to_email: str, provider_name: str, provider_type: str, setup_call_url: str
) -> None:
    """Sends a setup-call booking invite to a lead with a Cal.com link."""
    if not _configured():
        raise RuntimeError("Email not configured — set RESEND_API_KEY")
    resend.api_key = settings.RESEND_API_KEY

    first_name = provider_name.split()[0] if provider_name else "there"

    if provider_type == "agency":
        body_copy = (
            "I'd love to connect and walk through how DoulaShield can support your doula agency. "
            "Use the link below to find a time that works for you — the call is usually 20–30 minutes."
        )
        topics = [
            "Your current provider roster and credentialing stage",
            "Your agency NPI setup and Availity configuration",
            "How claims flow from your doulas through DoulaShield to the payer",
            "Your billing workflow and what changes with DoulaShield",
        ]
    else:
        body_copy = (
            "I'd love to connect and walk through how DoulaShield can support your doula practice. "
            "Use the link below to find a time that works for you — the call is usually 20–30 minutes."
        )
        topics = [
            "Where you are in the PA Medicaid credentialing process",
            "Your NPI setup and Medicaid enrollment status",
            "How billing works for certified PA Medicaid doulas",
            "How DoulaShield can simplify your documentation and claim workflow",
        ]

    topics_html = "\n".join(
        f'    <li style="margin-bottom:6px;">{t}</li>' for t in topics
    )

    await asyncio.to_thread(
        resend.Emails.send,
        {
            "from": settings.EMAIL_FROM,
            "to": [to_email],
            "subject": "Book Your Free DoulaShield Setup Call",
            "html": f"""<!DOCTYPE html>
<html>
<body style="font-family: sans-serif; color: #1a1a1a; max-width: 520px; margin: 0 auto; padding: 24px;">
  <p style="font-size: 16px;">Hi {first_name},</p>
  <p>{body_copy}</p>
  <p style="margin: 24px 0;">
    <a href="{setup_call_url}"
       style="background:#2563eb;color:#fff;padding:12px 24px;border-radius:6px;
              text-decoration:none;font-weight:600;font-size:15px;display:inline-block;">
      Book Your Setup Call &rarr;
    </a>
  </p>
  <p style="font-size:14px;color:#374151;">On the call we'll cover:</p>
  <ul style="padding-left:20px;line-height:1.8;font-size:14px;color:#374151;">
{topics_html}
  </ul>
  <p style="color:#6b7280;font-size:13px;margin-top:24px;">
    Questions before then? Reply to this email and we'll get back to you.
  </p>
  <hr style="border:none;border-top:1px solid #e5e7eb;margin:24px 0;">
  <p style="color:#9ca3af;font-size:12px;">The DoulaShield Team</p>
</body>
</html>""",
        },
    )


async def send_screenshare_invite(
    to_email: str, provider_name: str, doxy_me_url: str
) -> None:
    """Sends a doxy.me screen-share invitation to a provider for the NPPES I&A account setup session."""
    if not _configured():
        raise RuntimeError("Email not configured — set RESEND_API_KEY")
    resend.api_key = settings.RESEND_API_KEY

    await asyncio.to_thread(
        resend.Emails.send,
        {
            "from": settings.EMAIL_FROM,
            "to": [to_email],
            "subject": "DoulaShield — Screen-Share Invitation",
            "html": f"""
<!DOCTYPE html>
<html>
<body style="font-family: sans-serif; color: #1a1a1a; max-width: 480px; margin: 0 auto; padding: 24px;">
  <p style="font-size: 16px;">Hi {provider_name},</p>
  <p>Your DoulaShield credentialing specialist is ready for a quick <strong>10-minute screen-share session</strong>
  to help you set up your CMS Identity &amp; Access account.</p>
  <p>During this call, you will:</p>
  <ul style="padding-left:20px;line-height:1.8;font-size:14px;color:#374151;">
    <li>Create your personal CMS I&amp;A login at nppes.cms.hhs.gov/IAWeb</li>
    <li>Answer a few identity verification questions (RIDP) — based on your credit history</li>
    <li>Approve the DoulaShield surrogacy link so your NPI can be managed on your behalf</li>
  </ul>
  <p style="font-size:14px;color:#374151;">
    <strong>What to have ready:</strong> your Social Security Number and date of birth.
    The identity questions are timed, so it helps to answer quickly and confidently.
  </p>
  <p style="margin: 28px 0;">
    <a href="{doxy_me_url}"
       style="background:#2563eb;color:#fff;padding:12px 24px;border-radius:6px;
              text-decoration:none;font-weight:600;font-size:15px;">
      Join Screen-Share &rarr;
    </a>
  </p>
  <p style="color:#6b7280;font-size:13px;">
    Click the button above to join the video session. Your specialist will walk you through
    each step while sharing their screen.
  </p>
  <hr style="border:none;border-top:1px solid #e5e7eb;margin:24px 0;">
  <p style="color:#9ca3af;font-size:12px;">The DoulaShield Team</p>
</body>
</html>
""",
        },
    )


async def send_agreement_signing_link(
    client_email: str,
    client_name: str,
    signing_url: str,
    doula_name: str,
) -> None:
    if not _configured():
        return
    resend.api_key = settings.RESEND_API_KEY
    await asyncio.to_thread(
        resend.Emails.send,
        {
            "from": settings.EMAIL_FROM,
            "to": [client_email],
            "subject": f"Your Service Agreement from {doula_name} — Please Sign",
            "html": f"""
<!DOCTYPE html>
<html>
<body style="font-family: sans-serif; color: #1a1a1a; max-width: 480px; margin: 0 auto; padding: 24px;">
  <p style="font-size: 16px;">Hi {client_name},</p>
  <p>Your doula <strong>{doula_name}</strong> has prepared a service agreement for you to review and sign.</p>
  <p style="margin: 28px 0;">
    <a href="{signing_url}"
       style="background:#2563eb;color:#fff;padding:12px 24px;border-radius:6px;
              text-decoration:none;font-weight:600;font-size:15px;">
      Review &amp; Sign Agreement &rarr;
    </a>
  </p>
  <p style="color:#6b7280;font-size:13px;">
    This link expires in <strong>7&nbsp;days</strong>. You can read the full agreement before signing.
  </p>
  <hr style="border:none;border-top:1px solid #e5e7eb;margin:24px 0;">
  <p style="color:#9ca3af;font-size:12px;">Sent on behalf of {doula_name} via DoulaShield</p>
</body>
</html>
""",
        },
    )


async def send_agreement_signed_copy(
    client_email: str,
    client_name: str,
    doula_name: str,
    provider_email: str | None,
    pdf_bytes: bytes | None = None,
    view_url: str | None = None,
) -> None:
    if not _configured():
        return
    import base64
    resend.api_key = settings.RESEND_API_KEY
    view_link_html = (
        f'<p style="margin:16px 0;"><a href="{view_url}" style="display:inline-block;padding:12px 24px;'
        f'background:#2563eb;color:#fff;border-radius:6px;text-decoration:none;font-weight:600;">'
        f'View signed agreement</a></p>'
    ) if view_url else ""
    client_params: dict = {
        "from": settings.EMAIL_FROM,
        "to": [client_email],
        "subject": "Your Service Agreement is Fully Signed",
        "html": f"""
<!DOCTYPE html>
<html>
<body style="font-family: sans-serif; color: #1a1a1a; max-width: 480px; margin: 0 auto; padding: 24px;">
  <p style="font-size: 16px;">Hi {client_name},</p>
  <p>Great news — your service agreement with <strong>{doula_name}</strong> is now fully signed by both parties.</p>
  {view_link_html}
  <p>The signed agreement is also attached to this email as a PDF. Keep it for your records.</p>
  <p>If you have any questions, you can reach your doula at
  {f'<a href="mailto:{provider_email}">{provider_email}</a>' if provider_email else 'the contact information they provided'}.</p>
  <hr style="border:none;border-top:1px solid #e5e7eb;margin:24px 0;">
  <p style="color:#9ca3af;font-size:12px;">Sent on behalf of {doula_name} via DoulaShield</p>
</body>
</html>
""",
    }
    if pdf_bytes:
        client_params["attachments"] = [
            {"filename": "service-agreement.pdf", "content": base64.b64encode(pdf_bytes).decode()}
        ]
    await asyncio.to_thread(resend.Emails.send, client_params)
    if provider_email:
        await asyncio.to_thread(
            resend.Emails.send,
            {
                "from": settings.EMAIL_FROM,
                "to": [provider_email],
                "subject": f"Client Signed Their Service Agreement — {client_name}",
                "html": f"""
<!DOCTYPE html>
<html>
<body style="font-family: sans-serif; color: #1a1a1a; max-width: 480px; margin: 0 auto; padding: 24px;">
  <p style="font-size: 16px;">Hi {doula_name},</p>
  <p><strong>{client_name}</strong> has signed their service agreement. The agreement is now fully executed.</p>
  <p>You can view the signed agreement in your DoulaShield dashboard.</p>
  <hr style="border:none;border-top:1px solid #e5e7eb;margin:24px 0;">
  <p style="color:#9ca3af;font-size:12px;">The DoulaShield Team</p>
</body>
</html>
""",
            },
        )
