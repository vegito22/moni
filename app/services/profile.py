"""Profile management service."""

import re
from datetime import datetime

from app.models import Profile
from app.repository.base import ProfileRepository


class ProfileService:
    """Service for managing user profiles."""

    def __init__(self, profile_repo: ProfileRepository):
        self.profile_repo = profile_repo

    def _generate_user_id(self, display_name: str) -> str:
        """Generate a unique user_id from display_name."""
        # Convert to lowercase and replace spaces with underscores
        user_id = display_name.lower().replace(" ", "_")
        # Remove special characters, keep only alphanumeric and underscores
        user_id = re.sub(r"[^a-z0-9_]", "", user_id)
        # Ensure it's not empty
        if not user_id:
            user_id = "user"
        return user_id

    def _ensure_unique_user_id(self, base_user_id: str) -> str:
        """Ensure user_id is unique by appending a number if needed."""
        user_id = base_user_id
        counter = 1
        while self.profile_repo.get(user_id):
            user_id = f"{base_user_id}_{counter}"
            counter += 1
        return user_id

    def get_profile(self, user_id: str) -> Profile | None:
        """Get a profile by user_id."""
        return self.profile_repo.get(user_id)

    def create_profile(
        self,
        display_name: str,
        email: str,
        currency: str = "USD",
        date_format: str = "YYYY-MM-DD",
        preferences: dict | None = None,
    ) -> Profile:
        """Create a new profile."""
        # Generate user_id from display_name
        base_user_id = self._generate_user_id(display_name)
        user_id = self._ensure_unique_user_id(base_user_id)

        profile = Profile(
            user_id=user_id,
            display_name=display_name,
            email=email,
            currency=currency,
            date_format=date_format,
            preferences=preferences,
        )
        return self.profile_repo.create(profile)

    def update_profile(
        self,
        user_id: str,
        display_name: str | None = None,
        email: str | None = None,
        currency: str | None = None,
        date_format: str | None = None,
        preferences: dict | None = None,
    ) -> Profile | None:
        """Update an existing profile."""
        existing = self.profile_repo.get(user_id)
        if not existing:
            return None

        profile = Profile(
            user_id=user_id,
            display_name=display_name if display_name is not None else existing.display_name,
            email=email if email is not None else existing.email,
            currency=currency if currency is not None else existing.currency,
            date_format=date_format if date_format is not None else existing.date_format,
            preferences=preferences if preferences is not None else existing.preferences,
            created_at=existing.created_at,
            updated_at=datetime.utcnow(),
        )
        return self.profile_repo.update(profile)

    def delete_profile(self, user_id: str) -> bool:
        """Delete a profile."""
        return self.profile_repo.delete(user_id)

    def profile_exists(self, user_id: str) -> bool:
        """Check if a profile exists."""
        return self.profile_repo.exists(user_id)
