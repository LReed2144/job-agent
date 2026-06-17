from __future__ import annotations

import sys

import click
from dotenv import load_dotenv
from loguru import logger

load_dotenv()

logger.remove()
logger.add(
    sys.stderr,
    level="INFO",
    format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | {message}",
)
logger.add("output/job_agent.log", rotation="1 day", retention="7 days", level="DEBUG")


@click.group()
def cli() -> None:
    """Job search agent — scrape, score, and draft applications."""


@cli.command()
@click.option("--profile", default="config/profile.yaml", help="Path to profile YAML")
@click.option("--min-score", default=None, type=int, help="Override minimum score for drafts")
def run(profile: str, min_score: int) -> None:
    """Full pipeline: scrape → score → draft cover letters → digest."""
    from agent.digest import generate_digest
    from agent.llm_client import LLMClient
    from agent.models import ApplicationStatus
    from agent.scorer import score_listing
    from config.loader import load_profile
    from db.database import get_all_listings, init_db, update_listing_status, upsert_scored_listing
    from scrapers.jobspy_scraper import scrape

    init_db()
    user_profile = load_profile(profile)
    threshold = min_score if min_score is not None else user_profile.target_roles.min_score

    logger.info("Starting full pipeline run")
    all_scored = []

    for term in user_profile.target_roles.titles:
        logger.info(f"Searching: {term}")
        try:
            listings = scrape(search_term=term, location=user_profile.target_roles.location)
        except Exception as e:
            logger.error(f"Scrape failed for '{term}': {e}")
            continue

        for listing in listings:
            scored = score_listing(listing, user_profile)
            upsert_scored_listing(scored)
            all_scored.append(scored)

    logger.info(f"Scored {len(all_scored)} listings total")

    llm = LLMClient()
    drafts_generated = 0
    for scored in all_scored:
        if scored.score >= threshold:
            try:
                draft_path = llm.generate_draft(scored.listing, user_profile)
                update_listing_status(
                    scored.listing.id,
                    ApplicationStatus.DRAFT_GENERATED,
                    draft_path=draft_path,
                )
                drafts_generated += 1
            except Exception as e:
                logger.error(f"Draft failed for {scored.listing.id}: {e}")

    logger.info(f"Generated {drafts_generated} drafts")
    digest_path = generate_digest(get_all_listings(), min_score=threshold)
    logger.info(f"Digest → {digest_path}")
    click.echo(f"\nDone. {len(all_scored)} scored, {drafts_generated} drafted. Digest: {digest_path}")


@cli.command()
@click.option("--profile", default="config/profile.yaml", help="Path to profile YAML")
def search(profile: str) -> None:
    """Scrape and score jobs only — no LLM calls."""
    from agent.scorer import score_listing
    from config.loader import load_profile
    from db.database import get_all_listings, init_db, upsert_scored_listing
    from scrapers.jobspy_scraper import scrape

    init_db()
    user_profile = load_profile(profile)
    count = 0

    for term in user_profile.target_roles.titles:
        try:
            listings = scrape(search_term=term, location=user_profile.target_roles.location)
        except Exception as e:
            logger.error(f"Scrape failed for '{term}': {e}")
            continue

        for listing in listings:
            scored = score_listing(listing, user_profile)
            upsert_scored_listing(scored)
            count += 1

    threshold = user_profile.target_roles.min_score
    above = sum(1 for l in get_all_listings() if l.score >= threshold)
    click.echo(f"\nScored {count} listings. {above} above threshold ({threshold}+).")


@cli.command()
def status() -> None:
    """Show application pipeline from the database."""
    from collections import Counter

    from db.database import get_all_listings, init_db

    init_db()
    listings = get_all_listings()

    if not listings:
        click.echo("No jobs tracked yet. Run: python main.py search")
        return

    status_counts = Counter(l.status for l in listings)

    click.echo("\n=== Application Pipeline ===\n")
    click.echo(f"Total tracked: {len(listings)}")
    for status_val, count in sorted(status_counts.items()):
        click.echo(f"  {status_val:20s} {count}")

    click.echo("\n=== Top 10 Matches ===\n")
    for listing in listings[:10]:
        tags = []
        if listing.is_remote:
            tags.append("REMOTE")
        if listing.draft_path:
            tags.append("DRAFT")
        tag_str = f" [{', '.join(tags)}]" if tags else ""
        click.echo(f"  [{listing.score:3d}] {listing.title} @ {listing.company}{tag_str}")
        click.echo(f"        {listing.job_url}")
        click.echo(f"        Status: {listing.status}  |  ID: {listing.id}")
        click.echo()


@cli.command("mark-applied")
def mark_applied() -> None:
    """Mark a job as applied (prompts for job ID)."""
    from agent.models import ApplicationStatus
    from db.database import get_all_listings, init_db, update_listing_status

    init_db()
    pending = [l for l in get_all_listings() if l.status not in ("applied", "rejected")][:20]

    if not pending:
        click.echo("No pending jobs found.")
        return

    click.echo("Pending jobs:\n")
    for listing in pending:
        click.echo(f"  [{listing.score:3d}] {listing.id[:8]}  {listing.title} @ {listing.company}")

    prefix = click.prompt("\nEnter job ID (or prefix)").strip()
    all_listings = get_all_listings()
    matches = [l for l in all_listings if l.id.startswith(prefix)]

    if not matches:
        click.echo(f"No job found matching '{prefix}'")
        return
    if len(matches) > 1:
        click.echo(f"Multiple matches for '{prefix}':")
        for m in matches:
            click.echo(f"  {m.id}  {m.title} @ {m.company}")
        return

    listing = matches[0]
    click.echo(f"\n→ {listing.title} at {listing.company}")
    if click.confirm("Mark as applied?"):
        update_listing_status(listing.id, ApplicationStatus.APPLIED)
        click.echo("Marked as applied.")
    else:
        click.echo("Cancelled.")


if __name__ == "__main__":
    cli()
