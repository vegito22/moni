"""Abstract base repository classes using ABC and generics."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
from typing import Generic, TypeVar, Sequence

from app.models import (
    AssetCategory,
    AssetSubCategory,
    AssetValue,
    AssetValueHistory,
    BankEnum,
    Profile,
    Transaction,
    UploadedFile,
)

# Generic type for entities
T = TypeVar("T")


@dataclass
class PaginationParams:
    """Pagination parameters for list queries."""

    offset: int = 0
    limit: int = 100


@dataclass
class PaginatedResult(Generic[T]):
    """Paginated result container."""

    items: Sequence[T]
    total: int
    offset: int
    limit: int

    @property
    def has_more(self) -> bool:
        return self.offset + len(self.items) < self.total


class BaseRepository(ABC, Generic[T]):
    """
    Generic base repository with common CRUD operations.

    Subclasses should implement the abstract methods for their specific entity type.
    """

    @abstractmethod
    def get_by_id(self, entity_id: int) -> T | None:
        """Get an entity by its ID."""
        pass

    @abstractmethod
    def create(self, entity: T) -> T:
        """Create a new entity."""
        pass

    @abstractmethod
    def update(self, entity: T) -> T:
        """Update an existing entity."""
        pass

    @abstractmethod
    def delete(self, entity_id: int) -> bool:
        """Delete an entity by its ID. Returns True if deleted."""
        pass

    @abstractmethod
    def list_all(self, pagination: PaginationParams | None = None) -> Sequence[T]:
        """List all entities with optional pagination."""
        pass


class TransactionRepository(ABC):
    """Abstract repository for Transaction operations."""

    @abstractmethod
    def add(self, transaction: Transaction) -> Transaction:
        """Add a single transaction."""
        pass

    @abstractmethod
    def bulk_add(self, transactions: list[Transaction]) -> list[Transaction]:
        """Add multiple transactions at once."""
        pass

    @abstractmethod
    def get_all(self, user_id: str = "default") -> list[Transaction]:
        """Get all transactions for a user."""
        pass

    @abstractmethod
    def get_by_date_range(
        self,
        start_date: datetime,
        end_date: datetime,
        user_id: str = "default",
        is_expense: bool | None = None,
    ) -> list[Transaction]:
        """Get transactions within a date range."""
        pass

    @abstractmethod
    def get_by_category(
        self, category: str, user_id: str = "default"
    ) -> list[Transaction]:
        """Get transactions by category."""
        pass

    @abstractmethod
    def search(
        self, query: str, user_id: str = "default", limit: int = 50
    ) -> list[Transaction]:
        """Search transactions by description."""
        pass

    @abstractmethod
    def get_by_id(
        self, transaction_id: int, user_id: str = "default"
    ) -> Transaction | None:
        """Get a transaction by its ID."""
        pass

    @abstractmethod
    def update_category(
        self, transaction_id: int, category: str | None, user_id: str = "default"
    ) -> Transaction | None:
        """Update the category of a transaction. Returns None if not found."""
        pass


class UploadedFileRepository(ABC):
    """Abstract repository for UploadedFile operations."""

    @abstractmethod
    def add(self, uploaded_file: UploadedFile) -> UploadedFile:
        """Add a new uploaded file record."""
        pass

    @abstractmethod
    def find_by_hash(
        self, content_hash: str, filename: str, bank: BankEnum
    ) -> UploadedFile | None:
        """Find an uploaded file by its content hash."""
        pass

    @abstractmethod
    def get_all(self, user_id: str = "default") -> list[UploadedFile]:
        """Get all uploaded files for a user."""
        pass


class AssetCategoryRepository(ABC):
    """Abstract repository for AssetCategory operations."""

    @abstractmethod
    def add(self, category: AssetCategory) -> AssetCategory:
        """Add a new asset category."""
        pass

    @abstractmethod
    def get_by_id(self, category_id: int, user_id: str = "default") -> AssetCategory | None:
        """Get an asset category by ID."""
        pass

    @abstractmethod
    def get_by_name(self, name: str, user_id: str = "default") -> AssetCategory | None:
        """Get an asset category by name."""
        pass

    @abstractmethod
    def get_all(self, user_id: str = "default") -> list[AssetCategory]:
        """Get all asset categories for a user."""
        pass

    @abstractmethod
    def delete(self, category_id: int, user_id: str = "default") -> bool:
        """Delete an asset category."""
        pass


class AssetSubCategoryRepository(ABC):
    """Abstract repository for AssetSubCategory operations."""

    @abstractmethod
    def add(self, subcategory: AssetSubCategory) -> AssetSubCategory:
        """Add a new asset subcategory."""
        pass

    @abstractmethod
    def get_by_id(
        self, subcategory_id: int, user_id: str = "default"
    ) -> AssetSubCategory | None:
        """Get an asset subcategory by ID."""
        pass

    @abstractmethod
    def get_by_name(self, name: str, user_id: str = "default") -> AssetSubCategory | None:
        """Get an asset subcategory by name."""
        pass

    @abstractmethod
    def get_by_category(
        self, category_id: int, user_id: str = "default"
    ) -> list[AssetSubCategory]:
        """Get all subcategories for a category."""
        pass

    @abstractmethod
    def delete(self, subcategory_id: int, user_id: str = "default") -> bool:
        """Delete an asset subcategory."""
        pass


class AssetValueRepository(ABC):
    """Abstract repository for AssetValue operations."""

    @abstractmethod
    def upsert(self, asset_value: AssetValue) -> AssetValue:
        """Insert or update an asset value."""
        pass

    @abstractmethod
    def get(
        self,
        category_id: int,
        subcategory_id: int | None = None,
        user_id: str = "default",
    ) -> AssetValue | None:
        """Get asset value by category and optional subcategory."""
        pass

    @abstractmethod
    def get_all(self, user_id: str = "default") -> list[AssetValue]:
        """Get all asset values for a user."""
        pass

    @abstractmethod
    def delete(
        self,
        category_id: int,
        subcategory_id: int | None = None,
        user_id: str = "default",
    ) -> bool:
        """Delete an asset value."""
        pass


class AssetValueHistoryRepository(ABC):
    """Abstract repository for AssetValueHistory operations."""

    @abstractmethod
    def add(self, record: AssetValueHistory) -> AssetValueHistory:
        """Add a new asset value history snapshot."""
        pass

    @abstractmethod
    def get_all(self, user_id: str = "default") -> list[AssetValueHistory]:
        """Get all asset value history records for a user, ordered by captured_at ascending."""
        pass


class ProfileRepository(ABC):
    """Abstract repository for Profile operations."""

    @abstractmethod
    def get(self, user_id: str) -> Profile | None:
        """Get a profile by user_id."""
        pass

    @abstractmethod
    def create(self, profile: Profile) -> Profile:
        """Create a new profile."""
        pass

    @abstractmethod
    def update(self, profile: Profile) -> Profile | None:
        """Update an existing profile. Returns None if not found."""
        pass

    @abstractmethod
    def delete(self, user_id: str) -> bool:
        """Delete a profile."""
        pass

    @abstractmethod
    def exists(self, user_id: str) -> bool:
        """Check if a profile exists."""
        pass
