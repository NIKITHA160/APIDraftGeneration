from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.config import settings   # <-- fixed to Option B

engine = create_engine(settings.db_url, pool_pre_ping=True, future=True)
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
