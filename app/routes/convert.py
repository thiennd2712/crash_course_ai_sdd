from fastapi import APIRouter, Form, HTTPException, UploadFile

from app.models import ConvertResponse, ErrorResponse
from app.services.pdf_service import convert_pdf
from app.services.validators import validate_upload

router = APIRouter()


@router.post(
    "/convert",
    response_model=ConvertResponse,
    responses={
        400: {"model": ErrorResponse},
        401: {"model": ErrorResponse},
        413: {"model": ErrorResponse},
    },
)
async def convert(
    file: UploadFile | None = None,
    password: str | None = Form(None),
) -> ConvertResponse:
    validate_upload(file)
    return convert_pdf(file, password)
