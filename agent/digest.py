from __future__ import annotations

import json
from datetime import date, datetime
from pathlib import Path

from db.database import JobListingDB


def generate_digest(
    listings: list[JobListingDB],
    min_score: int = 65,
    output_path: str = "output/digest.md",
) -> str:
    today = date.today().isoformat()
    top = [l for l in listings if l.score >= min_score]

    lines = [
        f"# Job Search Digest — {today}",
        f"\nGenerated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "\n## Summary",
        f"- **Total tracked:** {len(listings)}",
        f"- **Above threshold (≥{min_score}):** {len(top)}",
        f"- **Drafts generated:** {sum(1 for l in listings if l.draft_path)}",
        f"- **Applied:** {sum(1 for l in listings if l.status == 'applied')}",
        "\n---\n",
    ]

    if not top:
        lines.append("*No listings met the score threshold today.*\n")
    else:
        lines.append("## Top Matches\n")
        for i, listing in enumerate(top, 1):
            try:
                breakdown = json.loads(listing.score_breakdown or "{}")
            except (json.JSONDecodeError, TypeError):
                breakdown = {}

            lines.append(f"### {i}. {listing.title} at {listing.company} — Score: {listing.score}/100")
            lines.append(f"- **Site:** {listing.site}")
            lines.append(f"- **Location:** {listing.location or 'Not specified'}")
            lines.append(f"- **Remote:** {'Yes' if listing.is_remote else 'No'}")
            if listing.date_posted:
                lines.append(f"- **Posted:** {listing.date_posted}")
            if listing.min_salary or listing.max_salary:
                lo = f"${listing.min_salary:,.0f}" if listing.min_salary else "?"
                hi = f"${listing.max_salary:,.0f}" if listing.max_salary else "?"
                lines.append(f"- **Salary:** {lo} – {hi}")
            lines.append(f"- **URL:** {listing.job_url}")
            lines.append(f"- **Status:** `{listing.status}`")
            if listing.draft_path:
                lines.append(f"- **Draft:** [{Path(listing.draft_path).name}]({listing.draft_path})")

            if breakdown:
                lines.append("\n**Score breakdown:**")
                for component, pts in breakdown.items():
                    label = component.replace("_", " ").title()
                    lines.append(f"  - {label}: {pts}")

            lines.append("\n---\n")

    output = "\n".join(lines)
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    Path(output_path).write_text(output, encoding="utf-8")
    return output_path
