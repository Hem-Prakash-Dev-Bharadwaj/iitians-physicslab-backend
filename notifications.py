"""Admin notification helpers (Email SMTP + optional WhatsApp webhook) for payment verification."""

from __future__ import annotations

from email.message import EmailMessage
import os
import smtplib
import threading
import urllib.parse
import urllib.request


def _send_email_sync(
    student_name: str,
    contact: str,
    board: str,
    lab_title: str,
    amount_inr: int,
    utr_number: str,
    request_id: int,
) -> None:
    admin_email = os.getenv("ADMIN_EMAIL", "").strip()
    smtp_user = os.getenv("SMTP_USER", "").strip()
    smtp_pass = os.getenv("SMTP_PASS", "").strip()
    smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com").strip()
    smtp_port = int(os.getenv("SMTP_PORT", "587"))

    if not admin_email or not smtp_user or not smtp_pass:
        return

    msg = EmailMessage()
    msg["Subject"] = f"[IITians Physics Lab] New ₹{amount_inr} Payment Verification (#{request_id})"
    msg["From"] = smtp_user
    msg["To"] = admin_email
    msg.set_content(
        f"New student payment receipt submitted for verification:\n\n"
        f"Request ID: #{request_id}\n"
        f"Student Name: {student_name}\n"
        f"Contact (Access ID): {contact}\n"
        f"Board: {board.upper()}\n"
        f"Plan / Lab: {lab_title}\n"
        f"Amount: Rs. {amount_inr}\n"
        f"UTR / Transaction ID: {utr_number}\n\n"
        f"Please open the Admin Panel (PIN: 2427) on your live site to inspect the receipt screenshot and Approve or Reject.\n"
    )

    try:
        with smtplib.SMTP(smtp_host, smtp_port, timeout=12) as server:
            server.starttls()
            server.login(smtp_user, smtp_pass)
            server.send_message(msg)
    except Exception:
        pass


def _send_whatsapp_webhook_sync(
    student_name: str,
    contact: str,
    board: str,
    lab_title: str,
    amount_inr: int,
    utr_number: str,
    request_id: int,
) -> None:
    webhook_template = os.getenv("WHATSAPP_WEBHOOK_URL", "").strip()
    if not webhook_template:
        return
    text = (
        f"New Physics Lab Payment #{request_id}: "
        f"{student_name} ({contact}) paid Rs.{amount_inr} for {board.upper()} - {lab_title}. "
        f"UTR: {utr_number}. Please verify & approve in Admin Panel."
    )
    encoded = urllib.parse.quote(text)
    url = webhook_template.replace("{TEXT}", encoded) if "{TEXT}" in webhook_template else f"{webhook_template}&text={encoded}"
    try:
        urllib.request.urlopen(url, timeout=10).read()
    except Exception:
        pass


def send_admin_payment_alert(
    student_name: str,
    contact: str,
    board: str,
    lab_title: str,
    amount_inr: int,
    utr_number: str,
    request_id: int,
) -> None:
    """Fire-and-forget admin notifications via Email and optional WhatsApp webhook."""
    args = (student_name, contact, board, lab_title, amount_inr, utr_number, request_id)
    threading.Thread(target=_send_email_sync, args=args, daemon=True).start()
    threading.Thread(target=_send_whatsapp_webhook_sync, args=args, daemon=True).start()
