from fastapi import APIRouter, HTTPException, UploadFile

from app.models import ConvertResponse, ErrorResponse
from app.services.pdf_service import convert_pdf
from app.services.validators import validate_upload

router = APIRouter()


@router.post(
    "/convert",
    response_model=ConvertResponse,
    responses={
        400: {"model": ErrorResponse},
        413: {"model": ErrorResponse},
    },
)
async def convert(file: UploadFile | None = None) -> ConvertResponse:
    validate_upload(file)
    return convert_pdf(file)
