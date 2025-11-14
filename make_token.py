import jwt, datetime

payload = {
    "sub": "local-user",
    "username": "local-user",
    "roles": ["sensei.auth.reviewer"],
    "tenant_id": "tenant-123",
    "aud": "api://sensei",
    "iss": "http://localhost",
    "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=1)
}

# Use the same secret you set in auth.py ("dev-secret")
token = jwt.encode(payload, "dev-secret", algorithm="HS256")
print(token)
