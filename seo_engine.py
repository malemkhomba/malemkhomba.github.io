import json
from typing import Dict, Any

class SEOEngine:
    """
    Logic for optimizing GitHub profile data for search engine visibility
    by generating structured data (Schema.org JSON-LD).
    """

    def generate_schema_markup(self, profile_data: Dict[str, Any]) -> str:
        """
        Generates JSON-LD schema markup for a profile to enhance SEO.

        Args:
            profile_data: A dictionary containing GitHub profile information
                          (e.g., login, name, bio, html_url, avatar_url).

        Returns:
            A string containing the JSON-LD script block.
        """
        login = profile_data.get("login", "Unknown")
        name = profile_data.get("name") or login
        bio = profile_data.get("bio") or ""
        url = profile_data.get("html_url", "")
        avatar = profile_data.get("avatar_url", "")

        schema = {
            "@context": "https://schema.org",
            "@type": "ProfilePage",
            "mainEntity": {
                "@type": "Person",
                "name": name,
                "alternateName": login,
                "description": bio,
                "url": url,
                "image": avatar,
                "mainEntityOfPage": url
            }
        }

        return json.dumps(schema, indent=2, ensure_ascii=False)

if __name__ == "__main__":
    # Example usage for testing
    engine = SEOEngine()
    test_profile = {
        "login": "octocat",
        "name": "The Octocat",
        "bio": "Monalisa Octocat",
        "html_url": "https://github.com/octocat",
        "avatar_url": "https://avatars.githubusercontent.com/u/583231?v=4"
    }
    print(engine.generate_schema_markup(test_profile))