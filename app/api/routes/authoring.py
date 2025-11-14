from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from time import perf_counter
from uuid import uuid4

from app.api.contracts.authoring import DraftCreateRequest, DraftCreateResponse
from app.db.session import get_db
from app.db.models.draft import AuthoringDoc
from app.core.logging import log_success, log_error
from app.core.errors import KA_API_0002, KA_DB_0003, api_error
from app.core.auth import get_current_user, AuthUser

router = APIRouter()

def _trace_header(x_trace_id: str | None) -> str:
    return x_trace_id or f"local-{uuid4()}"

@router.post("/authoring/generate", response_model=DraftCreateResponse, status_code=201)
def generate_draft(
    payload: DraftCreateRequest,
    db: Session = Depends(get_db),
    user: AuthUser = Depends(get_current_user),
    x_trace_id: str | None = Header(default=None, alias="X-Trace-Id"),
):
    span = "authoring.generate"
    trace_id = _trace_header(x_trace_id)
    t0 = perf_counter()

    try:
        draft = AuthoringDoc(
            title=payload.title.strip(),
            type_id=payload.type_id,
            category_id=payload.category_id,
            subcategory_id=payload.subcategory_id,
            domain_id=payload.domain_id,
            sensitivity=payload.sensitivity,
            source=payload.source,
            status="draft",
            version=0,
            created_by=user.username or user.sub,
            owner=None,
        )
        db.add(draft)
        db.commit()
        db.refresh(draft)
    except SQLAlchemyError as e:
        duration_ms = int((perf_counter() - t0) * 1000)
        log_error(trace_id, span, KA_DB_0003, str(e), duration_ms)
        raise HTTPException(status_code=500, detail=api_error(
            KA_DB_0003, "Database write failed", trace_id, hint="Retry later; DB issue"
        ))
    except Exception as e:
        duration_ms = int((perf_counter() - t0) * 1000)
        log_error(trace_id, span, KA_API_0002, str(e), duration_ms)
        raise HTTPException(status_code=400, detail=api_error(
            KA_API_0002, "Invalid payload", trace_id, hint="Ensure required fields"
        ))

    duration_ms = int((perf_counter() - t0) * 1000)
    log_success(trace_id, span, draft.id, duration_ms, labels={
        "type_id": draft.type_id,
        "category_id": draft.category_id,
        "domain_id": draft.domain_id,
        "sensitivity": draft.sensitivity,
    })
    return DraftCreateResponse(id=draft.id)
