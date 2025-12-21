"""SQLite/SQLModel implementations of repository interfaces."""

from datetime import datetime

from sqlmodel import Session, select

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
from app.repository.base import (
    AssetCategoryRepository,
    AssetSubCategoryRepository,
    AssetValueHistoryRepository,
    AssetValueRepository,
    ProfileRepository,
    TransactionRepository,
    UploadedFileRepository,
)


class SqliteTransactionRepository(TransactionRepository):
    """SQLite implementation for TransactionRepository."""

    def __init__(self, session: Session):
        self._session = session

    def add(self, transaction: Transaction) -> Transaction:
        self._session.add(transaction)
        self._session.commit()
        self._session.refresh(transaction)
        return transaction

    def bulk_add(self, transactions: list[Transaction]) -> list[Transaction]:
        self._session.add_all(transactions)
        self._session.commit()
        for txn in transactions:
            self._session.refresh(txn)
        return transactions

    def get_all(self, user_id: str = "default") -> list[Transaction]:
        statement = select(Transaction).where(Transaction.user_id == user_id)
        return list(self._session.exec(statement).all())

    def get_by_date_range(
        self,
        start_date: datetime,
        end_date: datetime,
        user_id: str = "default",
        is_expense: bool | None = None,
    ) -> list[Transaction]:
        statement = select(Transaction).where(
            Transaction.date >= start_date,
            Transaction.date <= end_date,
            Transaction.user_id == user_id,
        )

        if is_expense is not None:
            statement = statement.where(Transaction.is_expense == is_expense)

        statement = statement.order_by(Transaction.date)
        return list(self._session.exec(statement).all())

    def get_by_category(
        self, category: str, user_id: str = "default"
    ) -> list[Transaction]:
        statement = (
            select(Transaction)
            .where(Transaction.user_id == user_id, Transaction.category == category)
            .order_by(Transaction.date.desc())
        )
        return list(self._session.exec(statement).all())

    def search(
        self, query: str, user_id: str = "default", limit: int = 50
    ) -> list[Transaction]:
        statement = (
            select(Transaction)
            .where(
                Transaction.user_id == user_id,
                Transaction.description.ilike(f"%{query}%"),
            )
            .order_by(Transaction.date.desc())
            .limit(limit)
        )
        return list(self._session.exec(statement).all())

    def get_by_id(
        self, transaction_id: int, user_id: str = "default"
    ) -> Transaction | None:
        statement = select(Transaction).where(
            Transaction.id == transaction_id, Transaction.user_id == user_id
        )
        return self._session.exec(statement).first()

    def update_category(
        self, transaction_id: int, category: str | None, user_id: str = "default"
    ) -> Transaction | None:
        transaction = self.get_by_id(transaction_id, user_id)
        if not transaction:
            return None
        transaction.category = category
        self._session.commit()
        self._session.refresh(transaction)
        return transaction


class SqliteUploadedFileRepository(UploadedFileRepository):
    """SQLite implementation for UploadedFileRepository."""

    def __init__(self, session: Session):
        self._session = session

    def add(self, uploaded_file: UploadedFile) -> UploadedFile:
        self._session.add(uploaded_file)
        self._session.commit()
        self._session.refresh(uploaded_file)
        return uploaded_file

    def find_by_hash(
        self, content_hash: str, filename: str, bank: BankEnum
    ) -> UploadedFile | None:
        statement = select(UploadedFile).where(
            UploadedFile.content_hash == content_hash,
            UploadedFile.filename == filename,
            UploadedFile.bank == bank,
        )
        return self._session.exec(statement).first()

    def get_all(self, user_id: str = "default") -> list[UploadedFile]:
        statement = select(UploadedFile).where(UploadedFile.user_id == user_id)
        return list(self._session.exec(statement).all())


class SqliteAssetCategoryRepository(AssetCategoryRepository):
    """SQLite implementation for AssetCategoryRepository."""

    def __init__(self, session: Session):
        self._session = session

    def add(self, category: AssetCategory) -> AssetCategory:
        self._session.add(category)
        self._session.commit()
        self._session.refresh(category)
        return category

    def get_by_id(
        self, category_id: int, user_id: str = "default"
    ) -> AssetCategory | None:
        statement = select(AssetCategory).where(
            AssetCategory.id == category_id, AssetCategory.user_id == user_id
        )
        return self._session.exec(statement).first()

    def get_by_name(self, name: str, user_id: str = "default") -> AssetCategory | None:
        statement = select(AssetCategory).where(
            AssetCategory.name == name, AssetCategory.user_id == user_id
        )
        return self._session.exec(statement).first()

    def get_all(self, user_id: str = "default") -> list[AssetCategory]:
        statement = select(AssetCategory).where(AssetCategory.user_id == user_id)
        return list(self._session.exec(statement).all())

    def delete(self, category_id: int, user_id: str = "default") -> bool:
        category = self.get_by_id(category_id, user_id)
        if category:
            self._session.delete(category)
            self._session.commit()
            return True
        return False


