from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.core.config import settings
from app.shared.sqlite import configure_sqlite_engine

# For SQLite, allow multithreaded access and tune WAL/busy_timeout pragmas
engine = create_engine(
    settings.DATABASE_URL, connect_args={"check_same_thread": False}
)
configure_sqlite_engine(engine)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
