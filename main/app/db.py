from collections.abc import AsyncGenerator
import uuid
from sqlalchemy import Column, String, Text, DateTime, ForeignKey,Boolean, Enum, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase, relationship
from datetime import datetime
import enum

DATABASE_URL = "postgresql+asyncpg://postgres:surya@127.0.0.1:5432"


class ChallengeStatus(enum.Enum):
    active = "active"
    completed = "completed"
    abandoned = "abandoned"

class Base(DeclarativeBase):
    pass

class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String, unique=True, nullable=False)
    password = Column(String, nullable=False)
    name = Column(String, nullable=False)
    imageUrl = Column(String, default= "https://imgs.search.brave.com/w5jDX3XrX_fn1BKdvt49O8aSKMC1mzE3ieVAiiF8q-g/rs:fit:860:0:0:0/g:ce/aHR0cHM6Ly93d3cu/cG5nYXJ0cy5jb20v/ZmlsZXMvMTAvRGVm/YXVsdC1Qcm9maWxl/LVBpY3R1cmUtRG93/bmxvYWQtUE5HLUlt/YWdlLnBuZw")
    about = Column(String, default="I am gonna nail the chalenge")
    lastLogin = Column(DateTime, default=datetime.now)
    isVerified = Column(Boolean, default=False)
    resetPasswordToken = Column(String)
    resetPasswordExpires = Column(DateTime)
    verificationToken = Column(String)
    verificationTokenExpires = Column(DateTime)
    challenges = relationship("Challenge", back_populates="user", cascade="all, delete-orphan")


class Challenge(Base):
    __tablename__ = "challenges"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)

    title = Column(String, nullable=False)
    aim = Column(Text, nullable=False)
    start_date = Column(DateTime, default=datetime.now)
    end_date = Column(DateTime, nullable=True)
    status = Column(Enum(ChallengeStatus), default=ChallengeStatus.active)
    current_day = Column(Integer, default=1)

    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    user = relationship("User", back_populates="challenges")
    data_entries = relationship("ChallengeData", back_populates="challenge", cascade="all, delete-orphan")

class ChallengeData(Base):
    __tablename__ = "challenge_data"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    challenge_id = Column(UUID(as_uuid=True), ForeignKey("challenges.id"), nullable=False)

    day = Column(Integer, nullable=False)
    hours = Column(Integer, nullable=False)
    notes = Column(Text)

    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    challenge = relationship("Challenge", back_populates="data_entries")



engine = create_async_engine(DATABASE_URL)
async_session_maker = async_sessionmaker(engine, expire_on_commit=False)

async def create_db_and_tables():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_async_session() -> AsyncGenerator[AsyncGenerator, None]:
    async with async_session_maker() as session:
        yield session