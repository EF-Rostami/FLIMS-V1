from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm import declarative_base
# from typing import Annotated
from sqlalchemy.orm import Session

SQLALCHEMY_DATABASE_URL = 'sqlite:///./limsv1.db'

engine = create_engine (SQLALCHEMY_DATABASE_URL, connect_args={'check_same_thread':False})

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db: Session = SessionLocal()
    try:
        yield db
        db.commit()        # <-- commit only if no exception happened
    except Exception:
        db.rollback()      # <-- automatically rollback on ANY error
        raise
    finally:
        db.close()

# db_dependency = Annotated[ Session, Depends(get_db)]

