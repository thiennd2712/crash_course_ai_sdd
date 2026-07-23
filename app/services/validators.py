import os

from fastapi import HTTPException, UploadFile

MAX_FILE_SIZE_BYTES = int(os.getenv("MAX_FILE_SIZE_BYTES", str(1024 * 1024)))


def validate_file_present(file: UploadFile | None) -> None:
    if file is None:
        raise HTTPException(status_code=400, detail="No file provided")


def validate_pdf(file: UploadFile) -> None:
    magic = file.file.read(4)
    file.file.seek(0)

    if magic != b"%PDF":
        raise HTTPException(status_code=400, detail="File is not a valid PDF")


def validate_file_size(file: UploadFile, max_bytes: int | None = None) -> None:
    if max_bytes is None:
        max_bytes = int(os.getenv("MAX_FILE_SIZE_BYTES", str(1024 * 1024)))

    file.file.seek(0, 2)
    size = file.file.tell()
    file.file.seek(0)

    if size > max_bytes:
        raise HTTPException(status_code=413, detail="File too large")


def validate_upload(file: UploadFile | None) -> None:
    validate_file_present(file)
    validate_file_size(file)
    validate_pdf(file)
