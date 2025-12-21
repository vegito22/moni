"""Asset management service."""

from app.models import AssetCategory, AssetSubCategory, AssetValue, AssetValueHistory
from app.repository.base import (
    AssetCategoryRepository,
    AssetSubCategoryRepository,
    AssetValueHistoryRepository,
    AssetValueRepository,
)


class AssetService:
    """Service for managing assets, categories, and values."""

    def __init__(
        self,
        asset_category_repository: AssetCategoryRepository,
        asset_sub_category_repository: AssetSubCategoryRepository,
        asset_value_repository: AssetValueRepository,
        asset_value_history_repository: AssetValueHistoryRepository,
    ):
        self.asset_category_repository = asset_category_repository
        self.asset_sub_category_repository = asset_sub_category_repository
        self.asset_value_repository = asset_value_repository
        self.asset_value_history_repository = asset_value_history_repository

    def add_asset_category(
        self, name: str, description: str | None = None, user_id: str = "default"
    ) -> AssetCategory:
        """Add a new asset category."""
        category = AssetCategory(name=name, description=description, user_id=user_id)
        return self.asset_category_repository.add(category)

    def add_asset_sub_category(
        self,
        category_id: int,
        name: str,
        description: str | None = None,
        user_id: str = "default",
    ) -> AssetSubCategory:
        """Add a new asset subcategory."""
        subcategory = AssetSubCategory(
            asset_category_id=category_id,
            name=name,
            description=description,
            user_id=user_id,
        )
        return self.asset_sub_category_repository.add(subcategory)

    def add_asset_value(
        self,
        asset_category_id: int | None,
        asset_sub_category_id: int | None,
        value: float,
        user_id: str = "default",
        notes: str | None = None,
    ) -> AssetValue:
        """Add or update an asset value."""
        if asset_category_id is None and asset_sub_category_id is None:
            raise ValueError(
                "Either asset_category_id or asset_sub_category_id must be provided"
            )
        if asset_sub_category_id and asset_category_id is None:
            raise ValueError(
                "asset_category_id must be provided if asset_sub_category_id is provided"
            )

        asset_value = AssetValue(
            asset_category_id=asset_category_id,
            asset_subcategory_id=asset_sub_category_id,
            value=value,
            user_id=user_id,
            notes=notes,
        )
        result = self.asset_value_repository.upsert(asset_value)

        # Capture a net worth snapshot using hierarchical total
        total = self._compute_total_value(user_id)
        snapshot = AssetValueHistory(user_id=user_id, total_value=total)
        self.asset_value_history_repository.add(snapshot)

        return result

    def _compute_total_value(self, user_id: str = "default") -> float:
        """Compute the correct total asset value using category hierarchy.

        For categories with subcategories, sums only the subcategory values.
        For categories without subcategories, uses the category-level value.
        This avoids double-counting.
        """
        total = 0.0
        categories = self.asset_category_repository.get_all(user_id=user_id)
        for category in categories:
            subcategories = self.asset_sub_category_repository.get_by_category(
                category_id=category.id, user_id=user_id
            )
            if subcategories:
                for sub in subcategories:
                    val = self.asset_value_repository.get(
                        category_id=category.id,
                        subcategory_id=sub.id,
                        user_id=user_id,
                    )
                    if val and val.value:
                        total += val.value
            else:
                val = self.asset_value_repository.get(
                    category_id=category.id,
                    subcategory_id=None,
                    user_id=user_id,
                )
                if val and val.value:
                    total += val.value
        return total

    def get_asset_value(
        self, asset_category_id: int | None, asset_sub_category_id: int | None, user_id: str = "default"
    ) -> AssetValue | None:
        """Get an asset value by category and optional subcategory."""
        if asset_category_id is None and asset_sub_category_id is None:
            raise ValueError(
                "Either asset_category_id or asset_sub_category_id must be provided"
            )
        if asset_sub_category_id and asset_category_id is None:
            raise ValueError(
                "asset_category_id must be provided if asset_sub_category_id is provided"
            )

        return self.asset_value_repository.get(
            category_id=asset_category_id,
            subcategory_id=asset_sub_category_id,
            user_id=user_id,
        )

    def list_asset_categories(self, user_id: str = "default") -> list[AssetCategory]:
        """List all asset categories for a user."""
        return self.asset_category_repository.get_all(user_id=user_id)

    def list_asset_subcategories(
        self, category_id: int, user_id: str = "default"
    ) -> list[AssetSubCategory]:
        """List all subcategories for a category."""
        return self.asset_sub_category_repository.get_by_category(
            category_id=category_id, user_id=user_id
        )

    def delete_asset_category(
        self,
        category_id: int,
        subcategory_id: int | None = None,
        user_id: str = "default",
    ) -> bool:
        """Delete an asset category and its associated values."""
        # Delete the associated value first
        self.asset_value_repository.delete(
            category_id=category_id,
            subcategory_id=subcategory_id,
            user_id=user_id,
        )
        return self.asset_category_repository.delete(category_id, user_id)

    def get_asset_value_history(
        self, user_id: str = "default"
    ) -> list[AssetValueHistory]:
        """Get all asset value history snapshots for a user."""
        return self.asset_value_history_repository.get_all(user_id=user_id)

    def delete_asset_subcategory(
        self, subcategory_id: int, user_id: str = "default"
    ) -> bool:
        """Delete an asset subcategory."""
        return self.asset_sub_category_repository.delete(subcategory_id, user_id)
