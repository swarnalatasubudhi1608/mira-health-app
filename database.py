
from sqlalchemy import create_engine, Column, Integer, String, Float
from sqlalchemy.orm import declarative_base, sessionmaker

Base = declarative_base()

class Patient(Base):
    __tablename__ = "patients"

    id            = Column(Integer, primary_key=True, autoincrement=True)
    full_name     = Column(String, nullable=False)
    date_of_birth = Column(String, nullable=False)
    email         = Column(String, nullable=False)
    glucose       = Column(Float, nullable=False)
    haemoglobin   = Column(Float, nullable=False)
    cholesterol   = Column(Float, nullable=False)
    remarks       = Column(String, default="")

engine = None
SessionLocal = None

def init_db():
    global engine, SessionLocal
    engine = create_engine("sqlite:///patients.db", echo=False)
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)

def get_session():
    return SessionLocal()