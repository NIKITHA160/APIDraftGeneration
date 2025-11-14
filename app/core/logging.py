
import json
from datetime import datetime

def log_success(trace_id: str, span: str, doc_id: str, duration_ms: int,
                labels: dict | None = None, metrics: dict | None = None):
    record = {
        "ts": datetime.utcnow().isoformat() + "Z",
        "trace_id": trace_id,
        "doc_id": str(doc_id) if doc_id else None,
        "span": span,
        "stage": "authoring",
        "status": "success",
        "duration_ms": duration_ms,
        "labels": labels or {},
        "metrics": metrics or {},
        "error": None,
    }
    print(json.dumps(record))

def log_error(trace_id: str, span: str, code: str, message: str,
              duration_ms: int = 0, extra: dict | None = None):
    record = {
        "ts": datetime.utcnow().isoformat() + "Z",
        "trace_id": trace_id,
        "doc_id": None,
        "span": span,
        "stage": "authoring",
        "status": "error",
        "duration_ms": duration_ms,
        "labels": {},
        "metrics": {},
        "error": {"code": code, "message": message, "extra": extra or {}},
    }
    print(json.dumps(record))
