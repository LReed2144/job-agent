from datetime import date, datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class JobListing(BaseModel):
    id: str
    site: str
    job_url: str
    title: str
    company: str
    location: Optional[str] = None
    date_posted: Optional[date] = None
    is_remote: Optional[bool] = None
    description: Optional[str] = None
    job_type: Optional[str] = None
    min_salary: Optional[float] = None
    max_salary: Optional[float] = None
    scraped_at: datetime = Field(default_factory=datetime.utcnow)


class ApplicationStatus(str, Enum):
    NEW = "new"
    REVIEWED = "reviewed"
    DRAFT_GENERATED = "draft_generated"
    APPLIED = "applied"
    REJECTED = "rejected"
    INTERVIEW = "interview"
    OFFER = "offer"


class ScoredListing(BaseModel):
    listing: JobListing
    score: int
    score_breakdown: dict[str, int]


class ApplicationRecord(BaseModel):
    job_id: str
    listing: JobListing
    score: int
    status: ApplicationStatus = ApplicationStatus.NEW
    draft_path: Optional[str] = None
    notes: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
