from fastapi import APIRouter, HTTPException, Depends, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from ..models.database import db_session
from ..models.schemas import SMSSend, SMSSendResponse
from ..services.sms_service import get_sms_provider
from ..config import settings

router = APIRouter(tags=["SMS Direct"])
bearer_scheme = HTTPBearer(auto_error=False)


def verify_bearer(credentials: HTTPAuthorizationCredentials = Security(bearer_scheme)):
    if not credentials:
        raise HTTPException(status_code=401, detail="Token d'authentification requis")
    if credentials.credentials != settings.API_KEY:
        raise HTTPException(status_code=403, detail="Token invalide")
    return credentials.credentials


@router.post("/send", response_model=SMSSendResponse)
def send_sms(data: SMSSend, token: str = Depends(verify_bearer)):
    provider = get_sms_provider()
    result = provider.send(data.to, data.text)

    with db_session() as conn:
        cursor = conn.execute(
            "INSERT INTO messages (content, recipient_count, status) VALUES (?, 1, ?)",
            (data.text, "sent" if result.success else "failed")
        )
        message_id = cursor.lastrowid

    if result.success:
        return SMSSendResponse(
            success=True,
            message_id=message_id,
            provider_id=result.provider_id,
            status="sent"
        )
    else:
        return SMSSendResponse(
            success=False,
            message_id=message_id,
            status="failed",
            error=result.error
        )
