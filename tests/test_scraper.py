from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import patch

import pandas as pd
import pytest

from agent.exceptions import ScraperError
from agent.models import JobListing
from scrapers.jobspy_scraper import _make_id, _row_to_listing, scrape

FIXTURES_DIR = Path(__file__).parent / "fixtures"


def _make_df() -> pd.DataFrame:
    data = json.loads((FIXTURES_DIR / "sample_jobs.json").read_text())
    rows = [
        {
            "site": item["site"],
            "job_url": item["job_url"],
            "title": item["title"],
            "company": item["company"],
            "location": item.get("location"),
            "date_posted": item.get("date_posted"),
            "is_remote": item.get("is_remote"),
            "description": item.get("description"),
            "job_type": item.get("job_type"),
            "min_amount": item.get("min_salary"),
            "max_amount": item.get("max_salary"),
        }
        for item in data
    ]
    return pd.DataFrame(rows)


def test_row_to_listing_valid_row():
    row = _make_df().iloc[0]
    listing = _row_to_listing(row)
    assert listing is not None
    assert isinstance(listing, JobListing)
    assert listing.site == "linkedin"
    assert listing.title == "Senior AI Product Manager"
    assert listing.company == "Coursera"


def test_row_to_listing_missing_title_returns_none():
    row = pd.Series({"site": "indeed", "job_url": "http://example.com", "title": None, "company": "Test"})
    assert _row_to_listing(row) is None


def test_row_to_listing_empty_title_returns_none():
    row = pd.Series({"site": "indeed", "job_url": "http://example.com", "title": "", "company": "Test"})
    assert _row_to_listing(row) is None


def test_row_to_listing_nan_salary_becomes_none():
    df = _make_df()
    df.at[0, "min_amount"] = float("nan")
    listing = _row_to_listing(df.iloc[0])
    assert listing is not None
    assert listing.min_salary is None


def test_row_to_listing_nan_location_becomes_none():
    df = _make_df()
    df.at[0, "location"] = float("nan")
    listing = _row_to_listing(df.iloc[0])
    assert listing is not None
    assert listing.location is None


def test_make_id_is_deterministic():
    id1 = _make_id("linkedin", "https://linkedin.com/jobs/123")
    id2 = _make_id("linkedin", "https://linkedin.com/jobs/123")
    assert id1 == id2


def test_make_id_different_sites_differ():
    id1 = _make_id("linkedin", "https://example.com/jobs/123")
    id2 = _make_id("indeed", "https://example.com/jobs/123")
    assert id1 != id2


def test_make_id_different_urls_differ():
    id1 = _make_id("linkedin", "https://example.com/jobs/1")
    id2 = _make_id("linkedin", "https://example.com/jobs/2")
    assert id1 != id2


def test_scrape_returns_listings():
    df = _make_df()
    with patch("scrapers.jobspy_scraper.scrape_jobs", return_value=df):
        listings = scrape("Product Manager", location="Remote")
    assert len(listings) == 3
    assert all(isinstance(l, JobListing) for l in listings)


def test_scrape_empty_dataframe_returns_empty_list():
    with patch("scrapers.jobspy_scraper.scrape_jobs", return_value=pd.DataFrame()):
        listings = scrape("Product Manager")
    assert listings == []


def test_scrape_raises_scraper_error_on_failure():
    with patch("scrapers.jobspy_scraper._scrape_with_retry", side_effect=RuntimeError("network error")):
        with pytest.raises(ScraperError):
            scrape("Product Manager")


def test_scrape_skips_rows_with_missing_required_fields():
    df = _make_df()
    # Corrupt one row by removing company
    df.at[1, "company"] = None
    with patch("scrapers.jobspy_scraper.scrape_jobs", return_value=df):
        listings = scrape("Product Manager")
    assert len(listings) == 2  # Only 2 valid rows
