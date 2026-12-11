import sys
from typing import List

from config import config
from github_client import GitHubClient, GitHubClientError
from database import DatabaseManager
from seo_engine import SEOEngine

def process_github_users(usernames: List[str]) -> None:
    """
    Fetches GitHub profile data for specified usernames, generates SEO markup,
    and stores the data in the database.

    Args:
        usernames: A list of GitHub usernames to process.
    """
    gh_client = GitHubClient()
    db_manager = DatabaseManager(config.database_url)
    seo_engine = SEOEngine()

    for username in usernames:
        try:
            print(f"Processing GitHub user: {username}...", end="", flush=True)

            # 1. Fetch data from GitHub API
            profile_data = gh_client.get_user_profile(username)

            # 2. Generate SEO schema markup
            seo_markup = seo_engine.generate_schema_markup(profile_data)

            # 3. Store/upsert data into the database
            db_manager.upsert_profile(username, profile_data, seo_markup)

            print(" Done.")

        except GitHubClientError as e:
            print(f"\nFailed to fetch data for {username} from GitHub: {e}")
        except Exception as e:
            print(f"\nAn error occurred while processing {username}: {e}")

if __name__ == "__main__":
    # Example usernames to process to make searchable on Google
    users_to_index = ["octocat", "defunkt", "torvalds"]

    if len(sys.argv) > 1:
        # Allow passing usernames via command line arguments
        process_github_users(sys.argv[1:])
    else:
        # Default fallback list
        process_github_users(users_to_index)