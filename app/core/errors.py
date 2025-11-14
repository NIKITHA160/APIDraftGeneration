KA_API_0002 = "KA-API-0002"  # Validation failed
KA_DB_0003  = "KA-DB-0003"   # DB unavailable / write failure

def api_error(code: str, message: str, trace_id: str, hint: str | None = None):
    return {"error": {"code": code, "message": message, "trace_id": trace_id, "hint": hint}}
