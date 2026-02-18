import requests
import logging
import config
from urllib.parse import quote

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class WhatsAppNotifier:
    def __init__(self):
        self.api_key = config.WHATSAPP_API_KEY
        self.phone = config.WHATSAPP_PHONE
        self.base_url = "https://api.callmebot.com/whatsapp.php"

    def send_report(self, message):
        """Sends a message to WhatsApp via CallMeBot."""
        if not self.api_key or not self.phone:
            logger.warning("WhatsApp credentials missing. Printing report to console instead.")
            print("\n--- WHATSAPP REPORT ---\n")
            print(message)
            return False

        try:
            # CallMeBot format: whatsapp.php?phone=[phone]&text=[text]&apikey=[apikey]
            url = f"{self.base_url}?phone={self.phone}&text={quote(message)}&apikey={self.api_key}"
            response = requests.get(url)
            
            if response.status_code == 200:
                logger.info("WhatsApp report sent successfully.")
                return True
            else:
                logger.error(f"Failed to send WhatsApp message: {response.text}")
        except Exception as e:
            logger.error(f"Error sending WhatsApp message: {e}")
        return False

if __name__ == "__main__":
    notifier = WhatsAppNotifier()
    notifier.send_report("🔥 AI Research Agent: Implementation Check!")
