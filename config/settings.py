"""Application settings for Travel Expense Agent."""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Settings:
    """Application settings loaded from environment variables."""

    # Google AI / Gemini
    google_api_key: str = os.getenv("GOOGLE_API_KEY", "")
    gemini_model: str = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")

    # Google Cloud (for Agent Engine deployment)
    google_cloud_project: str = os.getenv("GOOGLE_CLOUD_PROJECT", "")
    google_cloud_location: str = os.getenv("GOOGLE_CLOUD_LOCATION", "us-central1")

    # Database
    db_path: str = os.getenv("DB_PATH", "database/travel_expense.db")
    database_engine: str = "sqlite"

    # Application
    app_name: str = "travel-expense-agent"
    debug: bool = os.getenv("DEBUG", "false").lower() == "true"

    # Paths
    base_dir: Path = Path(__file__).parent.parent
    database_dir: Path = base_dir / "database"

    @property
    def absolute_db_path(self) -> str:
        """Returns the absolute path to the database file."""
        return str(self.base_dir / self.db_path)


# Singleton settings instance
settings = Settings()
