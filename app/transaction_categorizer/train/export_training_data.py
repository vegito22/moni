"""Export categorized DB transactions to JSONL training files.

Usage:
    uv run python -m app.transaction_categorizer.train.export_training_data
    uv run python -m app.transaction_categorizer.train.export_training_data --db sqlite:///./moni.db
    uv run python -m app.transaction_categorizer.train.export_training_data --output-dir ./out --val-ratio 0.15
    uv run python -m app.transaction_categorizer.train.export_training_data --append
"""

import argparse
import json
import os
import random
from collections import defaultdict
from pathlib import Path

from sqlmodel import Session, create_engine, select

from app.models import CategoryEnum, Transaction

# Map DB category enum names → flat labels used by the categorizer model.
# INSURANCE has no matching label in the model, so map it to Fees.
CATEGORY_MAP: dict[str, str] = {
    "COFFEE": "Coffee",
    "RESTAURANTS": "Restaurants",
    "GROCERIES": "Groceries",
    "UTILITIES": "Utilities",
    "TRANSIT": "Transit",
    "SUBSCRIPTIONS": "Subscriptions",
    "SHOPPING": "Shopping",
    "TRAVEL": "Travel",
    "FEES": "Fees",
    "INSURANCE": "Fees",
    "OTHER": "Other",
}

_DIR = os.path.dirname(os.path.abspath(__file__))


def resolve_db_url(cli_db: str | None) -> str:
    """Resolve database URL from CLI arg, env var, or filesystem defaults."""
    if cli_db:
        return cli_db

    env_url = os.environ.get("MONI_DATABASE_URL")
    if env_url:
        return env_url

    # Check project-local DB
    local_db = Path("./moni.db")
    if local_db.exists():
        return f"sqlite:///{local_db.resolve()}"

    # Fall back to user directory
    user_db = Path.home() / ".moni" / "data" / "moni.db"
    if user_db.exists():
        return f"sqlite:///{user_db}"

    raise FileNotFoundError(
        "No database found. Provide --db, set MONI_DATABASE_URL, "
        "or ensure ./moni.db or ~/.moni/data/moni.db exists."
    )


def fetch_transactions(db_url: str) -> list[dict]:
    """Fetch categorized expense transactions from the database."""
    engine = create_engine(db_url)
    with Session(engine) as session:
        stmt = select(Transaction).where(
            Transaction.is_expense == True,  # noqa: E712
            Transaction.category.is_not(None),
        )
        transactions = session.exec(stmt).all()

    results = []
    for tx in transactions:
        cat_name = tx.category.name if isinstance(tx.category, CategoryEnum) else tx.category
        label = CATEGORY_MAP.get(cat_name)
        if label is None:
            continue
        results.append({"input": tx.description, "output": label})

    return results


def deduplicate(records: list[dict]) -> list[dict]:
    """Keep one example per unique description text."""
    seen: set[str] = set()
    deduped = []
    for r in records:
        key = r["input"]
        if key not in seen:
            seen.add(key)
            deduped.append(r)
    return deduped


def stratified_split(
    records: list[dict], val_ratio: float, seed: int
) -> tuple[list[dict], list[dict]]:
    """Split records into train/val with proportional category representation."""
    rng = random.Random(seed)

    by_category: dict[str, list[dict]] = defaultdict(list)
    for r in records:
        by_category[r["output"]].append(r)

    train, val = [], []
    for cat, items in by_category.items():
        rng.shuffle(items)
        n_val = max(1, round(len(items) * val_ratio))
        val.extend(items[:n_val])
        train.extend(items[n_val:])

    rng.shuffle(train)
    rng.shuffle(val)
    return train, val


def write_jsonl(records: list[dict], path: str, append: bool = False) -> None:
    mode = "a" if append else "w"
    with open(path, mode) as f:
        for r in records:
            f.write(json.dumps(r) + "\n")


def main():
    parser = argparse.ArgumentParser(
        description="Export DB transactions to JSONL training files."
    )
    parser.add_argument("--db", type=str, default=None, help="Database URL")
    parser.add_argument(
        "--output-dir", type=str, default=_DIR, help="Output directory for JSONL files"
    )
    parser.add_argument(
        "--val-ratio", type=float, default=0.2, help="Validation split ratio (default: 0.2)"
    )
    parser.add_argument("--seed", type=int, default=42, help="Random seed")
    parser.add_argument(
        "--append", action="store_true", help="Append to existing JSONL files"
    )
    args = parser.parse_args()

    db_url = resolve_db_url(args.db)
    print(f"Database: {db_url}")

    records = fetch_transactions(db_url)
    print(f"Fetched {len(records)} categorized expense transactions")

    records = deduplicate(records)
    print(f"After deduplication: {len(records)} unique descriptions")

    # Per-category counts
    counts: dict[str, int] = defaultdict(int)
    for r in records:
        counts[r["output"]] += 1
    print("\nCategory distribution:")
    for cat in sorted(counts, key=counts.get, reverse=True):
        print(f"  {cat:20s} {counts[cat]:4d}")

    train, val = stratified_split(records, args.val_ratio, args.seed)

    os.makedirs(args.output_dir, exist_ok=True)
    train_path = os.path.join(args.output_dir, "train.jsonl")
    val_path = os.path.join(args.output_dir, "val.jsonl")

    write_jsonl(train, train_path, append=args.append)
    write_jsonl(val, val_path, append=args.append)

    print(f"\nTrain: {len(train)} examples → {train_path}")
    print(f"Val:   {len(val)} examples → {val_path}")


if __name__ == "__main__":
    main()
