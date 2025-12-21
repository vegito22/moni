from datetime import datetime, timedelta

from app.models import CategoryEnum, Transaction
from app.repository.base import TransactionRepository


class TransactionService:
    """Service for transaction operations."""

    def __init__(self, transactions_repo: TransactionRepository):
        self.transactions_repo = transactions_repo

    def add_transaction(
        self,
        date: datetime,
        description: str,
        amount: float,
        category: CategoryEnum | None = None,
        is_expense: bool = True,
        user_id: str = "default",
    ) -> Transaction:
        """Add a single transaction."""
        transaction = Transaction(
            user_id=user_id,
            date=date,
            description=description,
            amount=amount,
            category=category,
            is_expense=is_expense,
        )
        return self.transactions_repo.add(transaction)

    def bulk_add_transactions(self, transactions: list[Transaction]) -> list[Transaction]:
        """Add multiple transactions at once."""
        return self.transactions_repo.bulk_add(transactions)

    def get_all_transactions(self, user_id: str = "default") -> list[Transaction]:
        """Get all transactions for a user."""
        return self.transactions_repo.get_all(user_id)

    def update_transaction_category(
        self, transaction_id: int, category: CategoryEnum | None, user_id: str = "default"
    ) -> Transaction | None:
        """Update the category of a transaction."""
        return self.transactions_repo.update_category(transaction_id, category, user_id)

    def get_analytics(self, user_id: str = "default") -> dict:
        """
        Get analytics for the specified number of months.

        Returns:
            dict: Contains total_expense, monthly_totals, and category_breakdown
        """
        end_date = datetime.now()
        start_date = end_date - timedelta(days=30 * 12)
        # Get previous month (last completed month)
        first_of_current_month = end_date.replace(day=1)
        last_month_date = first_of_current_month - timedelta(days=1)
        last_month_key = last_month_date.strftime("%Y-%m")

        # Get all expense transactions in the date range
        transactions = self.transactions_repo.get_by_date_range(
            start_date=start_date,
            end_date=end_date,
            user_id=user_id,
            is_expense=True,
        )

        if not transactions:
            return {
                "total_expense": 0.0,
                "last_month_expense": 0.0,
                "last_month_trend": 0.0,
                "monthly_totals": {},
                "category_breakdown": {},
                "avg_monthly_expenses": 0.0,
                "avg_last_3_month_expenses": 0.0,
                "total_transactions": 0,
                "monthly_totals_by_category": {}
            }
        
        # Calculate total expense
        total_expense = sum(t.amount for t in transactions)
        
        # Calculate monthly totals
        monthly_totals = {}
        category_breakdown = {}
        monthly_totals_by_category = {}
        
        for transaction in transactions:
            # Monthly totals (YYYY-MM format)
            month_key = transaction.date.strftime("%Y-%m")
            if month_key not in monthly_totals:
                monthly_totals[month_key] = 0.0
            monthly_totals[month_key] += transaction.amount
            
            # Category breakdown
            category_name = transaction.category.value if transaction.category else "Uncategorized"
            if category_name not in category_breakdown:
                category_breakdown[category_name] = 0.0
            category_breakdown[category_name] += transaction.amount

            # Monthly totals by category
            if month_key not in monthly_totals_by_category:
                monthly_totals_by_category[month_key] = {}
            if category_name not in monthly_totals_by_category[month_key]:
                monthly_totals_by_category[month_key][category_name] = 0.0
            monthly_totals_by_category[month_key][category_name] += transaction.amount
        
        # Calculate averages
        months_with_data = len(monthly_totals) if monthly_totals else 1
        avg_monthly_expenses = total_expense / months_with_data

        # Last month expense and trend vs average
        last_month_expense = monthly_totals.get(last_month_key, 0.0)
        last_month_trend = ((last_month_expense - avg_monthly_expenses) / avg_monthly_expenses * 100) if avg_monthly_expenses > 0 else 0.0

        return {
            "total_expense": round(total_expense, 2),
            "last_month_expense": round(last_month_expense, 2),
            "last_month_trend": round(last_month_trend, 1),
            "monthly_totals": {k: round(v, 2) for k, v in monthly_totals.items()},
            "category_breakdown": {k: round(v, 2) for k, v in category_breakdown.items()},
            "avg_monthly_expenses": round(avg_monthly_expenses, 2),
            "avg_last_3_month_expenses": round(sum(monthly_totals.get((end_date - timedelta(days=30 * i)).strftime("%Y-%m"), 0.0) for i in range(3)) / 3, 2),
            "total_transactions": len(transactions),
            "monthly_totals_by_category": {month: {cat: round(amount, 2) for cat, amount in cats.items()} for month, cats in monthly_totals_by_category.items()}
        }