from __future__ import annotations

import json
from datetime import date, datetime
from pathlib import Path

import pytest

from agent.models import JobListing
from config.loader import (
    ExperienceEntry,
    Keywords,
    PersonalInfo,
    Resume,
    ScoringWeights,
    TargetCompanies,
    TargetRoles,
    UserProfile,
)

FIXTURES_DIR = Path(__file__).parent / "fixtures"


@pytest.fixture
def sample_listings() -> list[JobListing]:
    data = json.loads((FIXTURES_DIR / "sample_jobs.json").read_text())
    listings = []
    for item in data:
        if item.get("date_posted"):
            item["date_posted"] = date.fromisoformat(item["date_posted"])
        if item.get("scraped_at"):
            item["scraped_at"] = datetime.fromisoformat(item["scraped_at"])
        listings.append(JobListing(**item))
    return listings


@pytest.fixture
def sample_profile() -> UserProfile:
    return UserProfile(
        personal=PersonalInfo(name="Test User", email="test@example.com"),
        target_roles=TargetRoles(
            titles=["Product Manager", "AI Product Manager", "Senior Product Manager"],
            keywords=Keywords(
                required=["product manager", "roadmap", "AI", "LLM"],
                preferred=["EdTech", "SQL", "analytics", "growth", "machine learning"],
                excluded=["crypto", "blockchain"],
            ),
            industries=["EdTech", "AI", "SaaS", "B2C"],
            seniority=["senior", "lead", "principal", "director", "head of"],
            location="remote",
            min_score=65,
        ),
        target_companies=TargetCompanies(
            preferred=["Coursera", "PreferredCo", "OpenAI", "Anthropic"],
            excluded=["BadCo"],
        ),
        scoring_weights=ScoringWeights(
            title_match=30,
            keyword_match=25,
            industry_match=20,
            seniority_match=15,
            preferred_company=10,
        ),
        resume=Resume(
            summary="Experienced PM with 6+ years building AI-powered B2C products.",
            experience=[
                ExperienceEntry(
                    company="Acme Corp",
                    title="Senior Product Manager",
                    dates="2021-2024",
                    bullets=["Led LLM integration roadmap", "Grew DAU 40% YoY"],
                )
            ],
            education=["BS Computer Science, State University"],
            skills={
                "Product": ["Roadmapping", "A/B Testing", "SQL"],
                "Technical": ["Python", "LLMs", "Data Analysis"],
            },
        ),
    )
