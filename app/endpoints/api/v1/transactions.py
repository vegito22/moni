"""Transaction and analytics endpoints."""

from fastapi import APIRouter, Depends

from app.dependencies import get_profile_service, get_transaction_service, get_transactions_repo
from app.repository.base import TransactionRepository
from app.services.agent.agent_tools import TransactionTools
from app.services.profile import ProfileService
from app.services.transaction import TransactionService

from .schemas import CreateTransactionRequest, TransactionResponse, UpdateTransactionCategoryRequest

router = APIRouter(prefix="/transactions", tags=["transactions"])


@router.get("", response_model=list[TransactionResponse])
async def get_transactions(
    transaction_service: TransactionService = Depends(get_transaction_service),
):
    """Get all transactions."""
    return transaction_service.get_all_transactions()


@router.post("", response_model=TransactionResponse)
async def create_transaction(
    request: CreateTransactionRequest,
    transaction_service: TransactionService = Depends(get_transaction_service),
):
    """Create a new transaction."""
    transaction = transaction_service.add_transaction(
        date=request.date,
        description=request.description,
        amount=request.amount,
        category=request.category,
        is_expense=request.is_expense,
        user_id=request.user_id,
    )
    return transaction


@router.patch("/{transaction_id}/category", response_model=TransactionResponse)
async def update_transaction_category(
    transaction_id: int,
    request: UpdateTransactionCategoryRequest,
    transaction_service: TransactionService = Depends(get_transaction_service),
):
    """Update the category of a transaction."""
    transaction = transaction_service.update_transaction_category(
        transaction_id=transaction_id,
        category=request.category,
    )
    if not transaction:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Transaction not found")
    return transaction


# Analytics router (separate for clarity)
analytics_router = APIRouter(prefix="/analytics", tags=["analytics"])


@analytics_router.get("")
async def get_analytics(
    user_id: str = "default",
    transaction_service: TransactionService = Depends(get_transaction_service),
    profile_service: ProfileService = Depends(get_profile_service),
):
    """Get transaction analytics with budget and income data."""
    # Get transaction analytics
    analytics = transaction_service.get_analytics(user_id=user_id)

    # Get financial settings from profile
    profile = profile_service.get_profile(user_id)
    monthly_budget = None
    monthly_income = None
    fixed_monthly_expenses = None

    if profile and profile.preferences:
        financial = profile.preferences.get("financial", {})
        monthly_budget = financial.get("monthly_budget")
        monthly_income = financial.get("monthly_income")
        fixed_monthly_expenses = financial.get("fixed_monthly_expenses")

    # Include fixed monthly expenses in calculations
    if fixed_monthly_expenses and fixed_monthly_expenses > 0:
        monthly_totals = analytics.get("monthly_totals", {})
        monthly_totals_by_category = analytics.get("monthly_totals_by_category", {})
        num_months = len(monthly_totals) if monthly_totals else 0

        if num_months > 0:
            # Add fixed expenses to each month's total
            for month_key in monthly_totals:
                monthly_totals[month_key] = round(monthly_totals[month_key] + fixed_monthly_expenses, 2)
                # Add "Fixed" category to monthly breakdown
                if month_key not in monthly_totals_by_category:
                    monthly_totals_by_category[month_key] = {}
                monthly_totals_by_category[month_key]["Fixed"] = fixed_monthly_expenses

            # Add to category breakdown
            category_breakdown = analytics.get("category_breakdown", {})
            category_breakdown["Fixed"] = round(fixed_monthly_expenses * num_months, 2)
            analytics["category_breakdown"] = category_breakdown

            # Update totals and averages
            analytics["total_expense"] = round(analytics["total_expense"] + (fixed_monthly_expenses * num_months), 2)
            analytics["avg_monthly_expenses"] = round(analytics["total_expense"] / num_months, 2)
            analytics["last_month_expense"] = round(analytics["last_month_expense"] + fixed_monthly_expenses, 2)
            analytics["avg_last_3_month_expenses"] = round(analytics["avg_last_3_month_expenses"] + fixed_monthly_expenses, 2)

            # Recalculate trend
            if analytics["avg_monthly_expenses"] > 0:
                analytics["last_month_trend"] = round(
                    ((analytics["last_month_expense"] - analytics["avg_monthly_expenses"]) / analytics["avg_monthly_expenses"]) * 100,
                    1
                )

            analytics["monthly_totals"] = monthly_totals
            analytics["monthly_totals_by_category"] = monthly_totals_by_category

    # Add financial settings to analytics response
    analytics["monthly_budget"] = monthly_budget
    analytics["monthly_income"] = monthly_income
    analytics["fixed_monthly_expenses"] = fixed_monthly_expenses

    return analytics


@analytics_router.get("/recurring")
async def get_recurring_transactions(
    user_id: str = "default",
    min_occurrences: int = 3,
    transactions_repo: TransactionRepository = Depends(get_transactions_repo),
):
    """Detect recurring transactions (subscriptions, bills, memberships)."""
    tools = TransactionTools(transactions_repo)
    return tools.get_recurring_transactions(
        min_occurrences=min_occurrences,
        user_id=user_id,
    )
