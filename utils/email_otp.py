import smtplib
import random
import string
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta
import os

EMAIL_SENDER   = os.environ.get('EMAIL_SENDER', 'anaypund123@gmail.com')
EMAIL_APP_PASS = os.environ.get('EMAIL_APP_PASS', 'cybj vfhz gsbx fjyx')

# In-memory OTP store: { email: { 'otp': '123456', 'expires': datetime } }
_otp_store = {}

OTP_EXPIRY_MINUTES = 10


def generate_otp(length=6):
    return ''.join(random.choices(string.digits, k=length))


def store_otp(email: str, otp: str):
    _otp_store[email] = {
        'otp': otp,
        'expires': datetime.utcnow() + timedelta(minutes=OTP_EXPIRY_MINUTES)
    }


def verify_otp(email: str, otp: str) -> tuple[bool, str]:
    """Returns (success, message)"""
    record = _otp_store.get(email)
    if not record:
        return False, 'No OTP found for this email. Please request a new OTP.'
    if datetime.utcnow() > record['expires']:
        del _otp_store[email]
        return False, 'OTP has expired. Please request a new OTP.'
    if record['otp'] != otp.strip():
        return False, 'Invalid OTP. Please try again.'
    del _otp_store[email]
    return True, 'OTP verified successfully.'


def send_otp_email(email: str, otp: str, voter_name: str = '') -> tuple[bool, str]:
    """Sends OTP email. Returns (success, message)."""
    try:
        msg = MIMEMultipart('alternative')
        msg['Subject'] = '🗳️ Smart Voting System - Your OTP Verification Code'
        msg['From'] = EMAIL_SENDER
        msg['To'] = email

        html_body = f"""
<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <style>
    body {{ font-family: 'Segoe UI', Arial, sans-serif; background: #f4f6fb; margin: 0; padding: 0; }}
    .container {{ max-width: 520px; margin: 40px auto; background: #fff; border-radius: 12px;
                  box-shadow: 0 4px 24px rgba(44,62,80,0.10); overflow: hidden; }}
    .header {{ background: linear-gradient(135deg, #1a3c5e 0%, #2980b9 100%);
               padding: 36px 32px 28px; text-align: center; }}
    .header h1 {{ color: #fff; margin: 0; font-size: 22px; font-weight: 700; letter-spacing: 0.5px; }}
    .header p {{ color: rgba(255,255,255,0.82); margin: 6px 0 0; font-size: 14px; }}
    .body {{ padding: 36px 32px; }}
    .greeting {{ font-size: 16px; color: #2c3e50; margin-bottom: 16px; }}
    .otp-box {{ background: linear-gradient(135deg, #eaf3fb 0%, #dbeeff 100%);
                border: 2px dashed #2980b9; border-radius: 10px;
                padding: 24px; text-align: center; margin: 24px 0; }}
    .otp-label {{ font-size: 13px; color: #7f8c8d; margin-bottom: 8px; text-transform: uppercase; letter-spacing: 1px; }}
    .otp-code {{ font-size: 44px; font-weight: 800; color: #1a3c5e; letter-spacing: 10px; }}
    .expiry {{ font-size: 13px; color: #e74c3c; margin-top: 10px; }}
    .info {{ background: #fff8e1; border-left: 4px solid #f39c12; border-radius: 6px;
             padding: 12px 16px; font-size: 13px; color: #7d6608; margin-bottom: 20px; }}
    .footer {{ background: #f8f9fa; padding: 18px 32px; text-align: center;
               font-size: 12px; color: #aaa; border-top: 1px solid #eee; }}
  </style>
</head>
<body>
  <div class="container">
    <div class="header">
      <h1>🗳️ Smart Voting System</h1>
      <p>Secure • Transparent • Democratic</p>
    </div>
    <div class="body">
      <p class="greeting">Dear {'<strong>' + voter_name + '</strong>' if voter_name else 'Voter'},</p>
      <p style="color:#555;font-size:15px;">Your One-Time Password (OTP) for voting verification is:</p>
      <div class="otp-box">
        <div class="otp-label">Your OTP</div>
        <div class="otp-code">{otp}</div>
        <div class="expiry">⏰ Valid for {OTP_EXPIRY_MINUTES} minutes only</div>
      </div>
      <div class="info">
        ⚠️ <strong>Do not share</strong> this OTP with anyone. Our team will never ask for it.
      </div>
      <p style="color:#888;font-size:13px;">If you did not request this OTP, please ignore this email.</p>
    </div>
    <div class="footer">
      © 2025 Smart Voting System &nbsp;|&nbsp; This is an automated email, please do not reply.
    </div>
  </div>
</body>
</html>
"""
        msg.attach(MIMEText(html_body, 'html'))

        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
            server.login(EMAIL_SENDER, EMAIL_APP_PASS)
            server.sendmail(EMAIL_SENDER, email, msg.as_string())

        return True, f'OTP sent to {email}'

    except smtplib.SMTPAuthenticationError:
        return False, 'Email authentication failed. Please check email credentials.'
    except Exception as e:
        print(f"Email send error: {e}")
        return False, f'Failed to send OTP: {str(e)}'
