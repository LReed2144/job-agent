from pathlib import Path
from typing import Optional

import yaml
from pydantic import BaseModel


class PersonalInfo(BaseModel):
    name: str
    email: str
    phone: Optional[str] = None
    linkedin: Optional[str] = None
    github: Optional[str] = None
    website: Optional[str] = None


class Keywords(BaseModel):
    required: list[str] = []
    preferred: list[str] = []
    excluded: list[str] = []


class TargetRoles(BaseModel):
    titles: list[str] = []
    keywords: Keywords = Keywords()
    industries: list[str] = []
    seniority: list[str] = []
    location: str = "remote"
    min_score: int = 65


class TargetCompanies(BaseModel):
    preferred: list[str] = []
    excluded: list[str] = []


class ScoringWeights(BaseModel):
    title_match: int = 30
    keyword_match: int = 25
    industry_match: int = 20
    seniority_match: int = 15
    preferred_company: int = 10


class ExperienceEntry(BaseModel):
    company: str
    title: str
    dates: str
    bullets: list[str] = []


class Resume(BaseModel):
    summary: str = ""
    experience: list[ExperienceEntry] = []
    education: list[str] = []
    skills: dict[str, list[str]] = {}


class UserProfile(BaseModel):
    personal: PersonalInfo
    target_roles: TargetRoles
    target_companies: TargetCompanies = TargetCompanies()
    scoring_weights: ScoringWeights = ScoringWeights()
    resume: Resume = Resume()


def load_profile(path: Optional[str] = None) -> UserProfile:
    if path is None:
        path = "config/profile.yaml"
    profile_path = Path(path)
    if not profile_path.exists():
        raise FileNotFoundError(
            f"Profile not found: {profile_path}. "
            "Copy config/profile.example.yaml to config/profile.yaml and fill in your details."
        )
    with open(profile_path) as f:
        data = yaml.safe_load(f)
    return UserProfile(**data)
