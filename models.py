from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class GhostHistory(Base):
    __tablename__ = "ghost_history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    ghost_wpm = Column(Integer)
    total_contributing_scores = Column(Integer)
    triggered_by_session_id = Column(Integer, nullable=True)
    recorded_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class GhostState(Base):
    __tablename__ = "ghost_state"

    id = Column(Integer, primary_key=True, autoincrement=True)
    wpm = Column(Integer)
    total_contributing_scores = Column(Integer)
    updated_by_session_id = Column(Integer, nullable=True)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class RaceSessions(Base):
    __tablename__ = "race_sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    prompt_id = Column(Integer)
    wpm = Column(Integer)
    accuracy = Column(Float)
    ghost_wpm_at_time = Column(Integer)
    beat_ghost = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class TextPrompts(Base):
    __tablename__ = "text_prompts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    content = Column(String)
    word_count = Column(Integer)
    category = Column(String)
    active = Column(Integer)


class UserStats(Base):
    __tablename__ = "user_stats"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    personal_best_wpm = Column(Integer)
    total_races = Column(Integer)
    ghost_wins = Column(Integer)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


