import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import logging
import config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EmailNotifier:
    @staticmethod
    def send_report(subject, body):
        """Sends the AI research report via email."""
        sender_email = config.SENDER_EMAIL
        sender_password = config.SENDER_PASSWORD
        recipient_email = config.RECIPIENT_EMAIL
        smtp_server = config.SMTP_SERVER
        smtp_port = config.SMTP_PORT

        if not sender_email or not sender_password:
            logger.error("!!! EMAIL CREDENTIALS NOT FOUND !!!")
            logger.error("Set SENDER_EMAIL and SENDER_PASSWORD in .env or GitHub Secrets.")
            print("\n--- EMAIL REPORT (not sent) ---\n")
            print(body)
            return False

        try:
            msg = MIMEMultipart()
            msg['From'] = sender_email
            msg['To'] = recipient_email
            msg['Subject'] = subject

            msg.attach(MIMEText(body, 'plain', 'utf-8'))

            server = smtplib.SMTP(smtp_server, smtp_port)
            server.starttls()
            server.login(sender_email, sender_password)
            server.send_message(msg)
            server.quit()

            logger.info(f"Email sent successfully to {recipient_email}")
            return True
        except Exception as e:
            logger.error(f"Failed to send email: {e}")
            return False
