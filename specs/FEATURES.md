# Moni - Functional Specification

Personal finance tracking for working individuals.

---

## Current Features

### Transaction Management

| Feature | Description |
|---------|-------------|
| **CSV Import** | Upload bank statements from 6 banks (BOA, Discover, Amex, Citibank, Chase, Capital One) |
| **Duplicate Detection** | Content hashing prevents re-importing same statements |
| **AI Categorization** | Automatic transaction categorization using LLM (Ollama/OpenAI) |
| **Manual Categorization** | Edit transaction categories via UI |
| **Transaction Search** | Filter by date, category, amount, description |
| **Transaction Table** | Sortable, paginated list with Grid.js |

**Categories:** Utilities, Insurance, Groceries, Travel, Health, Shopping, Entertainment, Restaurants, Misc

### Analytics Dashboard

| Feature | Description |
|---------|-------------|
| **12-Month Overview** | Total expenses, transaction count, category breakdown |
| **Monthly Trends** | Stacked bar chart showing spending by category over time |
| **Category Breakdown** | Doughnut chart with percentage distribution |
| **3-Month Comparison** | Current period vs. previous average |
| **Click-to-Filter** | Click chart segments to view transactions for that period |
| **Recurring Expenses** | Auto-detected monthly subscriptions with cost summary |
| **Income Comparison** | Avg monthly stat shows % under/over income (color-coded) |
| **Fixed Expenses Integration** | Fixed monthly costs included in all expense calculations |

### Asset Tracking

| Feature | Description |
|---------|-------------|
| **Categories** | Create hierarchical asset categories (e.g., "Real Estate", "Investments") |
| **Subcategories** | Nested classification (e.g., "Primary Home", "401k") |
| **Value Tracking** | Record asset values over time |
| **Summaries** | Total net worth and distribution |

### AI Assistant

| Feature | Description |
|---------|-------------|
| **Natural Language Queries** | Ask questions about spending in plain English |
| **Transaction Search** | "Show me Amazon purchases from last month" |
| **Spending Summaries** | "How much did I spend on groceries?" |
| **Trend Analysis** | "Is my dining spending going up?" |
| **Recurring Detection** | "What are my subscriptions?" |
| **Session Context** | Follow-up questions maintain conversation context |

**See `AGENT_SPEC.md` for full assistant specification.**

### User Profile

| Feature | Description |
|---------|-------------|
| **Display Name** | User-facing name |
| **Email** | Contact email |
| **Currency** | Preferred currency (USD, EUR, GBP, etc.) |
| **Date Format** | Display format preference |
| **Financial Settings** | Monthly income, budget targets, and fixed expenses |
| **AI Provider** | Custom LLM endpoint configuration (URL, model, auth) |
| **AI Status Banner** | Warning displayed when AI provider not configured |

**Financial Settings Data:**
```json
{
  "preferences": {
    "financial": {
      "monthly_income": 5000.00,
      "monthly_budget": 3000.00,
      "fixed_monthly_expenses": 1500.00
    }
  }
}
```

**Fixed Expenses:** Rent, utilities, subscriptions, and other recurring costs not tracked as transactions. Automatically added to all monthly totals, averages, and category breakdowns as "Fixed" category.

### Technical Features

| Feature | Description |
|---------|-------------|
| **CLI Tool** | `moni` command for server, database, and config management |
| **User Directory** | `~/.moni/` for config, data, and logs |
| **TOML Config** | Flexible configuration via config files |
| **Dark Mode** | System-aware theme with manual toggle |
| **Responsive UI** | Mobile-friendly sidebar navigation |
| **PyPI Package** | Installable via `pip install moni` |

---

## Proposed Features

### Phase 1: Foundation

#### Budgeting System
Set spending limits per category with progress tracking.

| Component | Description |
|-----------|-------------|
| **Category Budgets** | Monthly/weekly limits per category |
| **Progress Bars** | Visual actual vs. planned comparison |
| **Rollover Option** | Unused budget carries to next period |
| **Budget Alerts** | Warning at 80%, 100% thresholds |

