from datetime import datetime
from enum import Enum

from sqlalchemy import JSON
from sqlmodel import Field, SQLModel


class BankEnum(str, Enum):
    BOA = "Bank of America"
    DISCOVER = "Discover"
    CITIBANK = "Citibank"
    CHASE = "Chase"
    AMEX = "Amex"
    CAPITAL_ONE = "Capital One"



class CategoryEnum(str, Enum):
    COFFEE = "Coffee"
    UTILITIES = "Utilities"
    INSURANCE = "Insurance"
    GROCERIES = "Groceries"
    TRANSIT = "Transit"
    SUBSCRIPTIONS = "Subscriptions"
    TRAVEL = "Travel"
    FEES = "Fees"
    SHOPPING = "Shopping"
    RESTAURANTS = "Restaurants"
    OTHER = "Other"

    @classmethod
    def values(cls):
        return list(map(lambda c: c.value, cls))


class Transaction(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    user_id: str = Field(default="default")
    date: datetime
    description: str
    amount: float
    category: CategoryEnum | None = Field(nullable=True, default=None)
    is_expense: bool = Field(default=True)
    uploaded_file_id: int | None = Field(default=None, foreign_key="uploadedfile.id")


class UploadedFile(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    user_id: str = Field(default="default")
    filename: str
    content_hash: str
    bank: BankEnum
    uploaded_at: datetime = Field(default_factory=datetime.utcnow)


class AssetCategory(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    user_id: str = Field(default="default")
    name: str = Field(unique=True)
    description: str | None = Field(default=None)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class AssetSubCategory(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    user_id: str = Field(default="default")
    name: str = Field(unique=True)
    description: str | None = Field(default=None)
    asset_category_id: int = Field(foreign_key="assetcategory.id")
    created_at: datetime = Field(default_factory=datetime.utcnow)


class AssetValue(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    user_id: str = Field(default="default")
    asset_category_id: int | None = Field(default=None, foreign_key="assetcategory.id")
    asset_subcategory_id: int | None = Field(default=None, foreign_key="assetsubcategory.id")
    value: float = Field(nullable=False)
    notes: str | None = Field(default=None)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class AssetValueHistory(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    user_id: str = Field(default="default")
    total_value: float
    captured_at: datetime = Field(default_factory=datetime.utcnow)


class Profile(SQLModel, table=True):
    user_id: str = Field(primary_key=True, unique=True)
    display_name: str
    email: str = Field(unique=True)
    currency: str = Field(default="USD")
    date_format: str = Field(default="YYYY-MM-DD")
    preferences: dict | None = Field(default=None, sa_type=JSON)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
