from __future__ import annotations

import json
import os
from contextlib import contextmanager
from datetime import datetime
from typing import Generator, Optional

from loguru import logger
from sqlalchemy import Boolean, Column, Date, DateTime, Float, Integer, String, Text, create_engine
from sqlalchemy.dialects.sqlite import insert as sqlite_insert
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from agent.models import ApplicationStatus, ScoredListing

DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///./jobs.db")

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


class JobListingDB(Base):
    __tablename__ = "job_listings"

    id = Column(String, primary_key=True)
    site = Column(String, nullable=False)
    job_url = Column(String, nullable=False)
    title = Column(String, nullable=False)
    company = Column(String, nullable=False)
    location = Column(String)
    date_posted = Column(Date)
    is_remote = Column(Boolean)
    description = Column(Text)
    job_type = Column(String)
    min_salary = Column(Float)
    max_salary = Column(Float)
    score = Column(Integer, default=0)
    score_breakdown = Column(Text)
    status = Column(String, default=ApplicationStatus.NEW.value)
    draft_path = Column(String)
    notes = Column(Text)
    scraped_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)


def init_db() -> None:
    Base.metadata.create_all(bind=engine)
    logger.debug("Database initialized")


@contextmanager
def get_session() -> Generator[Session, None, None]:
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def upsert_scored_listing(scored: ScoredListing) -> None:
    listing = scored.listing
    stmt = sqlite_insert(JobListingDB).values(
        id=listing.id,
        site=listing.site,
        job_url=listing.job_url,
        title=listing.title,
        company=listing.company,
        location=listing.location,
        date_posted=listing.date_posted,
        is_remote=listing.is_remote,
        description=listing.description,
        job_type=listing.job_type,
        min_salary=listing.min_salary,
        max_salary=listing.max_salary,
        score=scored.score,
        score_breakdown=json.dumps(scored.score_breakdown),
        status=ApplicationStatus.NEW.value,
        scraped_at=listing.scraped_at,
        updated_at=datetime.utcnow(),
    )
    # On conflict: update score data but preserve status/notes/draft_path
    stmt = stmt.on_conflict_do_update(
        index_elements=["id"],
        set_={
            "score": scored.score,
            "score_breakdown": json.dumps(scored.score_breakdown),
            "updated_at": datetime.utcnow(),
        },
    )
    with get_session() as session:
        session.execute(stmt)


def get_all_listings() -> list[JobListingDB]:
    with get_session() as session:
        return session.query(JobListingDB).order_by(JobListingDB.score.desc()).all()


def get_listings_above_threshold(min_score: int = 65) -> list[JobListingDB]:
    with get_session() as session:
        return (
            session.query(JobListingDB)
            .filter(JobListingDB.score >= min_score)
            .order_by(JobListingDB.score.desc())
            .all()
        )


def get_listing_by_id(job_id: str) -> Optional[JobListingDB]:
    with get_session() as session:
        return session.query(JobListingDB).filter_by(id=job_id).first()


def update_listing_status(
    job_id: str,
    status: ApplicationStatus,
    draft_path: Optional[str] = None,
) -> None:
    with get_session() as session:
        listing = session.query(JobListingDB).filter_by(id=job_id).first()
        if not listing:
            raise ValueError(f"Job ID not found: {job_id}")
        listing.status = status.value
        listing.updated_at = datetime.utcnow()
        if draft_path:
            listing.draft_path = draft_path


def update_listing_notes(job_id: str, notes: str) -> None:
    with get_session() as session:
        listing = session.query(JobListingDB).filter_by(id=job_id).first()
        if not listing:
            raise ValueError(f"Job ID not found: {job_id}")
        listing.notes = notes