**Database Changes:**
```python
class Budget(SQLModel, table=True):
    id: int | None = Field(primary_key=True)
    user_id: str
    category: CategoryEnum
    amount: float
    period: str  # "weekly" | "monthly"
    rollover: bool = False
```

**API Endpoints:**
- `GET /api/v1/budgets` - List budgets
- `POST /api/v1/budgets` - Create budget
- `PUT /api/v1/budgets/{id}` - Update budget
- `DELETE /api/v1/budgets/{id}` - Delete budget
- `GET /api/v1/budgets/status` - Budget vs. actual for current period

#### Income Tracking
Track salary, bonuses, and side income for complete financial picture.

| Component | Description |
|-----------|-------------|
| **Income Transactions** | `is_expense=False` flag on transactions |
| **Income Categories** | Salary, Bonus, Freelance, Investment, Other |
| **Net Income View** | Income minus expenses per period |
| **Paycheck Detection** | Auto-detect recurring income |

#### Recurring Transaction Detection ✅ IMPLEMENTED
Auto-detect monthly subscriptions and bills.

| Component | Description | Status |
|-----------|-------------|--------|
| **Pattern Detection** | Identify transactions with similar amounts/merchants | ✅ |
| **Monthly Frequency** | Detects monthly recurring patterns (25-35 day intervals) | ✅ |
| **Dashboard Display** | Table showing merchant, category, amount, next expected date | ✅ |
| **Cost Summary** | Total monthly and annual recurring costs | ✅ |
| **Refund Filtering** | Excludes negative amounts (refunds/credits) | ✅ |
| **Cancel Tracking** | Mark subscriptions as cancelled | ❌ Pending |

**API Endpoint:** `GET /api/v1/analytics/recurring`

---

### Phase 2: Engagement

#### Savings Goals
Set and track progress toward financial goals.

| Component | Description |
|-----------|-------------|
| **Goal Types** | Emergency fund, vacation, down payment, custom |
| **Target Amount** | Goal amount with optional deadline |
| **Progress Tracking** | Manual or linked to account balance |
| **Visualization** | Progress bars with projected completion |

**Database Changes:**
```python
class SavingsGoal(SQLModel, table=True):
    id: int | None = Field(primary_key=True)
    user_id: str
    name: str
    target_amount: float
    current_amount: float = 0
    deadline: datetime | None = None
    icon: str | None = None
```

#### Spending Alerts
Proactive notifications for budget awareness.

| Alert Type | Trigger |
|------------|---------|
| **Budget Warning** | 80% of category budget spent |
| **Budget Exceeded** | 100% of category budget spent |
| **Unusual Spending** | Transaction 3x larger than category average |
| **Recurring Due** | Subscription payment expected soon |

#### Export Reports
Generate statements for external use.

| Format | Use Case |
|--------|----------|
| **CSV Export** | Spreadsheet analysis, tax prep |
| **PDF Statement** | Monthly summary for records |
| **Tax Summary** | Categorized expenses for tax filing |

---

### Phase 3: Intelligence

#### Merchant Insights
Group spending by merchant for pattern analysis.

| Feature | Description |
|---------|-------------|
| **Top Merchants** | Ranked by total spending |
| **Frequency Analysis** | Visit count and average transaction |
| **Trend by Merchant** | Spending change over time |

#### Year-over-Year Comparison
Compare spending across years to detect lifestyle creep.

| Feature | Description |
|---------|-------------|
| **Category Comparison** | This year vs. last year by category |
| **Monthly Comparison** | Same month across years |
| **Growth Indicators** | Percentage change with highlighting |

#### AI Budget Q&A
Extend AI assistant with budget-aware queries.

| Query Type | Example |
|------------|---------|
| **Budget Status** | "Am I on track for groceries this month?" |
| **Projections** | "Will I stay under budget if I keep spending like this?" |
| **Suggestions** | "Where can I cut back to meet my savings goal?" |

---

### Phase 4: Scale

#### Investment Portfolio
Track investment accounts alongside spending.

| Component | Description |
|-----------|-------------|
| **Account Types** | 401k, IRA, Brokerage, Crypto |
| **Manual Entry** | Periodic balance updates |
| **Net Worth** | Combined view of assets and liabilities |

