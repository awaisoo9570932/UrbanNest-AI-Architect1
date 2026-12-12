"""Application configuration and Lahore market assumptions."""
from dataclasses import dataclass
import os

@dataclass(frozen=True)
class Settings:
    app_name: str = "UrbanNest AI Architect"
    currency: str = "PKR"
    default_marla_sqft: float = 225.0
    alternative_marla_sqft: float = 272.25
    image_timeout_seconds: int = int(os.getenv("IMAGE_TIMEOUT_SECONDS", "35"))
    image_provider: str = os.getenv("IMAGE_PROVIDER", "pollinations")
    database_path: str = os.getenv("URBANNEST_DB", "urbannest.sqlite3")

SETTINGS = Settings()

# Editable demonstration assumptions only. Replace with dated local quotations.
DEFAULT_CONSTRUCTION_RATES = {
    "Grey Structure": 3000.0,
    "Standard Finishing": 4700.0,
    "A-Class Turnkey": 6500.0,
    "Luxury Finishing": 8500.0,
}
