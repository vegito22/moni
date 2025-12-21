"""Bank statement upload endpoints."""

from fastapi import APIRouter, Depends, File, Form, UploadFile
from fastapi.responses import JSONResponse

from app.dependencies import get_statement_processor
from app.models import BankEnum

router = APIRouter(prefix="/statements", tags=["statements"])


@router.post("/upload")
async def upload_statement(
    file: UploadFile = File(...),
    bank: BankEnum | None = Form(None),
    statement_processor=Depends(get_statement_processor),
):
    """
    Upload a bank statement CSV file.

    Supports: Bank of America, Chase, Citibank, Discover, Amex, Capital One.
    """
    result = await statement_processor.process(file, bank)
    return JSONResponse(result)
