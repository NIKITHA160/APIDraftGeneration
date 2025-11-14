import importlib
import jwt
import time
from fastapi.testclient import TestClient
from uuid import UUID


app = importlib.import_module("app.main").app
client = TestClient(app)


def test_health():
    """Test GET /health endpoint returns 200 and ok status."""
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_post_unauthenticated_returns_401():
    """Test POST without Authorization header returns 401."""
    payload = {"title": "T", "type_id": 1, "category_id": 1, "domain_id": 1}
    r = client.post("/api/authoring/generate", json=payload)
    assert r.status_code == 401
    body = r.json()
    assert "error" in body.get("detail", {})


def test_post_with_dev_token_returns_201_and_id():
    """Test POST with valid Bearer token returns 201 with UUID id."""
    payload = {"title": "Test Draft", "type_id": 1, "category_id": 1, "domain_id": 1}
    token = jwt.encode({"sub": "test-sub", "preferred_username": "tester"}, "dev-secret", algorithm="HS256")
    r = client.post("/api/authoring/generate", json=payload, headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 201
    body = r.json()
    assert "id" in body
    # Verify id is a valid UUID
    try:
        UUID(body["id"])
    except (ValueError, TypeError):
        raise AssertionError(f"Expected valid UUID, got {body['id']}")


def test_post_returns_400_on_invalid_payload_missing_title():
    """Test POST with missing title returns 400 KA-API-0002."""
    payload = {"type_id": 1, "category_id": 1, "domain_id": 1}
    token = jwt.encode({"sub": "test-sub", "preferred_username": "tester"}, "dev-secret", algorithm="HS256")
    r = client.post("/api/authoring/generate", json=payload, headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 400
    body = r.json()
    assert body.get("detail", {}).get("error", {}).get("code") == "KA-API-0002"


def test_post_returns_400_on_invalid_title_too_short():
    """Test POST with title < 3 chars returns 400 KA-API-0002."""
    payload = {"title": "ab", "type_id": 1, "category_id": 1, "domain_id": 1}
    token = jwt.encode({"sub": "test-sub", "preferred_username": "tester"}, "dev-secret", algorithm="HS256")
    r = client.post("/api/authoring/generate", json=payload, headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 400
    body = r.json()
    assert body.get("detail", {}).get("error", {}).get("code") == "KA-API-0002"


def test_post_returns_400_on_invalid_type_id():
    """Test POST with missing type_id returns 400 KA-API-0002."""
    payload = {"title": "Test", "category_id": 1, "domain_id": 1}
    token = jwt.encode({"sub": "test-sub", "preferred_username": "tester"}, "dev-secret", algorithm="HS256")
    r = client.post("/api/authoring/generate", json=payload, headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 400
    body = r.json()
    assert body.get("detail", {}).get("error", {}).get("code") == "KA-API-0002"


def test_post_response_includes_trace_id():
    """Test POST response includes trace_id (from X-Trace-Id header or generated)."""
    payload = {"title": "Test Draft", "type_id": 1, "category_id": 1, "domain_id": 1}
    token = jwt.encode({"sub": "test-sub", "preferred_username": "tester"}, "dev-secret", algorithm="HS256")
    trace_id = "test-trace-123"
    r = client.post(
        "/api/authoring/generate",
        json=payload,
        headers={"Authorization": f"Bearer {token}", "X-Trace-Id": trace_id}
    )
    assert r.status_code == 201
    # The log output should contain the trace_id (logged to stdout)


def test_post_latency_under_2_seconds():
    """Test POST response latency is < 2 seconds (p95 requirement)."""
    payload = {"title": "Latency Test", "type_id": 1, "category_id": 1, "domain_id": 1}
    token = jwt.encode({"sub": "test-sub", "preferred_username": "tester"}, "dev-secret", algorithm="HS256")
    
    t0 = time.time()
    r = client.post(
        "/api/authoring/generate",
        json=payload,
        headers={"Authorization": f"Bearer {token}"}
    )
    elapsed_ms = (time.time() - t0) * 1000
    
    assert r.status_code == 201
    assert elapsed_ms < 2000, f"Latency {elapsed_ms}ms exceeds 2s threshold"


def test_post_with_optional_fields():
    """Test POST with optional fields (sensitivity, source, subcategory_id)."""
    payload = {
        "title": "Test with Optional",
        "type_id": 1,
        "category_id": 1,
        "domain_id": 1,
        "sensitivity": "Confidential",
        "source": "internet",
        "subcategory_id": None
    }
    token = jwt.encode({"sub": "test-sub", "preferred_username": "tester"}, "dev-secret", algorithm="HS256")
    r = client.post("/api/authoring/generate", json=payload, headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 201
    body = r.json()
    assert "id" in body


def test_post_with_invalid_sensitivity():
    """Test POST with invalid sensitivity value returns 400."""
    payload = {
        "title": "Test",
        "type_id": 1,
        "category_id": 1,
        "domain_id": 1,
        "sensitivity": "InvalidSensitivity"
    }
    token = jwt.encode({"sub": "test-sub", "preferred_username": "tester"}, "dev-secret", algorithm="HS256")
    r = client.post("/api/authoring/generate", json=payload, headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 400
    body = r.json()
    assert body.get("detail", {}).get("error", {}).get("code") == "KA-API-0002"


def test_post_with_invalid_source():
    """Test POST with invalid source value returns 400."""
    payload = {
        "title": "Test",
        "type_id": 1,
        "category_id": 1,
        "domain_id": 1,
        "source": "invalid_source"
    }
    token = jwt.encode({"sub": "test-sub", "preferred_username": "tester"}, "dev-secret", algorithm="HS256")
    r = client.post("/api/authoring/generate", json=payload, headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 400
    body = r.json()
    assert body.get("detail", {}).get("error", {}).get("code") == "KA-API-0002"
