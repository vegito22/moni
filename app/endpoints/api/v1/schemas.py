"""Pydantic schemas for API request/response models."""

from datetime import datetime

from pydantic import BaseModel

from app.models import CategoryEnum


# Transaction schemas
class CreateTransactionRequest(BaseModel):
    date: datetime
    description: str
    amount: float
    category: CategoryEnum | None = None
    is_expense: bool = True
    user_id: str = "default"


class TransactionResponse(BaseModel):
    id: int
    user_id: str
    date: datetime
    description: str
    amount: float
    category: CategoryEnum | None = None
    is_expense: bool


# Asset schemas
class CreateAssetCategoryRequest(BaseModel):
    name: str
    description: str


class AssetSubCategoryResponse(BaseModel):
    id: int
    name: str
    description: str


class AssetCategoryResponse(BaseModel):
    id: int
    name: str
    description: str
    subcategories: list[AssetSubCategoryResponse] = []


class UpdateTransactionCategoryRequest(BaseModel):
    category: CategoryEnum | None = None


class AssetValueUpdateRequest(BaseModel):
    value: float


class AssetValueHistoryResponse(BaseModel):
    id: int
    total_value: float
    captured_at: datetime


# Profile preferences schemas
class AIProviderConfig(BaseModel):
    url: str | None = None
    model: str | None = None
    authorization: str | None = None


class FinancialSettings(BaseModel):
    monthly_budget: float | None = None
    monthly_income: float | None = None
    fixed_monthly_expenses: float | None = None


class ProfilePreferences(BaseModel):
    ai_provider: AIProviderConfig | None = None
    financial: FinancialSettings | None = None


# Profile schemas
class ProfileResponse(BaseModel):
    user_id: str
    display_name: str
    email: str
    currency: str = "USD"
    date_format: str = "YYYY-MM-DD"
    preferences: ProfilePreferences | None = None
    created_at: datetime
    updated_at: datetime


class CreateProfileRequest(BaseModel):
    display_name: str
    email: str
    currency: str = "USD"
    date_format: str = "YYYY-MM-DD"
    preferences: ProfilePreferences | None = None


class UpdateProfileRequest(BaseModel):
    display_name: str | None = None
    email: str | None = None
    currency: str | None = None
    date_format: str | None = None
    preferences: ProfilePreferences | None = None


# Assistant schemas
class AssistantRequest(BaseModel):
    message: str
    user_id: str = "default"
    include_metadata: bool = False  # If True, response includes processing metadata


class ToolCallMetadataResponse(BaseModel):
    name: str
    status: str
    duration_ms: int | None = None


class ResponseMetadataResponse(BaseModel):
    intent: str
    confidence: float
    tools_called: list[ToolCallMetadataResponse]
    observation_decision: str
    latency_ms: int
    follow_up_used: bool = False


class AssistantResponse(BaseModel):
    response: str
    metadata: ResponseMetadataResponse | None = None