class SqliteAssetSubCategoryRepository(AssetSubCategoryRepository):
    """SQLite implementation for AssetSubCategoryRepository."""

    def __init__(self, session: Session):
        self._session = session

    def add(self, subcategory: AssetSubCategory) -> AssetSubCategory:
        self._session.add(subcategory)
        self._session.commit()
        self._session.refresh(subcategory)
        return subcategory

    def get_by_id(
        self, subcategory_id: int, user_id: str = "default"
    ) -> AssetSubCategory | None:
        statement = select(AssetSubCategory).where(
            AssetSubCategory.id == subcategory_id, AssetSubCategory.user_id == user_id
        )
        return self._session.exec(statement).first()

    def get_by_name(
        self, name: str, user_id: str = "default"
    ) -> AssetSubCategory | None:
        statement = select(AssetSubCategory).where(
            AssetSubCategory.name == name, AssetSubCategory.user_id == user_id
        )
        return self._session.exec(statement).first()

    def get_by_category(
        self, category_id: int, user_id: str = "default"
    ) -> list[AssetSubCategory]:
        statement = select(AssetSubCategory).where(
            AssetSubCategory.asset_category_id == category_id,
            AssetSubCategory.user_id == user_id,
        )
        return list(self._session.exec(statement).all())

    def delete(self, subcategory_id: int, user_id: str = "default") -> bool:
        subcategory = self.get_by_id(subcategory_id, user_id)
        if subcategory:
            self._session.delete(subcategory)
            self._session.commit()
            return True
        return False


class SqliteAssetValueRepository(AssetValueRepository):
    """SQLite implementation for AssetValueRepository."""

    def __init__(self, session: Session):
        self._session = session

    def upsert(self, asset_value: AssetValue) -> AssetValue:
        # Check if a value already exists for this category/subcategory combination
        existing = self.get(
            category_id=asset_value.asset_category_id,
            subcategory_id=asset_value.asset_subcategory_id,
            user_id=asset_value.user_id,
        )

        if existing:
            # Update the existing record
            existing.value = asset_value.value
            existing.notes = asset_value.notes
            self._session.commit()
            self._session.refresh(existing)
            return existing
        else:
            # Insert new record
            self._session.add(asset_value)
            self._session.commit()
            self._session.refresh(asset_value)
            return asset_value

    def get(
        self,
        category_id: int,
        subcategory_id: int | None = None,
        user_id: str = "default",
    ) -> AssetValue | None:
        statement = select(AssetValue).where(
            AssetValue.asset_category_id == category_id,
            AssetValue.asset_subcategory_id == subcategory_id,
            AssetValue.user_id == user_id,
        )
        return self._session.exec(statement).first()

    def get_all(self, user_id: str = "default") -> list[AssetValue]:
        statement = select(AssetValue).where(AssetValue.user_id == user_id)
        return list(self._session.exec(statement).all())

    def delete(
        self,
        category_id: int,
        subcategory_id: int | None = None,
        user_id: str = "default",
    ) -> bool:
        asset_value = self.get(category_id, subcategory_id, user_id)
        if asset_value:
            self._session.delete(asset_value)
            self._session.commit()
            return True
        return False


class SqliteAssetValueHistoryRepository(AssetValueHistoryRepository):
    """SQLite implementation for AssetValueHistoryRepository."""

    def __init__(self, session: Session):
        self._session = session

    def add(self, record: AssetValueHistory) -> AssetValueHistory:
        self._session.add(record)
        self._session.commit()
        self._session.refresh(record)
        return record

    def get_all(self, user_id: str = "default") -> list[AssetValueHistory]:
        statement = (
            select(AssetValueHistory)
            .where(AssetValueHistory.user_id == user_id)
            .order_by(AssetValueHistory.captured_at.asc())
        )
        return list(self._session.exec(statement).all())


class SqliteProfileRepository(ProfileRepository):
    """SQLite implementation for ProfileRepository."""

    def __init__(self, session: Session):
        self._session = session

    def get(self, user_id: str) -> Profile | None:
        statement = select(Profile).where(Profile.user_id == user_id)
        return self._session.exec(statement).first()

    def create(self, profile: Profile) -> Profile:
        self._session.add(profile)
        self._session.commit()
        self._session.refresh(profile)
        return profile

    def update(self, profile: Profile) -> Profile | None:
        existing = self.get(profile.user_id)
        if not existing:
            return None

        # Update fields
        existing.display_name = profile.display_name
        existing.email = profile.email
        existing.currency = profile.currency
        existing.date_format = profile.date_format
        existing.preferences = profile.preferences
        existing.updated_at = datetime.utcnow()

        self._session.commit()
        self._session.refresh(existing)
        return existing

    def delete(self, user_id: str) -> bool:
        profile = self.get(user_id)
        if profile:
            self._session.delete(profile)
            self._session.commit()
            return True
        return False

    def exists(self, user_id: str) -> bool:
        return self.get(user_id) is not None


# Backward compatibility aliases (deprecated - use new names)
SqliteTransactionsRepository = SqliteTransactionRepository
SqliteUploadedFilesRepository = SqliteUploadedFileRepository
SqliteAssetCategoryRepository = SqliteAssetCategoryRepository
SqliteAssetSubCategoryRepository = SqliteAssetSubCategoryRepository
SqliteAssetValueRepository = SqliteAssetValueRepository
SqliteProfileRepository = SqliteProfileRepository
