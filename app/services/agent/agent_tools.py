"""
Agent tools for the AI Financial Advisor.

Based on AGENT_SPEC.md v2.0 - All tools return structured JSON data.
The LLM never performs arithmetic; all calculations are done here.
"""

from calendar import monthrange
from datetime import datetime, timedelta
from statistics import mean, median
from typing import Any

from app.models import CategoryEnum
from app.repository.base import TransactionRepository


class TransactionTools:
    """
    Deterministic tools for querying and analyzing transactions.

    All calculations happen here - the LLM only references these results.
    """

    def __init__(self, transactions_repo: TransactionRepository):
        self.transactions_repo = transactions_repo

    def _parse_date(self, date_str: str | None) -> datetime | None:
        """Parse date string to datetime."""
        if not date_str:
            return None
        try:
            return datetime.strptime(date_str, "%Y-%m-%d")
        except ValueError:
            return None

    def _get_period_dates(
        self,
        period_type: str,
        num_periods: int,
        end_date: datetime | None = None,
    ) -> list[tuple[datetime, datetime, str]]:
        """
        Calculate date ranges for periods.

        Returns list of (start_date, end_date, label) tuples.
        """
        if end_date is None:
            end_date = datetime.utcnow()

        periods = []

        if period_type == "week":
            # Go back to end of the reference week
            days_since_sunday = (end_date.weekday() + 1) % 7
            week_end = end_date - timedelta(days=days_since_sunday)
            week_end = week_end.replace(hour=23, minute=59, second=59)

            for i in range(num_periods):
                period_end = week_end - timedelta(weeks=i)
                period_start = period_end - timedelta(days=6)
                period_start = period_start.replace(hour=0, minute=0, second=0)
                label = f"Week of {period_start.strftime('%b %d, %Y')}"
                periods.append((period_start, period_end, label))

        elif period_type == "month":
            # Start from the month containing end_date
            year, month = end_date.year, end_date.month

            for i in range(num_periods):
                # Calculate the target month
                target_month = month - i
                target_year = year
                while target_month <= 0:
                    target_month += 12
                    target_year -= 1

                # Get first and last day of month
                first_day = datetime(target_year, target_month, 1)
                last_day_num = monthrange(target_year, target_month)[1]
                last_day = datetime(target_year, target_month, last_day_num, 23, 59, 59)

                label = first_day.strftime("%B %Y")
                periods.append((first_day, last_day, label))

        elif period_type == "quarter":
            # Calculate current quarter
            current_quarter = (end_date.month - 1) // 3
            year = end_date.year

            for i in range(num_periods):
                target_quarter = current_quarter - i
                target_year = year
                while target_quarter < 0:
                    target_quarter += 4
                    target_year -= 1

                # Quarter months: Q1=1-3, Q2=4-6, Q3=7-9, Q4=10-12
                start_month = target_quarter * 3 + 1
                end_month = start_month + 2

                first_day = datetime(target_year, start_month, 1)
                last_day_num = monthrange(target_year, end_month)[1]
                last_day = datetime(target_year, end_month, last_day_num, 23, 59, 59)

                label = f"Q{target_quarter + 1} {target_year}"
                periods.append((first_day, last_day, label))

        # Reverse to get chronological order
        periods.reverse()
        return periods

    def _get_bank_name_from_account_id(self, account_id: str) -> str | None:
        """Extract bank name from account_id (e.g., 'acc_000' -> bank name)."""
        # Get account list to map account_id to bank
        accounts = self.get_account_list()
        for acc in accounts.get("accounts", []):
            if acc["id"] == account_id:
                return acc["institution"]
        return None

    def search_transactions(
        self,
        query: str | None = None,
        category: str | None = None,
        start_date: str | None = None,
        end_date: str | None = None,
        min_amount: float | None = None,
        max_amount: float | None = None,
        account_id: str | None = None,
        limit: int = 50,
        sort_by: str = "date",
        sort_order: str = "desc",
        user_id: str = "default",
    ) -> dict[str, Any]:
        """
        Search and filter transactions.

        Returns structured data per AGENT_SPEC.md section 4.1.
        """
        parsed_start = self._parse_date(start_date)
        parsed_end = self._parse_date(end_date)

        # Resolve account_id to bank name for filtering
        filter_bank = None
        if account_id:
            filter_bank = self._get_bank_name_from_account_id(account_id)

        # Get transactions
        if parsed_start and parsed_end:
            transactions = self.transactions_repo.get_by_date_range(
                start_date=parsed_start,
                end_date=parsed_end,
                user_id=user_id,
            )
        else:
            transactions = self.transactions_repo.get_all(user_id=user_id)

        # Apply filters
        results = []
        for txn in transactions:
            # Query filter (case-insensitive search)
            if query and query.lower() not in txn.description.lower():
                continue

            # Category filter
            if category:
                txn_category = txn.category.value if txn.category else "other"
                if category.lower() != txn_category.lower():
                    continue

            # Account/bank filter
            if filter_bank:
                txn_bank = txn.bank.value if txn.bank else None
                if txn_bank != filter_bank:
                    continue

            # Amount filters
            if min_amount is not None and txn.amount < min_amount:
                continue
            if max_amount is not None and txn.amount > max_amount:
                continue

            results.append(txn)

        # Sort
        if sort_by == "amount":
            results.sort(key=lambda x: x.amount, reverse=(sort_order == "desc"))
        elif sort_by == "merchant" or sort_by == "description":
            results.sort(key=lambda x: x.description.lower(), reverse=(sort_order == "desc"))
        else:  # date
            results.sort(key=lambda x: x.date, reverse=(sort_order == "desc"))

        total_count = len(results)

        # Limit results
        limit = min(limit, 200)
        limited_results = results[:limit]
        has_more = total_count > limit

        # Format response per spec (includes account_name per section 4.1)
        transactions_data = []
        for txn in limited_results:
            transactions_data.append({
                "id": f"txn_{txn.id}",
                "date": txn.date.strftime("%Y-%m-%d"),
                "merchant": txn.description,
                "category": txn.category.value if txn.category else "other",
                "amount": round(txn.amount, 2),
                "account_name": f"{txn.bank.value} Account" if txn.bank else "Unknown Account",
                "is_expense": txn.is_expense,
            })

        return {
            "transactions": transactions_data,
            "total_count": total_count,
            "returned_count": len(limited_results),
            "has_more": has_more,
        }

    def get_transaction_stats(
        self,
        category: str | None = None,
        start_date: str | None = None,
        end_date: str | None = None,
        group_by: str | None = None,
        account_id: str | None = None,
        user_id: str = "default",
    ) -> dict[str, Any]:
        """
        Compute statistical summaries over transactions.

        Returns structured data per AGENT_SPEC.md section 4.2.
        Supports group_by: category, merchant, month, week, account
        """
        parsed_start = self._parse_date(start_date)
        parsed_end = self._parse_date(end_date)

        # Resolve account_id to bank name for filtering
        filter_bank = None
        if account_id:
            filter_bank = self._get_bank_name_from_account_id(account_id)

        # Get transactions
        if parsed_start and parsed_end:
            transactions = self.transactions_repo.get_by_date_range(
                start_date=parsed_start,
                end_date=parsed_end,
                user_id=user_id,
            )
        else:
            transactions = self.transactions_repo.get_all(user_id=user_id)

        # Apply category filter
        if category:
            transactions = [
                t for t in transactions
                if t.category and t.category.value.lower() == category.lower()
            ]

        # Apply account/bank filter
        if filter_bank:
            transactions = [
                t for t in transactions
                if t.bank and t.bank.value == filter_bank
            ]

        # Filter to expenses only for spending stats
        expense_transactions = [t for t in transactions if t.is_expense]

        if not expense_transactions:
            return {
                "period": {
                    "start_date": start_date,
                    "end_date": end_date,
                },
                "summary": {
                    "total_amount": 0,
                    "transaction_count": 0,
                    "average_amount": 0,
                    "median_amount": 0,
                    "min_amount": 0,
                    "max_amount": 0,
                },
                "breakdown": [],
            }

        amounts = [t.amount for t in expense_transactions]
        total = sum(amounts)

        # Calculate breakdown
        breakdown = []
        if group_by == "category" or group_by is None:
            category_totals: dict[str, dict] = {}
            for txn in expense_transactions:
                cat = txn.category.value if txn.category else "other"
                if cat not in category_totals:
                    category_totals[cat] = {"total": 0, "count": 0}
                category_totals[cat]["total"] += txn.amount
                category_totals[cat]["count"] += 1

            for cat, data in sorted(category_totals.items(), key=lambda x: x[1]["total"], reverse=True):
                pct = (data["total"] / total * 100) if total > 0 else 0
                breakdown.append({
                    "group": cat,
                    "total_amount": round(data["total"], 2),
                    "transaction_count": data["count"],
                    "percentage_of_total": round(pct, 1),
                })

        elif group_by == "merchant":
            merchant_totals: dict[str, dict] = {}
            for txn in expense_transactions:
                merchant = txn.description[:30]  # Truncate long names
                if merchant not in merchant_totals:
                    merchant_totals[merchant] = {"total": 0, "count": 0}
                merchant_totals[merchant]["total"] += txn.amount
                merchant_totals[merchant]["count"] += 1

            for merchant, data in sorted(merchant_totals.items(), key=lambda x: x[1]["total"], reverse=True)[:20]:
                pct = (data["total"] / total * 100) if total > 0 else 0
                breakdown.append({
                    "group": merchant,
                    "total_amount": round(data["total"], 2),
                    "transaction_count": data["count"],
                    "percentage_of_total": round(pct, 1),
                })

        elif group_by == "month":
            month_totals: dict[str, dict] = {}
            for txn in expense_transactions:
                month_key = txn.date.strftime("%Y-%m")
                if month_key not in month_totals:
                    month_totals[month_key] = {"total": 0, "count": 0}
                month_totals[month_key]["total"] += txn.amount
                month_totals[month_key]["count"] += 1

            for month, data in sorted(month_totals.items()):
                pct = (data["total"] / total * 100) if total > 0 else 0
                breakdown.append({
                    "group": month,
                    "total_amount": round(data["total"], 2),
                    "transaction_count": data["count"],
                    "percentage_of_total": round(pct, 1),
                })

        elif group_by == "week":
            # Group by ISO week (YYYY-Www format)
            week_totals: dict[str, dict] = {}
            for txn in expense_transactions:
                # ISO week format: 2025-W02
                iso_cal = txn.date.isocalendar()
                week_key = f"{iso_cal.year}-W{iso_cal.week:02d}"
                if week_key not in week_totals:
                    week_totals[week_key] = {"total": 0, "count": 0}
                week_totals[week_key]["total"] += txn.amount
                week_totals[week_key]["count"] += 1

            for week, data in sorted(week_totals.items()):
                pct = (data["total"] / total * 100) if total > 0 else 0
                breakdown.append({
                    "group": week,
                    "total_amount": round(data["total"], 2),
                    "transaction_count": data["count"],
                    "percentage_of_total": round(pct, 1),
                })

        elif group_by == "account":
            # Group by bank/account
            account_totals: dict[str, dict] = {}
            for txn in expense_transactions:
                account = txn.bank.value if txn.bank else "Unknown"
                if account not in account_totals:
                    account_totals[account] = {"total": 0, "count": 0}
                account_totals[account]["total"] += txn.amount
                account_totals[account]["count"] += 1

            for account, data in sorted(account_totals.items(), key=lambda x: x[1]["total"], reverse=True):
                pct = (data["total"] / total * 100) if total > 0 else 0
                breakdown.append({
                    "group": account,
                    "total_amount": round(data["total"], 2),
                    "transaction_count": data["count"],
                    "percentage_of_total": round(pct, 1),
                })

        return {
            "period": {
                "start_date": start_date or (min(t.date for t in expense_transactions).strftime("%Y-%m-%d") if expense_transactions else None),
                "end_date": end_date or (max(t.date for t in expense_transactions).strftime("%Y-%m-%d") if expense_transactions else None),
            },
            "summary": {
                "total_amount": round(total, 2),
                "transaction_count": len(expense_transactions),
                "average_amount": round(mean(amounts), 2),
                "median_amount": round(median(amounts), 2),
                "min_amount": round(min(amounts), 2),
                "max_amount": round(max(amounts), 2),
            },
            "breakdown": breakdown,
        }

    def get_spending_trends(
        self,
        category: str | None = None,
        period_type: str = "month",
        num_periods: int = 3,
        end_date: str | None = None,
        comparison_mode: str = "sequential",
        user_id: str = "default",
    ) -> dict[str, Any]:
        """
        Analyze spending trends over time.

        Returns structured data per AGENT_SPEC.md section 4.3.
        """
        parsed_end = self._parse_date(end_date) or datetime.utcnow()

        # Get period date ranges
        periods = self._get_period_dates(period_type, num_periods, parsed_end)

        # Get all transactions in the date range
        if periods:
            overall_start = periods[0][0]
            overall_end = periods[-1][1]
            transactions = self.transactions_repo.get_by_date_range(
                start_date=overall_start,
                end_date=overall_end,
                user_id=user_id,
            )
        else:
            transactions = []

        # Filter by category if specified
        if category:
            transactions = [
                t for t in transactions
                if t.category and t.category.value.lower() == category.lower()
            ]

        # Filter to expenses
        expense_transactions = [t for t in transactions if t.is_expense]

        # Calculate totals per period
        period_data = []
        for start, end, label in periods:
            period_txns = [
                t for t in expense_transactions
                if start <= t.date <= end
            ]
            total = sum(t.amount for t in period_txns)
            period_data.append({
                "period_label": label,
                "start_date": start.strftime("%Y-%m-%d"),
                "end_date": end.strftime("%Y-%m-%d"),
                "total_amount": round(total, 2),
                "transaction_count": len(period_txns),
            })

        # Calculate trend
        amounts = [p["total_amount"] for p in period_data]
        if len(amounts) >= 2 and amounts[0] > 0:
            first_amount = amounts[0]
            last_amount = amounts[-1]
            absolute_change = last_amount - first_amount
            percentage_change = (absolute_change / first_amount) * 100

            if percentage_change > 5:
                direction = "increasing"
            elif percentage_change < -5:
                direction = "decreasing"
            else:
                direction = "stable"

            trend = {
                "direction": direction,
                "absolute_change": round(absolute_change, 2),
                "percentage_change": round(percentage_change, 1),
                "average_per_period": round(mean(amounts), 2) if amounts else 0,
            }
        else:
            trend = {
                "direction": "insufficient_data",
                "absolute_change": 0,
                "percentage_change": 0,
                "average_per_period": round(mean(amounts), 2) if amounts else 0,
            }

        return {
            "category": category or "all",
            "period_type": period_type,
            "periods": period_data,
            "trend": trend,
        }

    def get_category_list(self, user_id: str = "default") -> dict[str, Any]:
        """
        Return available spending categories.

        Returns structured data per AGENT_SPEC.md section 4.4.
        """
        # Get all transactions to count by category
        transactions = self.transactions_repo.get_all(user_id=user_id)

        category_counts: dict[str, int] = {}
        for txn in transactions:
            cat = txn.category.value if txn.category else "other"
            category_counts[cat] = category_counts.get(cat, 0) + 1

        # Build category list from enum
        categories = []
        for cat_enum in CategoryEnum:
            categories.append({
                "id": cat_enum.value.lower(),
                "display_name": cat_enum.value,
                "transaction_count": category_counts.get(cat_enum.value, 0),
            })

        # Sort by transaction count
        categories.sort(key=lambda x: x["transaction_count"], reverse=True)

        return {"categories": categories}

    def get_account_list(self, user_id: str = "default") -> dict[str, Any]:
        """
        Return user's linked financial accounts.

        Returns structured data per AGENT_SPEC.md section 4.5.

        Note: Currently returns banks from transactions since we don't
        have a separate accounts table. In production, this would query
        an accounts repository.
        """
        # Get unique banks from transactions
        transactions = self.transactions_repo.get_all(user_id=user_id)

        banks: dict[str, datetime] = {}
        for txn in transactions:
            if txn.bank:
                bank_name = txn.bank.value
                if bank_name not in banks or txn.date > banks[bank_name]:
                    banks[bank_name] = txn.date

        accounts = []
        for i, (bank_name, last_date) in enumerate(banks.items()):
            accounts.append({
                "id": f"acc_{i:03d}",
                "name": f"{bank_name} Account",
                "type": "checking",  # Default type
                "institution": bank_name,
                "last_synced": last_date.isoformat() + "Z",
            })

        return {"accounts": accounts}

    def get_recurring_transactions(
        self,
        min_occurrences: int = 3,
        amount_tolerance: float = 0.15,
        category: str | None = None,
        include_all_categories: bool = False,
        user_id: str = "default",
    ) -> dict[str, Any]:
        """
        Detect recurring transactions (subscriptions, memberships, regular bills).

        Algorithm:
        1. Group transactions by normalized merchant name
        2. Filter out unlikely subscription categories (Travel, Restaurants, etc.)
        3. Check for amount consistency
        4. Analyze intervals between transactions
        5. Identify regular patterns (weekly, monthly, yearly)
        6. Return subscriptions with frequency and cost analysis

        Args:
            min_occurrences: Minimum number of times a transaction must occur (default: 3)
            amount_tolerance: How much amounts can vary as a percentage (default: 0.15 = 15%)
            category: Optional category filter
            include_all_categories: If True, don't exclude unlikely categories
            user_id: User ID for the query

        Returns:
            Dict with detected recurring transactions and summary stats
        """
        from collections import defaultdict
        import re

        # Categories unlikely to be subscriptions (one-time purchases, variable spending)
        EXCLUDED_CATEGORIES = {"Travel", "Restaurants", "Shopping", "Groceries"}

        # Categories that commonly have variable amounts (utilities)
        VARIABLE_AMOUNT_CATEGORIES = {"Utilities"}

        # Get all transactions
        transactions = self.transactions_repo.get_all(user_id=user_id)

        # Filter to expenses with positive amounts (exclude refunds/credits)
        expenses = [t for t in transactions if t.is_expense and t.amount > 0]

        # Apply category filter if specified
        if category:
            expenses = [
                t for t in expenses
                if t.category and t.category.value.lower() == category.lower()
            ]
        elif not include_all_categories:
            # Exclude unlikely subscription categories
            expenses = [
                t for t in expenses
                if not t.category or t.category.value not in EXCLUDED_CATEGORIES
            ]

        if not expenses:
            return {
                "recurring_transactions": [],
                "summary": {
                    "total_monthly_cost": 0,
                    "total_annual_cost": 0,
                    "subscription_count": 0,
                },
                "message": "No transactions found to analyze",
            }

        # Normalize merchant names for grouping
        def normalize_merchant(name: str) -> str:
            """Normalize merchant name for grouping similar transactions."""
            name = name.lower().strip()
            # Remove common suffixes/prefixes
            name = re.sub(r'\s*(inc|llc|corp|ltd|co|#\d+|\*+|www\.|\.com|\.net)\.?\s*', '', name)
            # Remove transaction IDs and dates
            name = re.sub(r'\s*\d{4,}.*$', '', name)
            # Remove special characters
            name = re.sub(r'[^a-z0-9\s]', ' ', name)
            # Collapse multiple spaces
            name = re.sub(r'\s+', ' ', name).strip()
            return name[:30]  # Truncate for grouping

        # Group transactions by normalized merchant
        merchant_groups: dict[str, list] = defaultdict(list)
        for txn in expenses:
            normalized = normalize_merchant(txn.description)
            if normalized:
                merchant_groups[normalized].append(txn)

        # Analyze each group for recurring patterns
        recurring = []

        for merchant_key, txns in merchant_groups.items():
            if len(txns) < min_occurrences:
                continue

            # Sort by date
            txns.sort(key=lambda x: x.date)

            # Get amounts and category
            amounts = [t.amount for t in txns]
            avg_amount = sum(amounts) / len(amounts)
            txn_category = txns[-1].category.value if txns[-1].category else "Misc"

            # Check amount consistency (within tolerance)
            # Allow more variance for utility-type categories
            amount_variance = max(amounts) - min(amounts)
            effective_tolerance = amount_tolerance * 2 if txn_category in VARIABLE_AMOUNT_CATEGORIES else amount_tolerance

            if avg_amount > 0 and (amount_variance / avg_amount) > effective_tolerance:
                # Amounts vary too much - likely not a subscription
                continue

            # Calculate intervals between transactions
            intervals = []
            for i in range(1, len(txns)):
                days = (txns[i].date - txns[i-1].date).days
                if days > 0:
                    intervals.append(days)

            if not intervals:
                continue

            avg_interval = sum(intervals) / len(intervals)

            # Check interval consistency - subscriptions should be regular
            if len(intervals) >= 2:
                interval_variance = max(intervals) - min(intervals)
                # If intervals are too inconsistent, skip (unless very few data points)
                max_allowed_variance = max(10, avg_interval * 0.3)  # 30% of interval or 10 days
                if interval_variance > max_allowed_variance:
                    continue

            # Determine frequency based on average interval (only monthly)
            frequency = None
            estimated_monthly = 0
            confidence = 0.0

            if 25 <= avg_interval <= 35:
                frequency = "monthly"
                estimated_monthly = avg_amount
                confidence = 0.9

            if frequency:
                # Check interval consistency for confidence adjustment
                if len(intervals) >= 2:
                    interval_variance = max(intervals) - min(intervals)
                    if interval_variance <= 5:
                        confidence = min(1.0, confidence + 0.1)
                    elif interval_variance > 15:
                        confidence = max(0.5, confidence - 0.2)

                # Get original merchant name from most recent transaction
                original_merchant = txns[-1].description
                category_name = txns[-1].category.value if txns[-1].category else "Misc"

                # Calculate next expected date (monthly only)
                last_date = txns[-1].date
                next_expected = last_date + timedelta(days=30)

                recurring.append({
                    "merchant": original_merchant[:40],
                    "normalized_name": merchant_key,
                    "category": category_name,
                    "frequency": frequency,
                    "average_amount": round(avg_amount, 2),
                    "last_amount": round(txns[-1].amount, 2),
                    "occurrence_count": len(txns),
                    "last_charge_date": txns[-1].date.strftime("%Y-%m-%d"),
                    "next_expected_date": next_expected.strftime("%Y-%m-%d"),
                    "estimated_monthly_cost": round(estimated_monthly, 2),
                    "estimated_annual_cost": round(estimated_monthly * 12, 2),
                    "confidence": round(confidence, 2),
                })

        # Sort by estimated annual cost (highest first)
        recurring.sort(key=lambda x: x["estimated_annual_cost"], reverse=True)

        # Calculate summary
        total_monthly = sum(r["estimated_monthly_cost"] for r in recurring)
        total_annual = sum(r["estimated_annual_cost"] for r in recurring)

        return {
            "recurring_transactions": recurring,
            "summary": {
                "total_monthly_cost": round(total_monthly, 2),
                "total_annual_cost": round(total_annual, 2),
                "subscription_count": len(recurring),
            },
        }


