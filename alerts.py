"""Email (Gmail) and SMS (Twilio) alerts. Credentials come from the environment."""
import os

ADVICE = {
    "Red": "Severe flooding may be imminent. Move to higher ground and follow evacuation orders.",
    "Orange": "There is a significant risk of flooding. Prepare to evacuate and watch for updates.",
    "Yellow": "There is a moderate risk of flooding. Stay alert and avoid low-lying areas.",
}


def build_message(location, level):
    subject = f"{level} flood alert: {location}"
    body = (
        f"Dear Resident,\n\n{level} alert for {location}.\n{ADVICE[level]}\n\n"
        "Avoid walking or driving through floodwater and follow local authorities.\n\n"
        "Flood Heroes\n(Demonstration project, not an official warning)"
    )
    return subject, body


def send_email(to, subject, body):
    import yagmail

    with yagmail.SMTP(os.environ["GMAIL_USER"], os.environ["GMAIL_APP_PASSWORD"]) as yag:
        yag.send(to=to, subject=subject, contents=body)


def send_sms(to, body):
    from twilio.rest import Client

    client = Client(os.environ["TWILIO_ACCOUNT_SID"], os.environ["TWILIO_AUTH_TOKEN"])
    client.messages.create(to=to, from_=os.environ["TWILIO_FROM_NUMBER"], body=body)


def send_alerts(recipients, location, level, dry_run=True):
    """Send to everyone registered for a location. Returns a list of status lines."""
    subject, body = build_message(location, level)
    results = []
    for row in recipients[recipients["Location"] == location].to_dict("records"):
        for channel, key in (("email", "Email"), ("SMS", "Phone")):
            to = str(row.get(key) or "").strip()
            if not to or to.lower() == "nan":
                continue
            if dry_run:
                results.append(f"[dry run] {channel} to {to}: {subject}")
                continue
            try:
                if channel == "email":
                    send_email(to, subject, body)
                else:
                    send_sms(to, f"{subject}. {ADVICE[level]}")
                results.append(f"Sent {channel} to {to}")
            except Exception as exc:  # one failure must not stop the other alerts
                results.append(f"FAILED {channel} to {to}: {type(exc).__name__}")
    return results
