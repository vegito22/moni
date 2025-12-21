# Moni - System Architecture

Technical architecture documentation for the Moni personal finance platform.

---

## Overview

Moni is a FastAPI-based personal finance application with:
- Python 3.13+ backend with SQLModel ORM
- Vue.js/Tailwind CSS frontend (SPA)
- AI-powered transaction categorization
- Conversational AI assistant
- CLI tool for management

**Distribution:** PyPI package (`pip install moni`)

---

## System Diagram

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              Client Layer                                    │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐              │
│  │   Web Browser   │  │    CLI Tool     │  │   API Client    │              │
│  │   (Vue.js SPA)  │  │   (moni cmd)    │  │   (REST/JSON)   │              │
│  └────────┬────────┘  └────────┬────────┘  └────────┬────────┘              │
└───────────┼─────────────────────┼─────────────────────┼─────────────────────┘
            │                     │                     │
            ▼                     ▼                     ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                            API Layer (FastAPI)                               │
│  ┌──────────────────────────────────────────────────────────────────────┐   │
│  │                         /api/v1/*                                     │   │
│  │  ┌────────────┐ ┌────────────┐ ┌────────────┐ ┌────────────┐        │   │
│  │  │transactions│ │ statements │ │   assets   │ │  profiles  │        │   │
│  │  └────────────┘ └────────────┘ └────────────┘ └────────────┘        │   │
│  │  ┌────────────┐ ┌────────────┐                                       │   │
│  │  │ assistant  │ │  analytics │                                       │   │
│  │  └────────────┘ └────────────┘                                       │   │
│  └──────────────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────────┘
            │
            ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                           Service Layer                                      │
│  ┌───────────────┐ ┌───────────────┐ ┌───────────────┐ ┌───────────────┐   │
│  │ Transaction   │ │    Asset      │ │   Profile     │ │  Statement    │   │
│  │   Service     │ │   Service     │ │   Service     │ │  Processor    │   │
│  └───────────────┘ └───────────────┘ └───────────────┘ └───────────────┘   │
│  ┌───────────────┐ ┌───────────────┐ ┌───────────────┐                     │
│  │    Agent      │ │ Bank Parsers  │ │  Categorizer  │                     │
│  │   Service     │ │  (6 banks)    │ │   (ML/LLM)    │                     │
│  └───────────────┘ └───────────────┘ └───────────────┘                     │
└─────────────────────────────────────────────────────────────────────────────┘
            │
            ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                          Repository Layer                                    │
│  ┌───────────────┐ ┌───────────────┐ ┌───────────────┐ ┌───────────────┐   │
│  │  Transaction  │ │ UploadedFile  │ │AssetCategory  │ │   Profile     │   │
│  │  Repository   │ │  Repository   │ │  Repository   │ │  Repository   │   │
│  └───────────────┘ └───────────────┘ └───────────────┘ └───────────────┘   │
└─────────────────────────────────────────────────────────────────────────────┘
            │
            ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                            Data Layer                                        │
│  ┌──────────────────────────────────────────────────────────────────────┐   │
│  │                    SQLite Database (SQLModel ORM)                     │   │
│  │  ┌────────────┐ ┌────────────┐ ┌────────────┐ ┌────────────┐        │   │
│  │  │transaction │ │uploaded_   │ │asset_      │ │  profile   │        │   │
│  │  │            │ │file        │ │category    │ │            │        │   │
│  │  └────────────┘ └────────────┘ └────────────┘ └────────────┘        │   │
│  │  ┌────────────┐ ┌────────────┐                                       │   │
│  │  │asset_sub   │ │asset_value │                                       │   │
│  │  │category    │ │            │                                       │   │
│  │  └────────────┘ └────────────┘                                       │   │
│  └──────────────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────────┘
            │
            ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                         External Services                                    │
│  ┌───────────────┐ ┌───────────────┐                                        │
│  │    OpenAI     │ │    Ollama     │  (AI categorization & assistant)       │
│  │     API       │ │   (local)     │                                        │
│  └───────────────┘ └───────────────┘                                        │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## Directory Structure

```
moni/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI app initialization
│   ├── cli.py                  # CLI entry point (moni command)
│   ├── models.py               # SQLModel database entities
│   ├── dependencies.py         # Dependency injection container
│   │
│   ├── config/
│   │   └── settings.py         # Pydantic settings management
│   │
│   ├── endpoints/
│   │   └── api/v1/
│   │       ├── transactions.py # Transaction CRUD
│   │       ├── statements.py   # CSV upload
│   │       ├── assets.py       # Asset management
│   │       ├── profiles.py     # User profiles
│   │       ├── assistant.py    # AI chat endpoint
│   │       └── schemas.py      # Pydantic request/response models
│   │
│   ├── services/
│   │   ├── transaction.py      # Transaction business logic
│   │   ├── asset.py            # Asset management
│   │   ├── profile.py          # Profile management
│   │   ├── statement_processor.py  # CSV processing orchestration
│   │   ├── bank_parsers.py     # Bank-specific CSV parsers
│   │   ├── transaction_categorizer.py  # LLM categorization
│   │   └── agent/              # AI assistant (see AGENT_SPEC.md)
│   │       ├── agent.py
│   │       ├── agent_models.py
│   │       ├── agent_prompts.py
│   │       └── agent_tools.py
│   │
│   ├── repository/
│   │   ├── base.py             # Abstract repository interfaces
│   │   ├── sqlite_repository.py # SQLite implementations
│   │   └── exceptions.py       # Repository exceptions
│   │
│   ├── ml_model/               # Neural network classifier (optional)
│   │   ├── model.py
│   │   ├── trainer.py
│   │   └── transaction_classifier.py
│   │
│   └── static/                 # Frontend SPA
│       ├── index.html
│       ├── src/                # Vue.js source (dev)
│       ├── dist/               # Production build
│       └── css/
│
├── migrations/                 # Alembic database migrations
├── specs/                      # Documentation
├── config.toml                 # Default configuration
└── pyproject.toml              # Package configuration
```

---

## Layered Architecture

### Layer Responsibilities

| Layer | Responsibility | Key Patterns |
|-------|----------------|--------------|
| **API** | HTTP handling, validation, serialization | FastAPI routes, Pydantic schemas |
| **Service** | Business logic, orchestration | Stateless services, transaction scripts |
| **Repository** | Data access abstraction | Repository pattern, abstract base classes |
| **Data** | Persistence | SQLModel ORM, SQLite |

### Dependency Flow

```
API → Service → Repository → Database
         ↓
    External APIs (OpenAI/Ollama)
```

Dependencies flow downward only. Each layer depends only on the layer below it.

---

## Database Models

### Entity Relationship

```
Profile (1) ─────────────────────────────────────────────┐
    │                                                    │
    │ user_id                                            │
    ▼                                                    ▼
Transaction (N)     UploadedFile (N)     AssetCategory (N)
    │                                          │
    │                                          │ 1:N
    │                                          ▼
    │                                   AssetSubCategory (N)
    │                                          │
    │                                          │ 1:N
    │                                          ▼
    └─────────────────────────────────► AssetValue (N)
```

### Models

```python
class Transaction(SQLModel, table=True):
    id: int | None = Field(primary_key=True)
    user_id: str = "default"
    date: datetime
    description: str
    amount: float
    category: CategoryEnum | None
    is_expense: bool = True

class UploadedFile(SQLModel, table=True):
    id: int | None = Field(primary_key=True)
    user_id: str = "default"
    filename: str
    content_hash: str           # SHA-256 for duplicate detection
    bank: BankEnum
    uploaded_at: datetime

class AssetCategory(SQLModel, table=True):
    id: int | None = Field(primary_key=True)
    user_id: str = "default"
    name: str
    description: str | None

class AssetSubCategory(SQLModel, table=True):
    id: int | None = Field(primary_key=True)
    user_id: str = "default"
    name: str
    description: str | None
    asset_category_id: int      # FK to AssetCategory

class AssetValue(SQLModel, table=True):
    id: int | None = Field(primary_key=True)
    user_id: str = "default"
    asset_category_id: int | None
    asset_subcategory_id: int | None
    value: float
    notes: str | None
    created_at: datetime

class Profile(SQLModel, table=True):
    user_id: str = Field(primary_key=True)
    display_name: str
    email: str
    currency: str = "USD"
    date_format: str = "YYYY-MM-DD"
    preferences: dict | None    # JSON field for extensibility
```

### Enums

```python
class BankEnum(str, Enum):
    BOA = "Bank of America"
    DISCOVER = "Discover"
    CITIBANK = "Citibank"
    CHASE = "Chase"
    AMEX = "Amex"
    CAPITAL_ONE = "Capital One"

class CategoryEnum(str, Enum):
    UTILITIES = "Utilities"
    INSURANCE = "Insurance"
    GROCERIES = "Groceries"
    TRAVEL = "Travel"
    HEALTH = "Health"
    SHOPPING = "Shopping"
    ENTERTAINMENT = "Entertainment"
    RESTAURANTS = "Restaurants"
    MISC = "Misc"
```

---

## Repository Layer

### Abstract Interfaces

```python
# app/repository/base.py

class TransactionRepository(ABC):
    @abstractmethod
    def add(self, transaction: Transaction) -> Transaction: ...
    @abstractmethod
    def bulk_add(self, transactions: list[Transaction]) -> list[Transaction]: ...
    @abstractmethod
    def get_all(self, user_id: str) -> list[Transaction]: ...
    @abstractmethod
    def get_by_date_range(self, user_id: str, start: datetime, end: datetime) -> list[Transaction]: ...

class UploadedFileRepository(ABC):
    @abstractmethod
    def add(self, file: UploadedFile) -> UploadedFile: ...
    @abstractmethod
    def find_by_hash(self, content_hash: str, filename: str, bank: BankEnum) -> UploadedFile | None: ...

class ProfileRepository(ABC):
    @abstractmethod
    def get(self, user_id: str) -> Profile | None: ...
    @abstractmethod
    def create(self, profile: Profile) -> Profile: ...
    @abstractmethod
    def update(self, profile: Profile) -> Profile: ...
    @abstractmethod
    def delete(self, user_id: str) -> bool: ...
```

### SQLite Implementation

```python
# app/repository/sqlite_repository.py

class SqliteTransactionRepository(TransactionRepository):
    def __init__(self, session: Session):
        self.session = session

    def add(self, transaction: Transaction) -> Transaction:
        self.session.add(transaction)
        self.session.commit()
        self.session.refresh(transaction)
        return transaction

    def get_by_date_range(self, user_id: str, start: datetime, end: datetime) -> list[Transaction]:
        statement = select(Transaction).where(
            Transaction.user_id == user_id,
            Transaction.date >= start,
            Transaction.date <= end
        ).order_by(Transaction.date)
        return list(self.session.exec(statement).all())
```

---

## Service Layer

### Service Pattern

Services are stateless and injected with repositories:

```python
# app/services/transaction.py

class TransactionService:
    def __init__(self, transactions_repo: TransactionRepository):
        self.transactions_repo = transactions_repo

    def add_transaction(self, transaction: Transaction) -> Transaction:
        return self.transactions_repo.add(transaction)

    def get_analytics(self, months: int, user_id: str) -> dict:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=months * 30)
        transactions = self.transactions_repo.get_by_date_range(user_id, start_date, end_date)

        # Calculate totals, breakdowns, trends
        return {
            "total_expense": sum(t.amount for t in transactions if t.is_expense),
            "monthly_totals": self._group_by_month(transactions),
            "category_breakdown": self._group_by_category(transactions),
        }
```

### Services Overview

| Service | Responsibility |
|---------|----------------|
| `TransactionService` | CRUD, analytics, date range queries |
| `AssetService` | Category/subcategory management, value tracking |
| `ProfileService` | User profile CRUD, user_id generation |
| `StatementProcessor` | CSV upload orchestration, duplicate detection |
| `AgentService` | AI assistant with 3-phase LLM pipeline |

---

## API Layer

### Endpoint Structure

```python
# app/endpoints/api/v1/transactions.py

router = APIRouter(prefix="/transactions", tags=["transactions"])

@router.get("", response_model=list[TransactionResponse])
def get_transactions(
    user_id: str = "default",
    service: TransactionService = Depends(get_transaction_service),
):
    return service.get_all_transactions(user_id)

@router.post("", response_model=TransactionResponse, status_code=201)
def create_transaction(
    request: TransactionCreate,
    service: TransactionService = Depends(get_transaction_service),
):
    transaction = Transaction(**request.model_dump())
    return service.add_transaction(transaction)
```

### API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/v1/transactions` | List transactions |
| `POST` | `/api/v1/transactions` | Create transaction |
| `GET` | `/api/v1/analytics` | Get spending analytics |
| `POST` | `/api/v1/statements/upload` | Upload bank CSV |
| `GET` | `/api/v1/asset_categories` | List asset categories |
| `POST` | `/api/v1/asset_categories` | Create category |
| `GET` | `/api/v1/profiles/me` | Get current profile |
| `POST` | `/api/v1/profiles` | Create profile |
| `POST` | `/api/v1/assistant` | Chat with AI assistant |

---

## Dependency Injection

### Container Pattern

```python
# app/dependencies.py

def get_db_session() -> Generator[Session, None, None]:
    engine = get_engine()
    with Session(engine) as session:
        yield session

def get_transactions_repo(
    session: Session = Depends(get_db_session),
) -> TransactionRepository:
    return SqliteTransactionRepository(session)

def get_transaction_service(
    repo: TransactionRepository = Depends(get_transactions_repo),
) -> TransactionService:
    return TransactionService(repo)

def get_agent_service(
    transactions_repo: TransactionRepository = Depends(get_transactions_repo),
    profile_repo: ProfileRepository = Depends(get_profile_repo),
) -> AgentService:
    return AgentService(transactions_repo, profile_repo)
```

### Dependency Graph

```
get_db_session()
       │
       ▼
get_transactions_repo()  get_profile_repo()  get_uploaded_files_repo()
       │                        │                      │
       ▼                        ▼                      ▼
get_transaction_service()  get_profile_service()  get_statement_processor()
       │                        │
       └────────┬───────────────┘
                ▼
        get_agent_service()
```

---

## Bank Statement Processing

### Flow

```
CSV Upload
    │
    ▼
StatementProcessor.process()
    │
    ├─► Check duplicate (content hash)
    │
    ├─► Get parser (BankParser registry)
    │
    ├─► Parse transactions
    │
    ├─► Categorize (LLM/ML)
    │
    ├─► Bulk insert
    │
    └─► Record uploaded file
```

### Bank Parser Pattern

```python
# app/services/bank_parsers.py

class BankParser(ABC):
    bank: BankEnum
    fieldnames: list[str]
    date_format: str = "%m/%d/%Y"

    @abstractmethod
    def extract_row_data(self, row: dict) -> tuple[str, str, float]:
        """Extract date_str, description, amount from row."""
        ...

    def parse(self, file: File) -> list[Transaction]:
        """Parse CSV and return transactions."""
        ...

class BOAParser(BankParser):
    bank = BankEnum.BOA
    fieldnames = ["Posted Date", "Reference Number", "Payee", "Address", "Amount"]

    def extract_row_data(self, row: dict) -> tuple[str, str, float]:
        return row["Posted Date"], row["Payee"], float(row["Amount"]) * -1

# Registry
BANK_PARSERS: dict[BankEnum, type[BankParser]] = {
    BankEnum.BOA: BOAParser,
    BankEnum.DISCOVER: DiscoverParser,
    BankEnum.AMEX: AmexParser,
    BankEnum.CITIBANK: CitibankParser,
    BankEnum.CHASE: ChaseParser,
    BankEnum.CAPITAL_ONE: CapitalOneParser,
}
```

---

## Configuration System

### Settings Management

```python
# app/config/settings.py

class Settings(BaseSettings):
    app_name: str = "Moni"
    app_version: str = "0.1.0"
    debug: bool = False

    host: str = "127.0.0.1"
    port: int = 8000

    database_url: str = "sqlite:///./moni.db"

    log_level: str = "INFO"
    log_dir: str = "./logs"

    model_config = SettingsConfigDict(
        toml_file=["config.toml", "~/.moni/config/moni.toml"],
    )
```

### Configuration Sources (Priority Order)

1. Environment variables
2. `--config` CLI argument
3. `./config.toml` (project root)
4. `~/.moni/config/moni.toml` (user directory)

### User Directory

```
~/.moni/
├── config/
│   └── moni.toml       # User configuration
├── data/
│   └── moni.db         # SQLite database
└── logs/               # Application logs
```

---

## AI Integration

### Categorization

Two categorization methods available:

| Method | Model | Use Case |
|--------|-------|----------|
| **LLM** | Ollama/OpenAI | Higher accuracy, requires API |
| **ML** | PyTorch neural net | Offline, faster, ~71% accuracy |

### LLM Configuration

```toml
# config.toml
[ai]
provider = "ollama"           # or "openai"
model = "gemma3:1b"
base_url = "http://localhost:11434/v1"
```

Or via profile preferences:
```json
{
  "preferences": {
    "ai_provider": {
      "url": "https://api.openai.com/v1",
      "authorization": "sk-...",
      "model": "gpt-4o-mini"
    }
  }
}
```

---

## CLI Tool

### Commands

```bash
moni init              # Initialize ~/.moni/ directory
moni serve             # Start FastAPI server
moni serve --reload    # Development mode with auto-reload
moni db                # Create database tables
moni info              # Show application status
```

### Implementation

```python
# app/cli.py

@click.group()
@click.version_option()
def cli():
    """Moni - Personal Finance Tracker"""
    pass

@cli.command()
@click.option("--host", default="127.0.0.1")
@click.option("--port", default=8000)
@click.option("--reload", is_flag=True)
def serve(host: str, port: int, reload: bool):
    """Start the FastAPI server."""
    uvicorn.run("app.main:app", host=host, port=port, reload=reload)
```

---

## Frontend Architecture

### Development vs Production

| Mode | Served From | Build |
|------|-------------|-------|
| Development | `app/static/` | Vanilla JS + Tailwind (watch mode) |
| Production | `app/static/dist/` | Vite-built Vue.js SPA |

### Static File Serving

```python
# app/main.py

if Path("app/static/dist/index.html").exists():
    # Production: Serve Vue.js build
    app.mount("/assets", StaticFiles(directory="app/static/dist/assets"))
    @app.get("/{path:path}")
    async def serve_spa(path: str):
        return FileResponse("app/static/dist/index.html")
else:
    # Development: Serve static files
    app.mount("/", StaticFiles(directory="app/static", html=True))
```

---

## Error Handling

### Repository Exceptions

```python
# app/repository/exceptions.py

class RepositoryError(Exception):
    """Base repository exception."""
    pass

class NotFoundError(RepositoryError):
    """Entity not found."""
    pass

class DuplicateError(RepositoryError):
    """Duplicate entity."""
    pass
```

### API Error Responses

```python
@app.exception_handler(NotFoundError)
async def not_found_handler(request: Request, exc: NotFoundError):
    return JSONResponse(status_code=404, content={"detail": str(exc)})

@app.exception_handler(DuplicateError)
async def duplicate_handler(request: Request, exc: DuplicateError):
    return JSONResponse(status_code=409, content={"detail": str(exc)})
```

---

## Database Migrations

### Alembic Setup

```bash
alembic upgrade head              # Apply all migrations
alembic revision --autogenerate -m "Add budget table"  # Create migration
alembic downgrade -1              # Rollback one migration
```

### Migration Example

```python
# migrations/versions/xxx_add_budget.py

def upgrade():
    op.create_table(
        'budget',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('user_id', sa.String(), nullable=False),
        sa.Column('category', sa.String(), nullable=False),
        sa.Column('amount', sa.Float(), nullable=False),
    )

def downgrade():
    op.drop_table('budget')
```

---

## Security Considerations

### Current State

- Single-user mode (`user_id="default"`)
- No authentication
- Local SQLite database
- CORS configured for development

### Future Considerations

| Feature | Implementation |
|---------|----------------|
| Authentication | JWT tokens via FastAPI-Users |
| Multi-tenancy | User scoping on all queries |
| API Keys | Rate limiting, usage tracking |
| Encryption | SQLite encryption at rest |

---

## Performance

### Optimization Strategies

| Area | Strategy |
|------|----------|
| Database | Indexes on user_id, date, category |
| API | Pagination for large result sets |
| AI | Response caching, session context reuse |
| Frontend | Code splitting, lazy loading |

### Caching

- Tool results cached for 5 minutes (AI assistant)
- Category/account lists cached (agent tools)
- Static assets cached via HTTP headers

---

## Testing Strategy

### Test Layers

| Layer | Test Type | Tools |
|-------|-----------|-------|
| Repository | Unit | pytest, in-memory SQLite |
| Service | Unit | pytest, mock repositories |
| API | Integration | pytest, TestClient |
| E2E | End-to-end | pytest, real database |

### Example Test

```python
def test_transaction_service():
    repo = MockTransactionRepository()
    service = TransactionService(repo)

    transaction = Transaction(date=datetime.now(), description="Test", amount=100)
    result = service.add_transaction(transaction)

    assert result.id is not None
    assert result.amount == 100
```

---

## Deployment

### Local Development

```bash
uv sync                    # Install dependencies
npm install                # Frontend dependencies
moni init                  # Initialize user directory
moni db                    # Create database tables
moni serve --reload        # Start with auto-reload
```

### Production

```bash
pip install moni           # Install from PyPI
moni init                  # Initialize user directory
moni db                    # Create database tables
moni serve                 # Start server
```

### Docker (Future)

```dockerfile
FROM python:3.13-slim
RUN pip install moni
EXPOSE 8000
CMD ["moni", "serve", "--host", "0.0.0.0"]
```

---

## Related Documentation

- `FEATURES.md` - Functional specification and roadmap
- `AGENT_SPEC.md` - AI assistant architecture
- `DESIGN_SYSTEM.md` - UI/UX design system
- `COLOR_PALETTE.md` - Color definitions
