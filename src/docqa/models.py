"""Data models shared by the whole checker.

Pydantic models validate their fields when created, so a malformed Finding
(for example a confidence of 1.7) raises an error instead of slipping through.
"""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class Run(BaseModel):
    """A stretch of text with the same formatting, after resolving style inheritance."""

    text: str
    font_name: str | None  # None means the font could not be worked out
    font_size: float | None  # in points
    bold: bool
    highlight: bool
    inserted: bool  # inside an unaccepted tracked insertion


class Paragraph(BaseModel):
    index: int  # position in python-docx's document.paragraphs
    text: str  # visible text, including unaccepted tracked insertions
    style: str
    heading_level: int | None  # 0 for Title, 1+ for Heading 1+, None for body text
    runs: list[Run]
    inserted_text: list[str] = []
    deleted_text: list[str] = []
    comments: list[str] = []

    @property
    def is_heading(self) -> bool:
        return self.heading_level is not None

    @property
    def is_body(self) -> bool:
        return not self.is_heading and bool(self.text.strip())


class DocumentMeta(BaseModel):
    title: str | None
    author: str | None
    paragraph_count: int
    table_count: int
    word_count: int


class Document(BaseModel):
    name: str
    paragraphs: list[Paragraph]
    tables: list[list[list[str]]]  # table -> row -> cell text
    meta: DocumentMeta


class Finding(BaseModel):
    """One issue reported by a skill. Every skill, rule or LLM, returns these."""

    skill: str
    paragraph_index: int = Field(ge=0)
    quote: str = Field(min_length=1)  # exact text from the document
    issue: str
    suggested_fix: str
    severity: Literal["low", "medium", "high"]
    confidence: float = Field(ge=0.0, le=1.0)


class LLMFinding(BaseModel):
    """What the model reports for one issue. Our code adds the skill name afterwards."""

    paragraph_index: int = Field(ge=0, description="Index of the paragraph containing the quote.")
    quote: str = Field(min_length=1, description="The problem text, copied exactly from the paragraph.")
    issue: str = Field(min_length=1, description="What is wrong, in one sentence.")
    suggested_fix: str = Field(min_length=1, description="How to fix it, in one sentence.")
    severity: Literal["low", "medium", "high"]
    confidence: float = Field(ge=0.0, le=1.0, description="How sure you are that this is a real issue.")


class FindingsReport(BaseModel):
    """The input of the report_findings tool: every issue found, or an empty list."""

    findings: list[LLMFinding]


class HouseStyle(BaseModel):
    """The house style documents are checked against."""

    body_font: str = "Calibri"
    body_size: float = 11.0