#### Multi-Account Aggregation
Unified view across multiple bank accounts.

| Component | Description |
|-----------|-------------|
| **Account Linking** | Track multiple checking/credit accounts |
| **Consolidated View** | All transactions in single timeline |
| **Per-Account Analytics** | Breakdown by account |

#### Plaid Integration
Automatic bank transaction sync.

| Component | Description |
|-----------|-------------|
| **Bank Linking** | Connect accounts via Plaid |
| **Auto-Sync** | Daily transaction import |
| **Real-Time Balance** | Current account balances |

---

### Additional Ideas

#### Usability Enhancements

| Feature | Description |
|---------|-------------|
| **Transaction Notes** | Add custom notes to transactions |
| **Receipt Attachment** | Attach photos/PDFs to transactions |
| **Bulk Edit** | Change category for multiple transactions |
| **Quick Add** | Floating button for cash transactions |
| **Split Transactions** | Divide purchase across categories |

#### Analytics Enhancements

| Feature | Description |
|---------|-------------|
| **Weekly Digest** | Email summary of spending |
| **Cash Flow Forecast** | Project balance based on patterns |
| **Spending Percentiles** | Compare to anonymized user averages |
| **Bill Calendar** | Visual calendar of upcoming payments |

#### AI Enhancements

| Feature | Description |
|---------|-------------|
| **Smart Suggestions** | Proactive spending insights |
| **Anomaly Detection** | Flag unusual transactions |
| **Natural Language Entry** | "Add $45 for dinner at Chipotle" |

#### Integrations

| Feature | Description |
|---------|-------------|
| **Venmo/PayPal** | Import P2P payment history |
| **Google Calendar** | Tag transactions with events |
| **Slack/Discord Bot** | Query spending via chat |

---

## Technical Considerations

### Database Schema Additions

```python
# Budget tracking
class Budget(SQLModel, table=True):
    id: int | None = Field(primary_key=True)
    user_id: str
    category: CategoryEnum
    amount: float
    period: str  # "weekly" | "monthly"
    rollover: bool = False
    created_at: datetime

# Savings goals
class SavingsGoal(SQLModel, table=True):
    id: int | None = Field(primary_key=True)
    user_id: str
    name: str
    target_amount: float
    current_amount: float = 0
    deadline: datetime | None = None
    created_at: datetime

# Transaction enhancements
class Transaction:
    # Add fields:
    merchant: str | None  # Extracted from description
    notes: str | None     # User notes
    receipt_path: str | None  # Attachment path
```

### API Endpoints to Add

| Endpoint | Purpose |
|----------|---------|
| `GET/POST /budgets` | Budget CRUD |
| `GET /budgets/status` | Budget vs. actual |
| `GET/POST /goals` | Savings goals CRUD |
| `GET /goals/{id}/progress` | Goal progress |
| `GET /insights/merchants` | Merchant breakdown |
| `GET /insights/yoy` | Year-over-year data |
| `GET /export/csv` | CSV export |
| `GET /export/pdf` | PDF statement |

---

## Implementation Priority

| Phase | Features | Focus |
|-------|----------|-------|
| **1** | Budgeting, Income Tracking, Recurring Detection | Core financial management |
| **2** | Savings Goals, Alerts, Export | User engagement |
| **3** | Merchant Insights, YoY, AI Budget Q&A | Intelligence |
| **4** | Investments, Multi-Account, Plaid | Scale |

---

## Changelog

| Date | Changes |
|------|---------|
| Jan 2026 | Consolidated from FEATURE_ROADMAP.md and FEATURE_IDEAS.md |
| Jan 2026 | Added current features documentation |
| Jan 2026 | Financial settings implemented in Profile |
| Jan 2026 | Added fixed monthly expenses to profile and analytics |
| Jan 2026 | Recurring expenses detection on dashboard (monthly only) |
| Jan 2026 | Fixed expenses included in all analytics calculations |
| Jan 2026 | Income vs expense percentage in Avg Monthly stat card |
| Jan 2026 | AI provider configuration warning banner |
| Jan 2026 | Fixed recurring detection to exclude refunds/negative amounts |
