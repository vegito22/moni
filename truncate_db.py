from sqlmodel import Session, delete

from app.dependencies import engine
from app.models import (
    AssetCategory,
    AssetSubCategory,
    AssetValue,
    Transaction,
    UploadedFile,
)


def truncate_tables():
    with Session(engine) as session:
        session.exec(delete(Transaction))
        session.exec(delete(UploadedFile))
        session.exec(delete(AssetValue))
        session.exec(delete(AssetCategory))
        session.exec(delete(AssetSubCategory))
        session.commit()
    print("Tables truncated successfully.")

if __name__ == "__main__":
    truncate_tables()
