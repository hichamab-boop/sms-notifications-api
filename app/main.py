from fastapi import FastAPI, Depends, HTTPException, Security
from fastapi.security import APIKeyHeader
from fastapi.middleware.cors import CORSMiddleware
from .config import settings
from .models.database import init_db
from .routes import clients, messages, sms_direct

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


def verify_api_key(api_key: str = Security(api_key_header)):
    if api_key != settings.API_KEY:
        raise HTTPException(status_code=403, detail="Clé API invalide")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="API pour envoyer des SMS et notifications push à vos clients",
    docs_url="/docs",
    redoc_url="/redoc"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(clients.router, prefix="/api", dependencies=[Depends(verify_api_key)])
app.include_router(messages.router, prefix="/api", dependencies=[Depends(verify_api_key)])
app.include_router(sms_direct.router, prefix="/api")


@app.on_event("startup")
def startup():
    init_db()


@app.get("/", tags=["Health"])
def root():
    return {
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "provider": settings.SMS_PROVIDER
    }


@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok"}
