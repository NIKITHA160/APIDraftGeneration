"""
Script to POST a draft to the local FastAPI server and then verify the inserted row in Postgres.

Usage (PowerShell):
  # Option A: pass DB URL on the command line
  C:/Users/azureuser/sensei_backend/.venv/Scripts/python.exe .\scripts\post_and_check.py --db "postgresql+psycopg2://postgres:YOUR_PASSWORD@localhost:5432/template_design" --host http://127.0.0.1:8000

  # Option B: set DATABASE_URL and then run
  $env:DATABASE_URL = "postgresql+psycopg2://postgres:YOUR_PASSWORD@localhost:5432/template_design"
  C:/Users/azureuser/sensei_backend/.venv/Scripts/python.exe .\scripts\post_and_check.py --host http://127.0.0.1:8000

Notes:
- Ensure the FastAPI server is running (uvicorn app.main:app --reload --host 0.0.0.0 --port 8000).
- This script uses a dev-signed JWT (HS256, key: 'dev-secret') which the app accepts for local testing.
- If the API returns a dev-fallback id (because DB unavailable), the script will still attempt to query the DB to show whether the row exists.

"""
import argparse
import os
import json
import jwt
import sys
from urllib.parse import urljoin

import httpx
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--db', help='SQLAlchemy DB URL (overrides DATABASE_URL env)')
    parser.add_argument('--host', default='http://127.0.0.1:8000', help='Base URL where the API is running')
    parser.add_argument('--title', default='API Insert Test', help='Draft title')
    args = parser.parse_args()

    db_url = args.db or os.environ.get('DATABASE_URL')
    if not db_url:
        print('ERROR: No DB URL provided. Set --db or the DATABASE_URL environment variable.', file=sys.stderr)
        sys.exit(2)

    api_url = urljoin(args.host, '/api/authoring/generate')

    payload = {
        'title': args.title,
        'type_id': 1,
        'category_id': 1,
        'domain_id': 1
    }

    # Create a dev-signed token
    token = jwt.encode({'sub': 'integration-test', 'preferred_username': 'tester'}, 'dev-secret', algorithm='HS256')

    print(f'POST {api_url} with dev token...')
    try:
        with httpx.Client(timeout=10.0) as client:
            r = client.post(api_url, json=payload, headers={'Authorization': f'Bearer {token}'})
            print('Status:', r.status_code)
            try:
                print('Response:', json.dumps(r.json(), indent=2))
            except Exception:
                print('Response text:', r.text)
    except Exception as e:
        print('HTTP request failed:', e)
        sys.exit(1)

    # Query the DB to verify the row exists
    print('\nConnecting to DB to verify insert...')
    try:
        engine = create_engine(db_url)
        with engine.connect() as conn:
            # If we got an id back from the POST, try to find it
            try:
                body = r.json()
                inserted_id = body.get('id')
            except Exception:
                inserted_id = None

            if inserted_id:
                print('Looking up inserted id:', inserted_id)
                q = text('SELECT id, title, status, created_by, created_at FROM authoring_docs WHERE id = :id')
                res = conn.execute(q, {'id': inserted_id})
                rows = res.fetchall()
                if rows:
                    print('Found inserted row(s):')
                    for row in rows:
                        print(dict(row))
                else:
                    print('No row found with that id. It might be a dev-fallback id (no real insert).')
                    print('Showing last 5 rows in authoring_docs:')
                    q2 = text('SELECT id, title, status, created_by, created_at FROM authoring_docs ORDER BY created_at DESC LIMIT 5')
                    res2 = conn.execute(q2)
                    for row in res2.fetchall():
                        print(dict(row))
            else:
                print('No id returned by API; listing last 5 rows')
                q2 = text('SELECT id, title, status, created_by, created_at FROM authoring_docs ORDER BY created_at DESC LIMIT 5')
                res2 = conn.execute(q2)
                for row in res2.fetchall():
                    print(dict(row))

    except SQLAlchemyError as e:
        print('DB error:', e)
        sys.exit(1)
    except Exception as e:
        print('Unexpected error when querying DB:')
        raise


if __name__ == '__main__':
    main()
