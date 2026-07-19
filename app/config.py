import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


class Settings:
    APP_NAME: str = "SMS Notifications API"
    APP_VERSION: str = "1.0.0"
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sms_notifications.db")

    # SMS Provider: "twilio" | "freemobile" | "console"
    SMS_PROVIDER: str = os.getenv("SMS_PROVIDER", "console")

    # Twilio
    TWILIO_ACCOUNT_SID: str = os.getenv("TWILIO_ACCOUNT_SID", "")
    TWILIO_AUTH_TOKEN: str = os.getenv("TWILIO_AUTH_TOKEN", "")
    TWILIO_PHONE_NUMBER: str = os.getenv("TWILIO_PHONE_NUMBER", "")

    # Free Mobile
    FREEMOBILE_USER: str = os.getenv("FREEMOBILE_USER", "")
    FREEMOBILE_PASS: str = os.getenv("FREEMOBILE_PASS", "")

    # API Security
    API_KEY: str = os.getenv("API_KEY", "change-me-in-production")


settings = Settings()
