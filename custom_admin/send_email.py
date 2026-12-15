
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


class SendMail:

    @staticmethod
    def send_mail(subject, receiver_email, body,
                  reply_to=None, html_body=None):

        """
        Sends an email using SMTP.

        body: Plain-text email content.
        html_body: Optional HTML email content.

        Returns:
            (True, "Email sent successfully") on success
            (False, error_message) on failure
        """

        smtp_user = os.getenv("EMAIL")
        smtp_pass = os.getenv("EMAIL_CODE")
        smtp_port = int(os.getenv("SMTP_PORT", 587))
        smtp_server = os.getenv("SMTP_SERVER")

        msg = MIMEMultipart("alternative")

        msg["From"] = smtp_user
        msg["To"] = receiver_email
        msg["Subject"] = subject

        if reply_to:
            msg["Reply-To"] = reply_to

        # Plain-text version
        msg.attach(MIMEText(body, "plain", "utf-8"))

        # HTML version, if provided
        if html_body:
            msg.attach(MIMEText(html_body, "html", "utf-8"))

        try:
            with smtplib.SMTP(smtp_server, smtp_port) as server:
                server.starttls()
                server.login(smtp_user, smtp_pass)
                server.send_message(msg)

            return True, "Email sent successfully"

        except Exception as e:
            return False, str(e)
