import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


class Settings:
    APP_NAME: str = "SMS Notifications API"
    APP_VERSION: str = "1.0.0"
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sms_notifications.db")

    # SMS Provider: "console" | "twilio" | "freemobile" | "moov_niger" | "airtel_niger" | "orange_niger" | "android_gateway"
    SMS_PROVIDER: str = os.getenv("SMS_PROVIDER", "console")

    # Twilio
    TWILIO_ACCOUNT_SID: str = os.getenv("TWILIO_ACCOUNT_SID", "")
    TWILIO_AUTH_TOKEN: str = os.getenv("TWILIO_AUTH_TOKEN", "")
    TWILIO_PHONE_NUMBER: str = os.getenv("TWILIO_PHONE_NUMBER", "")

    # Free Mobile
    FREEMOBILE_USER: str = os.getenv("FREEMOBILE_USER", "")
    FREEMOBILE_PASS: str = os.getenv("FREEMOBILE_PASS", "")

    # Moov Africa Niger
    MOOV_NIGER_API_URL: str = os.getenv("MOOV_NIGER_API_URL", "")
    MOOV_NIGER_API_KEY: str = os.getenv("MOOV_NIGER_API_KEY", "")
    MOOV_NIGER_SENDER: str = os.getenv("MOOV_NIGER_SENDER", "")

    # Airtel Niger
    AIRTEL_NIGER_API_URL: str = os.getenv("AIRTEL_NIGER_API_URL", "")
    AIRTEL_NIGER_API_KEY: str = os.getenv("AIRTEL_NIGER_API_KEY", "")
    AIRTEL_NIGER_SENDER: str = os.getenv("AIRTEL_NIGER_SENDER", "")

    # Orange Niger
    ORANGE_NIGER_API_URL: str = os.getenv("ORANGE_NIGER_API_URL", "")
    ORANGE_NIGER_CLIENT_ID: str = os.getenv("ORANGE_NIGER_CLIENT_ID", "")
    ORANGE_NIGER_CLIENT_SECRET: str = os.getenv("ORANGE_NIGER_CLIENT_SECRET", "")
    ORANGE_NIGER_SENDER: str = os.getenv("ORANGE_NIGER_SENDER", "")

    # Android Gateway (phone physique)
    ANDROID_GATEWAY_URL: str = os.getenv("ANDROID_GATEWAY_URL", "")
    ANDROID_GATEWAY_KEY: str = os.getenv("ANDROID_GATEWAY_KEY", "")

    # API Security
    API_KEY: str = os.getenv("API_KEY", "change-me-in-production")


settings = Settings()
