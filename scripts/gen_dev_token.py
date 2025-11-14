#!/usr/bin/env python3
import sys
import time
import jwt
from datetime import datetime, timedelta

def main():
    username = sys.argv[1] if len(sys.argv) > 1 else "tc-user"
    exp = int(time.time()) + 3600
    payload = {"sub": username, "preferred_username": username, "exp": exp}
    token = jwt.encode(payload, "dev-secret", algorithm="HS256")
    print(token)
    print("expires_at:", datetime.utcfromtimestamp(exp).isoformat() + "Z")

if __name__ == '__main__':
    main()
