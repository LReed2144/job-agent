class ScraperError(Exception):
    """Raised when the job scraper encounters an unrecoverable error."""


class LLMError(Exception):
    """Raised when an Anthropic API call fails."""


class ScorerError(Exception):
    """Raised when the scoring engine encounters an unexpected state."""
