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
            clean_body = body.encode('ascii', 'ignore').decode('ascii')
            url = f"https://smsapi.free-mobile.fr/sms.php?user={self.user}&pass={self.pass_}&msg={clean_body}"
            response = self.httpx.get(url, timeout=10)
            if response.status_code == 200:
                return SMSResult(success=True, provider_id="freemobile")
            return SMSResult(success=False, error=f"HTTP {response.status_code}: {response.text}")
        except Exception as e:
            logger.error(f"FreeMobile error: {e}")
            return SMSResult(success=False, error=str(e))


class MoovNigerProvider(SMSProvider):
    """Provider Moov Africa Niger - API SMS bulk."""
    def __init__(self):
        import httpx
        self.api_url = os.getenv("MOOV_NIGER_API_URL", "https://api.sms.moov.ne/sms/send")
        self.api_key = os.getenv("MOOV_NIGER_API_KEY", "")
        self.sender = os.getenv("MOOV_NIGER_SENDER", "SaaS")
        self.httpx = httpx

    def send(self, to: str, body: str) -> SMSResult:
        try:
            phone = to.lstrip("+").replace(" ", "")
            if phone.startswith("227"):
                phone = phone[3:]
            payload = {
                "to": phone,
                "message": body,
                "sender": self.sender
            }
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            response = self.httpx.post(self.api_url, json=payload, headers=headers, timeout=15)
            if response.status_code in (200, 201):
                data = response.json()
                msg_id = data.get("id", data.get("message_id", "moov-niger"))
                return SMSResult(success=True, provider_id=str(msg_id))
            return SMSResult(success=False, error=f"HTTP {response.status_code}: {response.text}")
        except Exception as e:
            logger.error(f"Moov Niger error: {e}")
            return SMSResult(success=False, error=str(e))


class AirtelNigerProvider(SMSProvider):
    """Provider Airtel Niger - API SMS."""
    def __init__(self):
        import httpx
        self.api_url = os.getenv("AIRTEL_NIGER_API_URL", "https://api.airtel.ne/sms/send")
        self.api_key = os.getenv("AIRTEL_NIGER_API_KEY", "")
        self.sender = os.getenv("AIRTEL_NIGER_SENDER", "SaaS")
        self.httpx = httpx

    def send(self, to: str, body: str) -> SMSResult:
        try:
            phone = to.lstrip("+").replace(" ", "")
            if phone.startswith("227"):
                phone = phone[3:]
            payload = {
                "to": phone,
                "message": body,
                "sender_id": self.sender
            }
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            response = self.httpx.post(self.api_url, json=payload, headers=headers, timeout=15)
            if response.status_code in (200, 201):
                data = response.json()
                msg_id = data.get("id", data.get("message_id", "airtel-niger"))
                return SMSResult(success=True, provider_id=str(msg_id))
            return SMSResult(success=False, error=f"HTTP {response.status_code}: {response.text}")
        except Exception as e:
            logger.error(f"Airtel Niger error: {e}")
            return SMSResult(success=False, error=str(e))


class OrangeNigerProvider(SMSProvider):
    """Provider Orange Niger - API SMS."""
    def __init__(self):
        import httpx
        self.api_url = os.getenv("ORANGE_NIGER_API_URL", "https://api.orange.com/sms/ne/v1/send")
        self.client_id = os.getenv("ORANGE_NIGER_CLIENT_ID", "")
        self.client_secret = os.getenv("ORANGE_NIGER_CLIENT_SECRET", "")
        self.sender = os.getenv("ORANGE_NIGER_SENDER", "SaaS")
        self.httpx = httpx
        self._token = None

    def _get_token(self) -> str:
        if self._token:
            return self._token
        response = self.httpx.post(
            "https://api.orange.com/oauth/v3/token",
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            content=f"grant_type=client_credentials&client_id={self.client_id}&client_secret={self.client_secret}",
            timeout=10
        )
        self._token = response.json().get("access_token", "")
        return self._token

    def send(self, to: str, body: str) -> SMSResult:
        try:
            phone = to.lstrip("+").replace(" ", "")
            if phone.startswith("227"):
                phone = "227" + phone
            elif not phone.startswith("227"):
                phone = "227" + phone

            token = self._get_token()
            payload = {
                "senderAddress": f"tel:{self.sender}",
                "receiverAddress": [f"tel:{phone}"],
                "outboundSMSMessageRequest": {
                    "clientCorrelatorId": f"saas-{id(body)}",
                    "senderAddressing": {"address": f"tel:{self.sender}"},
                    "outboundSMSTextMessage": {"message": body}
                }
            }
            headers = {
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json"
            }
            response = self.httpx.post(self.api_url, json=payload, headers=headers, timeout=15)
            if response.status_code in (200, 201, 202):
                data = response.json()
                msg_id = data.get("resourceID", "orange-niger")
                return SMSResult(success=True, provider_id=str(msg_id))
            return SMSResult(success=False, error=f"HTTP {response.status_code}: {response.text}")
        except Exception as e:
            logger.error(f"Orange Niger error: {e}")
            return SMSResult(success=False, error=str(e))


class AndroidGatewayProvider(SMSProvider):
    """Provider passerelle Android - utilise un phone physique avec une app SMS Gateway."""
    def __init__(self):
        import httpx
        self.gateway_url = os.getenv("ANDROID_GATEWAY_URL", "http://192.168.1.100:8080")
        self.api_key = os.getenv("ANDROID_GATEWAY_KEY", "")
        self.httpx = httpx

    def send(self, to: str, body: str) -> SMSResult:
        try:
            phone = to.lstrip("+").replace(" ", "")
            payload = {
                "phone": phone,
                "message": body
            }
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            response = self.httpx.post(f"{self.gateway_url}/v1/messages", json=payload, headers=headers, timeout=15)
            if response.status_code in (200, 201):
                data = response.json()
                msg_id = data.get("id", "android-gateway")
                return SMSResult(success=True, provider_id=str(msg_id))
            return SMSResult(success=False, error=f"HTTP {response.status_code}: {response.text}")
        except Exception as e:
            logger.error(f"Android Gateway error: {e}")
            return SMSResult(success=False, error=str(e))


def get_sms_provider() -> SMSProvider:
    provider = os.getenv("SMS_PROVIDER", "console").lower()
    providers = {
        "twilio": TwilioProvider,
        "freemobile": FreeMobileProvider,
        "moov_niger": MoovNigerProvider,
        "airtel_niger": AirtelNigerProvider,
        "orange_niger": OrangeNigerProvider,
        "android_gateway": AndroidGatewayProvider,
    }
    provider_class = providers.get(provider)
    if provider_class:
        return provider_class()
    return ConsoleProvider()
