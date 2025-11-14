from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from app.api.routes.authoring import router as authoring_router
from app.core.errors import api_error
from uuid import uuid4
import jwt
from datetime import datetime, timedelta
from fastapi import HTTPException
from app.config import settings

app = FastAPI(title="Sensei Backend")

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Convert Pydantic validation errors (422) to 400 with KA-API-0002 error code per user story."""
    trace_id = f"local-{uuid4()}"
    return JSONResponse(
        status_code=400,
        content={
            "detail": api_error(
                "KA-API-0002",
                "Invalid payload",
                trace_id,
                hint="Ensure required fields and valid types"
            )
        }
    )

@app.get("/health")
def health():
    return {"status": "ok"}

app.include_router(authoring_router, prefix="/api")


@app.get("/dev/token")
def dev_token(username: str = "dev-user"):
    """Return a short-lived dev-signed JWT for local testing.

    This endpoint is intentionally only enabled in the 'dev' environment.
    It signs a token with the local secret 'dev-secret' so `get_current_user`
    accepts it during development.
    """
    if getattr(settings, "env", "dev") != "dev":
        raise HTTPException(status_code=403, detail="Dev token endpoint disabled")

    exp = datetime.utcnow() + timedelta(hours=1)
    payload = {
        "sub": username,
        "preferred_username": username,
        "exp": int(exp.timestamp()),
    }
    token = jwt.encode(payload, "dev-secret", algorithm="HS256")
    return {"token": token, "expires_at": exp.isoformat() + "Z"}
