from sqlalchemy import create_engine, Column, Integer, Float, String, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import datetime, config

Base = declarative_base()
class SessionRecord(Base):
    __tablename__ = 'sessions'
    id = Column(Integer, primary_key=True)
    exercise = Column(String, nullable=False)
    min_angle = Column(Float, nullable=False)
    torso_angle = Column(Float, nullable=True)
    feedback = Column(String, nullable=False)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)

engine = create_engine(config.DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
Base.metadata.create_all(engine)

def save_session(exercise, min_angle, torso_angle, feedback):
    db = SessionLocal()
    db.add(SessionRecord(
        exercise=exercise,
        min_angle=min_angle,
        torso_angle=torso_angle,
        feedback=feedback))
    db.commit()
    db.close()
