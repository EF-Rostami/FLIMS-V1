import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import Optional


class EmailService:
    def __init__(self):
        self.smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com")
        self.smtp_port = int(os.getenv("SMTP_PORT", 587))
        self.smtp_user = os.getenv("SMTP_USER")
        self.smtp_password = os.getenv("SMTP_APP_PASSWORD")
        self.from_name = os.getenv("SMTP_FROM_NAME", "Support")
        self.from_email = os.getenv("SMTP_FROM_EMAIL", self.smtp_user)

    async def send_email(
        self,
        to_email: str,
        subject: str,
        html_content: str,
        text_content: Optional[str] = None
    ) -> bool:
        try:
            msg = MIMEMultipart("alternative")
            msg["From"] = f"{self.from_name} <{self.from_email}>"
            msg["To"] = to_email
            msg["Subject"] = subject

            if text_content:
                msg.attach(MIMEText(text_content, "plain"))
            msg.attach(MIMEText(html_content, "html"))

            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_user, self.smtp_password)
                server.send_message(msg)

            print(f"✅ Email sent to {to_email}")
            return True
        except Exception as e:
            print(f"❌ Failed to send email to {to_email}: {e}")
            return False

    async def send_reset_password_email(self, to_email: str, reset_link: str):
        subject = "Password Reset Request"
        html_content = f"""
        <p>Hello,</p>
        <p>You requested a password reset. Click below:</p>
        <p><a href="{reset_link}">Reset Password</a></p>
        <p>If you didn't request this, ignore this email.</p>
        """
        text_content = f"Reset your password here: {reset_link}"
        return await self.send_email(to_email, subject, html_content, text_content)


# -----------------------------------------------------------
# 🔥 BEST PRACTICE: Module-level instance + wrapper function
# -----------------------------------------------------------

email_service = EmailService()


async def send_reset_password_email(to_email: str, reset_link: str):
    """Wrapper for easier testing and monkeypatching."""
    return await email_service.send_reset_password_email(to_email, reset_link)
