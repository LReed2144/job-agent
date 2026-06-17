from __future__ import annotations

import os
import re
from datetime import date
from pathlib import Path
from typing import Optional

import anthropic
from jinja2 import Environment, FileSystemLoader
from loguru import logger

from agent.exceptions import LLMError
from agent.models import JobListing
from config.loader import UserProfile

_MODEL = "claude-opus-4-8"


class LLMClient:
    def __init__(
        self,
        api_key: Optional[str] = None,
        templates_dir: str = "templates",
        drafts_dir: str = "output/drafts",
    ):
        api_key = api_key or os.environ.get("ANTHROPIC_API_KEY")
        if not api_key:
            raise LLMError("ANTHROPIC_API_KEY environment variable is not set")
        self._client = anthropic.Anthropic(api_key=api_key)
        self._env = Environment(
            loader=FileSystemLoader(templates_dir),
            trim_blocks=True,
            lstrip_blocks=True,
        )
        self._drafts_dir = Path(drafts_dir)
        self._drafts_dir.mkdir(parents=True, exist_ok=True)

    def _call(self, prompt: str, max_tokens: int = 1500) -> str:
        try:
            with self._client.messages.stream(
                model=_MODEL,
                max_tokens=max_tokens,
                thinking={"type": "adaptive"},
                messages=[{"role": "user", "content": prompt}],
            ) as stream:
                final = stream.get_final_message()
                text = "\n\n".join(
                    b.text for b in final.content if hasattr(b, "text") and b.text
                ).strip()
                return text
        except anthropic.APIError as e:
            raise LLMError(f"Anthropic API error: {e}") from e

    def generate_cover_letter(self, listing: JobListing, profile: UserProfile) -> str:
        template = self._env.get_template("cover_letter.j2")
        prompt = template.render(listing=listing, profile=profile)
        logger.info(f"Generating cover letter for {listing.company} — {listing.title}")
        return self._call(prompt, max_tokens=1024)

    def generate_resume_summary(self, listing: JobListing, profile: UserProfile) -> str:
        template = self._env.get_template("resume_summary.j2")
        prompt = template.render(listing=listing, profile=profile)
        logger.info(f"Generating resume summary for {listing.company} — {listing.title}")
        return self._call(prompt, max_tokens=512)

    def generate_draft(self, listing: JobListing, profile: UserProfile) -> str:
        cover_letter = self.generate_cover_letter(listing, profile)
        resume_summary = self.generate_resume_summary(listing, profile)

        safe = lambda s: re.sub(r"[^\w\s-]", "", s).strip().replace(" ", "_")
        filename = f"{safe(listing.company)}_{safe(listing.title)}_{date.today().isoformat()}.md"
        draft_path = self._drafts_dir / filename

        content = f"""# {listing.title} at {listing.company}

**URL:** {listing.job_url}
**Generated:** {date.today().isoformat()}

---

## Tailored Resume Summary

{resume_summary}

---

## Cover Letter

Dear Hiring Manager,

{cover_letter}

Best regards,
{profile.personal.name}
{profile.personal.email}
"""
        draft_path.write_text(content, encoding="utf-8")
        logger.info(f"Draft saved → {draft_path}")
        return str(draft_path)
