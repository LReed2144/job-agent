from __future__ import annotations

import re

from agent.exceptions import ScorerError
from agent.models import JobListing, ScoredListing
from config.loader import Keywords, UserProfile


def _word_match(text: str, term: str) -> bool:
    return bool(re.search(r"\b" + re.escape(term) + r"\b", text))


def _title_score(title: str, target_titles: list[str], weight: int) -> int:
    title_lower = title.lower()
    best = 0
    for target in target_titles:
        words_target = set(target.lower().split())
        words_title = set(title_lower.split())
        overlap = words_target & words_title
        if overlap:
            ratio = len(overlap) / max(len(words_target), len(words_title))
            best = max(best, int(weight * min(ratio * 1.5, 1.0)))
    return best


def _keyword_score(text: str, keywords: Keywords, weight: int) -> int:
    if not text:
        return 0
    text_lower = text.lower()

    for kw in keywords.excluded:
        if _word_match(text_lower, kw.lower()):
            return 0

    required_hits = sum(1 for kw in keywords.required if _word_match(text_lower, kw.lower()))
    preferred_hits = sum(1 for kw in keywords.preferred if _word_match(text_lower, kw.lower()))

    total_possible = len(keywords.required) * 2 + len(keywords.preferred)
    if total_possible == 0:
        return weight // 2

    ratio = (required_hits * 2 + preferred_hits) / total_possible
    return int(weight * min(ratio, 1.0))


def _industry_score(listing: JobListing, industries: list[str], weight: int) -> int:
    if not industries:
        return weight // 2
    text = " ".join(filter(None, [listing.title, listing.company, listing.description or ""]))
    text_lower = text.lower()
    for industry in industries:
        if _word_match(text_lower, industry.lower()):
            return weight
    return 0


def _seniority_score(listing: JobListing, seniority_levels: list[str], weight: int) -> int:
    if not seniority_levels:
        return weight // 2
    title_lower = (listing.title or "").lower()
    desc_lower = (listing.description or "").lower()

    junior_markers = ["junior", "jr.", "jr ", "associate", "entry level", "entry-level", "intern", "graduate program"]
    for marker in junior_markers:
        if marker in title_lower:
            return 0

    for level in seniority_levels:
        if level.lower() in title_lower or level.lower() in desc_lower:
            return weight

    return weight // 2


def _company_score(company: str, preferred: list[str], excluded: list[str], weight: int) -> int:
    company_lower = (company or "").lower()
    for excl in excluded:
        if excl.lower() in company_lower:
            return 0
    for pref in preferred:
        if pref.lower() in company_lower:
            return weight
    return 0


def score_listing(listing: JobListing, profile: UserProfile) -> ScoredListing:
    if not listing.title:
        raise ScorerError(f"Listing {listing.id} has no title — cannot score")

    w = profile.scoring_weights
    roles = profile.target_roles
    companies = profile.target_companies

    breakdown = {
        "title_match": _title_score(listing.title, roles.titles, w.title_match),
        "keyword_match": _keyword_score(
            listing.description or listing.title,
            roles.keywords,
            w.keyword_match,
        ),
        "industry_match": _industry_score(listing, roles.industries, w.industry_match),
        "seniority_match": _seniority_score(listing, roles.seniority, w.seniority_match),
        "preferred_company": _company_score(
            listing.company, companies.preferred, companies.excluded, w.preferred_company
        ),
    }

    return ScoredListing(
        listing=listing,
        score=sum(breakdown.values()),
        score_breakdown=breakdown,
    )
