import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


class SendMail:
    @staticmethod
    def send_mail(subject, receiver_email, body,
                  reply_to=None):
        """
        Sends an email using SMTP.

        Returns:
            (True, "Email sent successfully") on success
            (False, error_message) on failure
        """
        smtp_user = os.getenv("EMAIL")
        smtp_pass = os.getenv("EMAIL_CODE")
        smtp_port = os.getenv("smtp_port")
        smtp_server = os.getenv("smtp_server")
        msg = MIMEMultipart()
        msg["From"] = smtp_user
        msg["To"] = receiver_email
        msg["Subject"] = subject

        if reply_to:
            msg["Reply-To"] = reply_to

        msg.attach(MIMEText(body, "plain"))

        try:
            with smtplib.SMTP(smtp_server, smtp_port) as server:
                server.starttls()
                server.login(smtp_user, smtp_pass)
                server.send_message(msg)

            return True, "Email sent successfully"

        except Exception as e:
            return False, str(e)