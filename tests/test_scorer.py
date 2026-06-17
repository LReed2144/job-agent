from __future__ import annotations

import pytest

from agent.exceptions import ScorerError
from agent.models import JobListing, ScoredListing
from agent.scorer import _keyword_score, _seniority_score, _title_score, score_listing
from config.loader import Keywords


def test_score_listing_returns_scored_listing(sample_listings, sample_profile):
    result = score_listing(sample_listings[0], sample_profile)
    assert isinstance(result, ScoredListing)
    assert result.listing == sample_listings[0]
    assert 0 <= result.score <= 100


def test_high_score_for_matching_listing(sample_listings, sample_profile):
    # sample_listings[0] is Senior AI PM at Coursera (preferred company + strong keywords)
    result = score_listing(sample_listings[0], sample_profile)
    assert result.score >= 65


def test_low_score_for_junior_listing(sample_listings, sample_profile):
    # sample_listings[1] is Junior PM at Generic Corp
    result = score_listing(sample_listings[1], sample_profile)
    assert result.score < 50


def test_score_breakdown_has_all_keys(sample_listings, sample_profile):
    result = score_listing(sample_listings[0], sample_profile)
    assert set(result.score_breakdown.keys()) == {
        "title_match",
        "keyword_match",
        "industry_match",
        "seniority_match",
        "preferred_company",
    }


def test_preferred_company_gets_full_bonus(sample_listings, sample_profile):
    # sample_listings[2] is at PreferredCo
    result = score_listing(sample_listings[2], sample_profile)
    assert result.score_breakdown["preferred_company"] == 10


def test_coursera_gets_preferred_company_bonus(sample_listings, sample_profile):
    result = score_listing(sample_listings[0], sample_profile)
    assert result.score_breakdown["preferred_company"] == 10


def test_no_title_raises_scorer_error(sample_profile):
    listing = JobListing(
        id="x",
        site="test",
        job_url="http://example.com",
        title="",
        company="Test Co",
    )
    with pytest.raises(ScorerError):
        score_listing(listing, sample_profile)


def test_missing_description_falls_back_to_title(sample_profile):
    listing = JobListing(
        id="x",
        site="linkedin",
        job_url="http://example.com",
        title="Senior AI Product Manager",
        company="Test Co",
        description=None,
    )
    result = score_listing(listing, sample_profile)
    assert isinstance(result.score, int)
    assert result.score >= 0


def test_zero_score_for_excluded_company(sample_profile):
    listing = JobListing(
        id="x",
        site="indeed",
        job_url="http://example.com",
        title="Senior Product Manager",
        company="BadCo",
    )
    result = score_listing(listing, sample_profile)
    assert result.score_breakdown["preferred_company"] == 0


def test_keyword_excluded_term_zeroes_score():
    kw = Keywords(required=["python"], excluded=["crypto"])
    score = _keyword_score("Looking for python crypto developer", kw, weight=25)
    assert score == 0


def test_keyword_all_required_hit():
    kw = Keywords(required=["AI", "LLM", "product manager"], preferred=[])
    score = _keyword_score("Senior AI Product Manager with LLM experience", kw, weight=25)
    assert score == 25


def test_keyword_no_criteria_returns_half_weight():
    kw = Keywords(required=[], preferred=[], excluded=[])
    score = _keyword_score("anything at all", kw, weight=25)
    assert score == 12  # weight // 2


def test_title_score_partial_match():
    score = _title_score("Senior AI Product Manager", ["Product Manager", "PM"], weight=30)
    assert score > 0


def test_title_score_no_match():
    score = _title_score("Software Engineer", ["Product Manager", "PM"], weight=30)
    assert score == 0


def test_seniority_junior_marker_zeroes_score():
    listing = JobListing(
        id="x",
        site="test",
        job_url="http://example.com",
        title="Junior Product Manager",
        company="Test",
    )
    score = _seniority_score(listing, ["senior", "lead", "principal"], weight=15)
    assert score == 0


def test_seniority_senior_match_full_weight():
    listing = JobListing(
        id="x",
        site="test",
        job_url="http://example.com",
        title="Senior Product Manager",
        company="Test",
    )
    score = _seniority_score(listing, ["senior", "lead"], weight=15)
    assert score == 15


def test_score_is_sum_of_breakdown(sample_listings, sample_profile):
    result = score_listing(sample_listings[0], sample_profile)
    assert result.score == sum(result.score_breakdown.values())
