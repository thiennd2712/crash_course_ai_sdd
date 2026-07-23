from pydantic import BaseModel


class TextEntry(BaseModel):
    page: int
    content: str


class TableEntry(BaseModel):
    page: int
    table_index: int
    rows: list[list[str]]


class MetadataResponse(BaseModel):
    filename: str
    page_count: int
    file_size_bytes: int
    title: str | None = None
    author: str | None = None
    subject: str | None = None
    creator: str | None = None
    producer: str | None = None
    creation_date: str | None = None
    modification_date: str | None = None


class ConvertResponse(BaseModel):
    metadata: MetadataResponse
    text: list[TextEntry]
    tables: list[TableEntry]


class ErrorResponse(BaseModel):
    error: str
