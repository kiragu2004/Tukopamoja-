import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from config import SMTP_EMAIL, SMTP_PASSWORD, MEDIA_CONTACTS

def send_crisis_alert(location, reports, score, rain, ndvi=None):
    subject = f"🚨 TUKO PAMOJA CRISIS ALERT: {location}"
    body = f"""
[Automatic Alert – Tuko Pamoja]

📍 Location: {location}
📊 Hunger reports (last 7 days): {reports}
🛰️ Food Stress Index: {score}/100 (CRISIS)
🌧️ NASA Rainfall (30 days): {rain:.1f} mm
🌿 NASA NDVI: {ndvi if ndvi else 'N/A'}

Confirmation: Satellite data validates severe food insecurity.
Recommendation: Immediate food aid and mental health outreach.

Sent by Tuko Pamoja – Sio wewe peke yako. Tuko pamoja. 💙
"""
    send_email(subject, body, MEDIA_CONTACTS)

def send_airtime_redemption(phone):
    subject = "Airtime Redemption Request"
    body = f"Send KES 30 airtime to {phone}.\nFrom Tuko Pamoja app."
    send_email(subject, body, ["kiragukamau2004@gmail.com"])

def send_email(subject, body, recipients):
    msg = MIMEMultipart()
    msg["From"] = SMTP_EMAIL
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))
    server = smtplib.SMTP("smtp.gmail.com", 587)
    server.starttls()
    server.login(SMTP_EMAIL, SMTP_PASSWORD)
    for dest in recipients:
        msg["To"] = dest
        server.sendmail(SMTP_EMAIL, dest, msg.as_string())
    server.quit()