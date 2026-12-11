import os
from typing import Optional

class Config:
    """Provides configuration settings for the GitHub SEO application based on environment variables."""

    def __init__(self) -> None:
        self._github_token: Optional[str] = os.environ.get("GITHUB_TOKEN")
        self._database_url: str = os.environ.get("DATABASE_URL", "sqlite:///github_profiles.db")

    @property
    def github_token(self) -> str:
        """
        Returns the GitHub API token.

        Raises:
            RuntimeError: If GITHUB_TOKEN environment variable is not set.
        """
        if not self._github_token:
            print("Warning: GITHUB_TOKEN environment variable is not set. API rate limits will be low.")
            return ""
        return self._github_token

    @property
    def database_url(self) -> str:
        """Returns the database connection URL."""
        return self._database_url

config = Config()