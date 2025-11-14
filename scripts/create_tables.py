"""Create database tables for local development using SQLAlchemy metadata.

Run from the project root (where `app` package is importable):
  C:/Users/azureuser/sensei_backend/.venv/Scripts/python.exe scripts/create_tables.py

This will call `Base.metadata.create_all(bind=engine)` using the project's
engine defined in `app.db.session`.
"""
from app.db.models.draft import Base
from app.db.session import engine

def main():
    print("Creating tables using engine:", engine)
    Base.metadata.create_all(bind=engine)
    print("Done creating tables")

if __name__ == '__main__':
    main()
