from collections.abc import Generator

from fastapi import Depends
from sqlmodel import Session, SQLModel, create_engine

from app.config.settings import settings
from app.repository.base import (
    AssetCategoryRepository,
    AssetSubCategoryRepository,
    AssetValueHistoryRepository,
    AssetValueRepository,
    ProfileRepository,
    TransactionRepository,
    UploadedFileRepository,
)
from app.repository.sqlite_repository import (
    SqliteAssetCategoryRepository,
    SqliteAssetSubCategoryRepository,
    SqliteAssetValueHistoryRepository,
    SqliteAssetValueRepository,
    SqliteProfileRepository,
    SqliteTransactionRepository,
    SqliteUploadedFileRepository,
)
from app.services.agent import AgentService
from app.services.agent.agent_tools import TransactionTools
from app.services.asset import AssetService
from app.services.profile import ProfileService
from app.services.statement_processor import StatementProcessor
from app.services.transaction import TransactionService

# Global engine instance (will be created when needed)
_engine = None


def get_engine(database_url: str | None = None, debug: bool | None = None):
    """
    Get or create database engine.
    
    Args:
        database_url: Database URL. If None, uses settings or creates default SQLite
        debug: Debug mode for echo. If None, uses settings.debug
    """
    global _engine
    
    # If engine already exists and no new URL is provided, return existing
    if _engine is not None and database_url is None:
        return _engine
    
    # Determine database URL
    if database_url:
        url = database_url
    elif settings.database_url:
        url = settings.database_url
    else:
        # Default to SQLite in user directory
        from pathlib import Path
        moni_dir = Path.home() / ".moni"
        if not moni_dir.exists():
            moni_dir.mkdir(parents=True, exist_ok=True)
        db_path = moni_dir / "data" / "moni.db"
        db_path.parent.mkdir(exist_ok=True)
        url = f"sqlite:///{db_path}"
    
    # Determine debug mode
    if debug is None:
        debug = settings.debug
    
    # Create new engine
    _engine = create_engine(url, echo=debug)
    return _engine


def set_engine(database_url: str, debug: bool = False):
    """
    Set the global engine instance explicitly.
    This is useful when config is loaded after imports.
    """
    global _engine
    _engine = create_engine(database_url, echo=debug)


def create_db_and_tables(database_url: str | None = None, debug: bool | None = None):
    """Create database tables if they don't exist."""
    engine = get_engine(database_url, debug)
    SQLModel.metadata.create_all(engine)


def get_session() -> Generator[Session, None, None]:
    """Get database session using the global engine."""
    engine = get_engine()
    with Session(engine) as session:
        yield session


def get_transactions_repo(
    session: Session = Depends(get_session),
) -> TransactionRepository:
    return SqliteTransactionRepository(session)


def get_uploaded_files_repo(
    session: Session = Depends(get_session),
) -> UploadedFileRepository:
    return SqliteUploadedFileRepository(session)


def get_asset_category_repository(
    session: Session = Depends(get_session),
) -> AssetCategoryRepository:
    return SqliteAssetCategoryRepository(session)


def get_asset_sub_category_repository(
    session: Session = Depends(get_session),
) -> AssetSubCategoryRepository:
    return SqliteAssetSubCategoryRepository(session)


def get_asset_value_repository(
    session: Session = Depends(get_session),
) -> AssetValueRepository:
    return SqliteAssetValueRepository(session)


def get_asset_value_history_repository(
    session: Session = Depends(get_session),
) -> AssetValueHistoryRepository:
    return SqliteAssetValueHistoryRepository(session)


def get_statement_processor(
    uploaded_files_repo: UploadedFileRepository = Depends(get_uploaded_files_repo),
    transactions_repo: TransactionRepository = Depends(get_transactions_repo),
) -> StatementProcessor:
    return StatementProcessor(uploaded_files_repo, transactions_repo)


def get_asset_service(
    asset_category_repo: AssetCategoryRepository = Depends(get_asset_category_repository),
    asset_sub_category_repo: AssetSubCategoryRepository = Depends(get_asset_sub_category_repository),
    asset_value_repo: AssetValueRepository = Depends(get_asset_value_repository),
    asset_value_history_repo: AssetValueHistoryRepository = Depends(get_asset_value_history_repository),
) -> AssetService:
    return AssetService(asset_category_repo, asset_sub_category_repo, asset_value_repo, asset_value_history_repo)


def get_transaction_service(
    transactions_repo: TransactionRepository = Depends(get_transactions_repo),
) -> TransactionService:
    return TransactionService(transactions_repo)


def get_profile_repo(
    session: Session = Depends(get_session),
) -> ProfileRepository:
    return SqliteProfileRepository(session)


def get_profile_service(
    profile_repo: ProfileRepository = Depends(get_profile_repo),
) -> ProfileService:
    return ProfileService(profile_repo)


# Global AgentService instance for session persistence
_agent_service: AgentService | None = None


def get_agent_service(
    transactions_repo: TransactionRepository = Depends(get_transactions_repo),
    profile_repo: ProfileRepository = Depends(get_profile_repo),
) -> AgentService:
    """
    Get agent service singleton with AI provider settings from user profile.

    The AgentService is a singleton to maintain session state (conversation history,
    tool result caches) across requests. Without this, each request would create
    a new instance and lose all session context.

    The repos are updated on each request to ensure fresh database sessions.
    """
    global _agent_service
    if _agent_service is None:
        _agent_service = AgentService(transactions_repo, profile_repo)
    else:
        # Update repos with fresh database session for this request
        _agent_service.transactions_repo = transactions_repo
        _agent_service.profile_repo = profile_repo
        _agent_service.tools = TransactionTools(transactions_repo)
    return _agent_service