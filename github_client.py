import requests
from typing import Dict, Any, List, Optional
from config import config

class GitHubClientError(Exception):
    """Base exception for GitHubClient errors."""
    pass

class GitHubAPIError(GitHubClientError):
    """Exception raised when the GitHub API returns an error response."""
    def __init__(self, status_code: int, message: str) -> None:
        super().__init__(f"GitHub API error {status_code}: {message}")
        self.status_code = status_code

class GitHubClient:
    """Client for interacting with the GitHub REST API to access profile data."""

    def __init__(self) -> None:
        self._base_url = "https://api.github.com"
        self._headers = {
            "Accept": "application/vnd.github.v3+json",
            "User-Agent": "GitHub-Profile-SEO-Indexer/1.0"
        }
        if config.github_token and isinstance(config.github_token, str):
            self._headers["Authorization"] = f"token {config.github_token}"

    def _get(self, endpoint: str) -> Dict[str, Any]:
        """
        Executes a GET request against the GitHub API.

        Args:
            endpoint: The API endpoint path (e.g., '/users/octocat').

        Returns:
            A dictionary parsed from the JSON response.

        Raises:
            GitHubAPIError: If the API returns a non-200 status code.
            GitHubClientError: For network or connection issues.
        """
        url = f"{self._base_url}{endpoint}"
        try:
            response = requests.get(url, headers=self._headers, timeout=10)
            if response.status_code == 200:
                return response.json()
            else:
                raise GitHubAPIError(response.status_code, response.text)
        except requests.RequestException as e:
            raise GitHubClientError(f"Network error accessing GitHub API: {e}") from e

    def get_user_profile(self, username: str) -> Dict[str, Any]:
        """
        Fetches the public profile data for a specific GitHub user.

        Args:
            username: The GitHub username.

        Returns:
            A dictionary containing user profile data.
        """
        return self._get(f"/users/{username}")

    def get_user_repositories(self, username: str) -> List[Dict[str, Any]]:
        """
        Fetches the public repositories for a specific GitHub user.

        Args:
            username: The GitHub username.

        Returns:
            A list of dictionaries, each containing repository data.
        """
        return self._get(f"/users/{username}/repos")

if __name__ == "__main__":
    # Test example to fetch a profile - strictly illustrative
    try:
        client = GitHubClient()
        test_user = "octocat"
        profile = client.get_user_profile(test_user)
        print(f"Succefully fetched profile for: {profile.get('login')}")
        repos = client.get_user_repositories(test_user)
        print(f"Found {len(repos)} repositories.")
    except GitHubClientError as e:
        print(f"Error: {e}")
