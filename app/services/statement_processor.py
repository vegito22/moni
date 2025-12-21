"""Statement processing service for bank CSV uploads."""

import hashlib
import logging

from fastapi import File, HTTPException

from app.models import BankEnum, CategoryEnum, Transaction, UploadedFile
from app.repository.base import TransactionRepository, UploadedFileRepository
from app.services.bank_parsers import get_parser

# from app.services.transaction_categorizer import categorize_transaction
from app.transaction_categorizer.categorizer import categorize_transaction

logger = logging.getLogger(__name__)


def process_statement(file: File, bank: BankEnum) -> list[Transaction]:
    """Process a bank statement file and return transactions."""
    content_type = getattr(file, "content_type", "")
    if content_type != "text/csv":
        return []

    parser = get_parser(bank)
    return parser.parse(file)


def get_file_hash(file: File) -> str:
    """Generate a SHA-256 hash for the file content."""
    hasher = hashlib.sha256()
    content = file.file.read()
    hasher.update(content)
    file.file.seek(0)  # Reset file pointer after reading
    return hasher.hexdigest()


def categorize_transactions(transactions: list[Transaction]) -> list[Transaction]:
    """Categorize transactions based on their descriptions."""
    for transaction in transactions:
        if transaction.is_expense:
            try:
                category, confidence, alt = categorize_transaction(
                    tx_text=transaction.description,
                )
                transaction.category = CategoryEnum(category)
            except Exception as e:
                logger.warning(f"Failed to categorize transaction: {e}")
                transaction.category = CategoryEnum.OTHER
    return transactions


class StatementProcessor:
    """Service for processing uploaded statements."""

    def __init__(
        self,
        statement_repository: UploadedFileRepository,
        transactions_repository: TransactionRepository,
    ):
        self.statement_repository = statement_repository
        self.transactions_repository = transactions_repository

    async def process(self, file: File, bank: BankEnum | None = None):
        """Process an uploaded bank statement file."""
        file_hash = get_file_hash(file)
        file_name = getattr(file, "filename", "unknown")

        # Check if file was already uploaded
        stored_file = self.statement_repository.find_by_hash(
            content_hash=file_hash, filename=file_name, bank=bank
        )
        if stored_file:
            raise HTTPException(
                status_code=400, detail="File has already been uploaded."
            )

        # Parse transactions from the statement
        transactions = process_statement(file, bank)
        if not transactions:
            raise HTTPException(
                status_code=400, detail="No transactions found in the statement."
            )

        # Categorize and save transactions
        transactions = categorize_transactions(transactions)
        self.transactions_repository.bulk_add(transactions)

        # Record the uploaded file
        self.statement_repository.add(
            UploadedFile(
                filename=file_name,
                content_hash=file_hash,
                bank=bank,
            )
        )

        return {"status": "processed", "filename": file_name}
