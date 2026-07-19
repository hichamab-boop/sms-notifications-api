import os
import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class SMSResult:
    success: bool
    provider_id: str = ""
    error: str = ""


class SMSProvider(ABC):
    @abstractmethod
    def send(self, to: str, body: str) -> SMSResult:
        pass


class TwilioProvider(SMSProvider):
    def __init__(self):
        from twilio.rest import Client
        self.account_sid = os.getenv("TWILIO_ACCOUNT_SID")
        self.auth_token = os.getenv("TWILIO_AUTH_TOKEN")
        self.from_number = os.getenv("TWILIO_PHONE_NUMBER")
        self.client = Client(self.account_sid, self.auth_token)

    def send(self, to: str, body: str) -> SMSResult:
        try:
            message = self.client.messages.create(body=body, from_=self.from_number, to=to)
            return SMSResult(success=True, provider_id=message.sid)
        except Exception as e:
            logger.error(f"Twilio error: {e}")
            return SMSResult(success=False, error=str(e))


class ConsoleProvider(SMSProvider):
    """Provider de test - affiche les messages dans la console au lieu d'envoyer."""
    def send(self, to: str, body: str) -> SMSResult:
        print(f"\n{'='*50}")
        print(f"SMS ENVOYÉ (SIMULATION)")
        print(f"À: {to}")
        print(f"Message: {body}")
        print(f"{'='*50}\n")
        return SMSResult(success=True, provider_id="console-sim")


class FreeMobileProvider(SMSProvider):
    """Provider Free Mobile - SMS gratuit via l'API Free Mobile."""
    def __init__(self):
        import httpx
        self.user = os.getenv("FREEMOBILE_USER", "")
        self.pass_ = os.getenv("FREEMOBILE_PASS", "")
        self.httpx = httpx

    def send(self, to: str, body: str) -> SMSResult:
        try:
            # Free Mobile attend un message sans caractères spéciaux
            clean_body = body.encode('ascii', 'ignore').decode('ascii')
            url = f"https://smsapi.free-mobile.fr/sms.php?user={self.user}&pass={self.pass_}&msg={clean_body}"
            response = self.httpx.get(url, timeout=10)
            if response.status_code == 200:
                return SMSResult(success=True, provider_id="freemobile")
            return SMSResult(success=False, error=f"HTTP {response.status_code}: {response.text}")
        except Exception as e:
            logger.error(f"FreeMobile error: {e}")
            return SMSResult(success=False, error=str(e))


def get_sms_provider() -> SMSProvider:
    provider = os.getenv("SMS_PROVIDER", "console").lower()
    if provider == "twilio":
        return TwilioProvider()
    elif provider == "freemobile":
        return FreeMobileProvider()
    else:
        return ConsoleProvider()
