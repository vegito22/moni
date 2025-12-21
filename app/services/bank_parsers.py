"""Bank-specific CSV parsers for statement processing."""

from __future__ import annotations

import logging
from abc import ABC, abstractmethod
from csv import DictReader
from datetime import datetime
from typing import TYPE_CHECKING, Any

from app.models import BankEnum, Transaction

if TYPE_CHECKING:
    from fastapi import File

logger = logging.getLogger(__name__)


class BankParser(ABC):
    """Abstract base class for bank statement parsers."""

    bank: BankEnum
    fieldnames: list[str]
    date_format: str = "%m/%d/%Y"
    payment_keywords: list[str] = []

    @abstractmethod
    def extract_row_data(self, row: dict[str, Any]) -> tuple[str, str, float]:
        """Extract date_str, description, amount from a row.

        Returns:
            Tuple of (date_str, description, amount)
        """
        ...

    def parse(self, file: "File") -> list[Transaction]:
        """Parse CSV file and return list of Transactions."""
        csv_reader = DictReader(
            file.file.read().decode("utf-8").splitlines(),
            fieldnames=self.fieldnames,
        )
        transactions = []
        next(csv_reader)  # Skip header row

        for row in csv_reader:
            try:
                date_str, description, amount = self.extract_row_data(row)
                date = datetime.strptime(date_str, self.date_format)
                transaction = Transaction(date=date, description=description, amount=amount)

                # Mark payments as non-expense
                if amount < 0 and self._is_payment(description):
                    transaction.is_expense = False

                transactions.append(transaction)
            except ValueError:
                logger.warning(f"Skipping row with invalid data: {row}")
                continue

        return transactions

    def _is_payment(self, description: str) -> bool:
        """Check if description matches payment keywords."""
        desc_lower = description.lower()
        return any(keyword in desc_lower for keyword in self.payment_keywords)


class BOAParser(BankParser):
    """Bank of America CSV parser."""

    bank = BankEnum.BOA
    fieldnames = ["Posted Date", "Reference Number", "Payee", "Address", "Amount"]
    payment_keywords = ["payment "]

    def extract_row_data(self, row: dict[str, Any]) -> tuple[str, str, float]:
        date_str = row["Posted Date"]
        description = row["Payee"]
        amount_str = row["Amount"].replace("$", "").replace(",", "")
        amount = float(amount_str) * -1
        return date_str, description, amount


class DiscoverParser(BankParser):
    """Discover CSV parser."""

    bank = BankEnum.DISCOVER
    fieldnames = ["Trans. Date", "Post Date", "Description", "Amount", "Category"]
    payment_keywords = ["internet payment"]

    def extract_row_data(self, row: dict[str, Any]) -> tuple[str, str, float]:
        date_str = row["Trans. Date"]
        description = row["Description"]
        amount_str = row["Amount"].replace("$", "").replace(",", "")
        amount = float(amount_str)
        return date_str, description, amount


class AmexParser(BankParser):
    """American Express CSV parser."""

    bank = BankEnum.AMEX
    fieldnames = ["Date", "Description", "Amount"]
    payment_keywords = ["payment - thank you"]

    def parse(self, file: "File") -> list[Transaction]:
        """Parse Amex CSV with flexible header handling."""
        file_data = file.file.read().decode("utf-8").splitlines()

        # Detect header format
        if file_data[0].startswith("Date,Description,Card Member,Account #,Amount"):
            fieldnames = ["Date", "Description", "Card Member", "Account #", "Amount"]
        else:
            fieldnames = self.fieldnames

        csv_reader = DictReader(file_data, fieldnames=fieldnames)
        transactions = []
        next(csv_reader)  # Skip header row

        for row in csv_reader:
            try:
                date_str = row["Date"]
                description = row["Description"]
                amount_str = row["Amount"].replace("$", "").replace(",", "")
                date = datetime.strptime(date_str, self.date_format)
                amount = float(amount_str)
                transaction = Transaction(date=date, description=description, amount=amount)

                if amount < 0 and self._is_payment(description):
                    transaction.is_expense = False

                transactions.append(transaction)
            except ValueError:
                logger.warning(f"Skipping row with invalid data: {row}")
                continue

        return transactions

    def extract_row_data(self, row: dict[str, Any]) -> tuple[str, str, float]:
        # Not used since we override parse(), but required by ABC
        return row["Date"], row["Description"], float(row["Amount"].replace("$", "").replace(",", ""))


class CitibankParser(BankParser):
    """Citibank CSV parser."""

    bank = BankEnum.CITIBANK
    fieldnames = ["Status", "Date", "Description", "Debit", "Credit"]
    payment_keywords = ["payment, thank you"]

    def extract_row_data(self, row: dict[str, Any]) -> tuple[str, str, float]:
        date_str = row["Date"]
        description = row["Description"]
        debit_str = row["Debit"].replace("$", "").replace(",", "")
        credit_str = row["Credit"].replace("$", "").replace(",", "")
        debit_amount = float(debit_str) if debit_str else 0
        credit_amount = float(credit_str) if credit_str else 0
        amount = debit_amount if debit_amount else credit_amount
        return date_str, description, amount


class ChaseParser(BankParser):
    """Chase CSV parser."""

    bank = BankEnum.CHASE
    fieldnames = [
        "Transaction Date",
        "Post Date",
        "Description",
        "Category",
        "Type",
        "Amount",
        "Memo",
    ]
    payment_keywords = ["payment thank you"]

    def extract_row_data(self, row: dict[str, Any]) -> tuple[str, str, float]:
        date_str = row["Transaction Date"]
        description = row["Description"]
        amount_str = row["Amount"].replace("$", "").replace(",", "")
        amount = float(amount_str) * -1
        return date_str, description, amount


class CapitalOneParser(BankParser):
    """Capital One CSV parser."""

    bank = BankEnum.CAPITAL_ONE
    fieldnames = [
        "Transaction Date",
        "Posted Date",
        "Card No.",
        "Description",
        "Category",
        "Debit",
        "Credit",
    ]
    date_format = "%Y-%m-%d"
    payment_keywords = ["capital one online pymt", "capital one mobile pymt"]

    def extract_row_data(self, row: dict[str, Any]) -> tuple[str, str, float]:
        date_str = row["Transaction Date"]
        description = row["Description"]
        debit_str = row["Debit"].replace("$", "").replace(",", "")
        credit_str = row["Credit"].replace("$", "").replace(",", "")
        debit_amount = float(debit_str) if debit_str else 0
        credit_amount = float(credit_str) if credit_str else 0
        amount = debit_amount if debit_amount else (-1 * credit_amount)
        return date_str, description, amount


# Registry mapping bank enum to parser class
BANK_PARSERS: dict[BankEnum, type[BankParser]] = {
    BankEnum.BOA: BOAParser,
    BankEnum.DISCOVER: DiscoverParser,
    BankEnum.AMEX: AmexParser,
    BankEnum.CITIBANK: CitibankParser,
    BankEnum.CHASE: ChaseParser,
    BankEnum.CAPITAL_ONE: CapitalOneParser,
}


def get_parser(bank: BankEnum) -> BankParser:
    """Get the appropriate parser for a bank."""
    parser_class = BANK_PARSERS.get(bank)
    if not parser_class:
        raise ValueError(f"Unsupported bank type: {bank}")
    return parser_class()
