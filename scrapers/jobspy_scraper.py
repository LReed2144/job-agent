from __future__ import annotations

import hashlib
import math
from datetime import date, datetime
from typing import Any, Optional

import pandas as pd
from loguru import logger
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from agent.exceptions import ScraperError
from agent.models import JobListing

try:
    from jobspy import scrape_jobs
except ImportError:
    def scrape_jobs(*args, **kwargs):  # type: ignore[misc]
        raise ScraperError(
            "python-jobspy is not installed. "
            "Upgrade to Python 3.10+ and run: pip install python-jobspy"
        )


def _clean(val: Any) -> Optional[Any]:
    if val is None:
        return None
    if isinstance(val, float) and math.isnan(val):
        return None
    if isinstance(val, str) and not val.strip():
        return None
    return val


def _to_date(val: Any) -> Optional[date]:
    if val is None or (isinstance(val, float) and math.isnan(val)):
        return None
    if isinstance(val, datetime):
        return val.date()
    if isinstance(val, date):
        return val
    if hasattr(val, "date") and callable(val.date):
        return val.date()
    try:
        return date.fromisoformat(str(val))
    except (ValueError, TypeError):
        return None


def _make_id(site: str, job_url: str) -> str:
    return hashlib.md5(f"{site}:{job_url}".encode()).hexdigest()[:16]


# Non-US locations to reject — keeps US remote, US cities/states, worldwide, global
_NON_US_PATTERNS = [
    # Countries
    "canada", "united kingdom", "uk ", " uk,", "india", "australia",
    "germany", "france", "netherlands", "spain", "ireland", "singapore",
    "brazil", "mexico", "poland", "sweden", "denmark", "norway", "finland",
    "switzerland", "austria", "belgium", "portugal", "italy", "israel",
    "japan", "south korea", "china", "taiwan", "hong kong", "new zealand",
    "south africa", "nigeria", "kenya", "egypt", "uae", "dubai",
    "argentina", "colombia", "chile", "peru",
    # Major non-US cities
    "london", "toronto", "vancouver", "montreal", "sydney", "melbourne",
    "berlin", "paris", "amsterdam", "dublin", "lisbon", "madrid", "rome",
    "stockholm", "oslo", "copenhagen", "zurich", "brussels", "vienna",
    "bangalore", "mumbai", "delhi", "hyderabad", "pune",
    "tokyo", "seoul", "beijing", "shanghai", "taipei",
    "tel aviv", "cape town", "johannesburg", "nairobi",
    "mexico city", "bogota", "santiago", "buenos aires", "sao paulo",
    # Region markers
    "emea", "apac", "latam", " eu ", "europe,", "asia,",
]


def _is_us_compatible(location: Optional[str]) -> bool:
    """Return True if the location is US, US-remote, worldwide, or unknown."""
    if not location:
        return True  # no location data → keep (likely fully remote)
    loc = location.lower().strip()
    # Explicit worldwide / global remote → keep
    if any(k in loc for k in ("worldwide", "anywhere", "global", "north america")):
        return True
    # Reject if a non-US pattern appears
    for pattern in _NON_US_PATTERNS:
        if pattern in loc:
            return False
    return True


def _row_to_listing(row: pd.Series) -> Optional[JobListing]:
    site = _clean(row.get("site"))
    job_url = _clean(row.get("job_url"))
    title = _clean(row.get("title"))
    company = _clean(row.get("company"))

    if not all([site, job_url, title, company]):
        return None

    return JobListing(
        id=_make_id(site, job_url),
        site=site,
        job_url=job_url,
        title=title,
        company=company,
        location=_clean(row.get("location")),
        date_posted=_to_date(row.get("date_posted")),
        is_remote=_clean(row.get("is_remote")),
        description=_clean(row.get("description")),
        job_type=_clean(row.get("job_type")),
        min_salary=_clean(row.get("min_amount")),
        max_salary=_clean(row.get("max_amount")),
    )


@retry(
    wait=wait_exponential(multiplier=1, min=4, max=60),
    stop=stop_after_attempt(3),
    retry=retry_if_exception_type(Exception),
    reraise=True,
)
def _scrape_with_retry(
    site_name: list[str],
    search_term: str,
    location: str,
    hours_old: int,
    results_wanted: int,
    is_remote: bool,
) -> pd.DataFrame:
    return scrape_jobs(
        site_name=site_name,
        search_term=search_term,
        location=location,
        results_wanted=results_wanted,
        hours_old=hours_old,
        country_indeed="USA",
        linkedin_fetch_description=True,
        is_remote=is_remote,
    )


def scrape(
    search_term: str,
    location: str = "United States",
    sites: Optional[list[str]] = None,
    hours_old: int = 72,
    results_wanted: int = 25,
    remote_only: bool = True,
) -> list[JobListing]:
    if sites is None:
        sites = ["linkedin", "indeed"]  # glassdoor/zip_recruiter return 403

    logger.info(f"Scraping {sites} for '{search_term}' — US remote only")

    try:
        df = _scrape_with_retry(
            site_name=sites,
            search_term=search_term,
            location=location,
            hours_old=hours_old,
            results_wanted=results_wanted,
            is_remote=remote_only,
        )
    except Exception as e:
        raise ScraperError(f"Failed to scrape jobs after retries: {e}") from e

    if df.empty:
        logger.warning("No jobs returned from scraper")
        return []

    listings = []
    skipped = 0
    for _, row in df.iterrows():
        listing = _row_to_listing(row)
        if not listing:
            continue
        if not _is_us_compatible(listing.location):
            logger.debug(f"Skipping non-US location: {listing.location} ({listing.title})")
            skipped += 1
            continue
        listings.append(listing)

    logger.info(f"Scraped {len(listings)} US-compatible listings (skipped {skipped} non-US)")
    return listings