# Tool definitions in OpenAI function-calling format (per spec section 4)
TOOL_DEFINITIONS = [
    {
        "type": "function",
        "function": {
            "name": "search_transactions",
            "description": "Retrieve a filtered list of individual transactions. Use for finding specific transactions or answering questions about particular spending.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Free-text search (merchant name, memo, etc.)",
                    },
                    "category": {
                        "type": "string",
                        "description": "Category filter (e.g., 'groceries', 'dining')",
                    },
                    "start_date": {
                        "type": "string",
                        "description": "Inclusive start of date range (YYYY-MM-DD)",
                    },
                    "end_date": {
                        "type": "string",
                        "description": "Inclusive end of date range (YYYY-MM-DD)",
                    },
                    "min_amount": {
                        "type": "number",
                        "description": "Minimum transaction amount",
                    },
                    "max_amount": {
                        "type": "number",
                        "description": "Maximum transaction amount",
                    },
                    "account_id": {
                        "type": "string",
                        "description": "Filter to specific account (e.g., 'acc_000')",
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Max results to return (default: 50, max: 200)",
                    },
                    "sort_by": {
                        "type": "string",
                        "enum": ["date", "amount", "merchant"],
                        "description": "Field to sort by (default: date)",
                    },
                    "sort_order": {
                        "type": "string",
                        "enum": ["asc", "desc"],
                        "description": "Sort order (default: desc)",
                    },
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_transaction_stats",
            "description": "Compute statistical summaries over a transaction set including totals, averages, and breakdowns.",
            "parameters": {
                "type": "object",
                "properties": {
                    "category": {
                        "type": "string",
                        "description": "Category filter",
                    },
                    "start_date": {
                        "type": "string",
                        "description": "Inclusive start date (YYYY-MM-DD)",
                    },
                    "end_date": {
                        "type": "string",
                        "description": "Inclusive end date (YYYY-MM-DD)",
                    },
                    "group_by": {
                        "type": "string",
                        "enum": ["category", "merchant", "month", "week", "account"],
                        "description": "How to group the breakdown",
                    },
                    "account_id": {
                        "type": "string",
                        "description": "Filter to specific account (e.g., 'acc_000')",
                    },
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_spending_trends",
            "description": "Analyze how spending changes over time periods.",
            "parameters": {
                "type": "object",
                "properties": {
                    "category": {
                        "type": "string",
                        "description": "Category to analyze",
                    },
                    "period_type": {
                        "type": "string",
                        "enum": ["week", "month", "quarter"],
                        "description": "Time period granularity",
                    },
                    "num_periods": {
                        "type": "integer",
                        "description": "Number of periods to compare (default: 3)",
                    },
                    "end_date": {
                        "type": "string",
                        "description": "End of analysis window (default: today)",
                    },
                    "comparison_mode": {
                        "type": "string",
                        "enum": ["sequential", "year_over_year"],
                        "description": "How to compare periods",
                    },
                },
                "required": ["period_type"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_category_list",
            "description": "Return available spending categories with transaction counts.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_account_list",
            "description": "Return user's linked financial accounts.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_recurring_transactions",
            "description": "Detect recurring transactions like subscriptions, memberships, and regular bills. Analyzes transaction patterns to identify recurring charges and estimates monthly/annual costs. Excludes Travel, Restaurants, Shopping, Groceries by default.",
            "parameters": {
                "type": "object",
                "properties": {
                    "min_occurrences": {
                        "type": "integer",
                        "description": "Minimum occurrences to consider recurring (default: 3)",
                    },
                    "amount_tolerance": {
                        "type": "number",
                        "description": "Amount variation tolerance as decimal (default: 0.15 = 15%)",
                    },
                    "category": {
                        "type": "string",
                        "description": "Filter to specific category (e.g., 'Utilities', 'Insurance')",
                    },
                    "include_all_categories": {
                        "type": "boolean",
                        "description": "Include Travel, Restaurants, etc. which are excluded by default (default: false)",
                    },
                },
                "required": [],
            },
        },
    },
]
