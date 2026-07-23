from pydantic import BaseModel


class ContentEntry(BaseModel):
    page: int
    text: str
    title: str | None = None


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


class KeywordEntry(BaseModel):
    word: str
    count: int


class ConvertResponse(BaseModel):
    metadata: MetadataResponse
    content: list[ContentEntry]
    tables: list[TableEntry]
    contacts: list[str] = []
    links: list[str] = []
    keywords: list[KeywordEntry] = []
    emails: list[str] = []


class ErrorResponse(BaseModel):
    error: str
