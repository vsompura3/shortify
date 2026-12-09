from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# Database connection configuration
DATABASE_URL = (
    "postgresql+psycopg://vaibhavsompura@localhost:5432/shortify"
)

# Engine manages connection to PostgreSQL
engine = create_engine(DATABASE_URL, echo=True, pool_pre_ping=True)

# Session factory
Session = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for all models
class Base(DeclarativeBase):
    pass


def get_db():
  db = Session()

  try:
    yield db
  finally:
    db.close()