import json
from datetime import datetime
from typing import Dict, Any, Optional
from sqlalchemy import create_engine, Column, String, Text, DateTime
from sqlalchemy.orm import sessionmaker, declarative_base
from config import config

Base = declarative_base()

class GithubProfile(Base):
    """SQLAlchemy model for storing GitHub profile data."""
    __tablename__ = 'github_profiles'

    username = Column(String(255), primary_key=True)
    name = Column(String(255))
    bio = Column(Text)
    raw_data = Column(Text)  # Store original JSON data for flexibility
    seo_data = Column(Text)  # Store generated SEO markup/data
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class DatabaseManager:
    """Manages database interactions for GitHub profiles."""

    def __init__(self, database_url: str) -> None:
        self.engine = create_engine(database_url)
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine)

    def upsert_profile(self, username: str, profile_data: Dict[str, Any], seo_markup: str) -> None:
        """
        Creates or updates a profile in the database.

        Args:
            username: The GitHub username.
            profile_data: Dictionary containing profile data fetched from GitHub.
            seo_markup: HTML string with SEO metadata.
        """
        session = self.Session()
        try:
            profile = session.query(GithubProfile).filter_by(username=username).first()
            if not profile:
                profile = GithubProfile(username=username)
                session.add(profile)

            profile.name = profile_data.get('name')
            profile.bio = profile_data.get('bio')
            profile.raw_data = json.dumps(profile_data)
            profile.seo_data = seo_markup
            profile.last_updated = datetime.utcnow()

            session.commit()
        except Exception as e:
            session.rollback()
            raise RuntimeError(f"Failed to upsert profile {username}: {e}") from e
        finally:
            session.close()

    def get_profile(self, username: str) -> Optional[GithubProfile]:
        """
        Retrieves a profile from the database.

        Args:
            username: The GitHub username.

        Returns:
            The GithubProfile object if found, else None.
        """
        session = self.Session()
        try:
            return session.query(GithubProfile).filter_by(username=username).first()
        finally:
            session.close()

# Instantiate global database manager using config
db_manager = DatabaseManager(config.database_url)