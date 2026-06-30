from typing import Any

from pydantic import BaseModel, Field


class ExtractionResult(BaseModel):
    """
    Standard output returned by every extractor.
    """

    value: Any

    confidence: float = Field(
        ge=0.0,
        le=1.0
    )

    provenance: str

    used_llm: bool = False

    metadata: dict = Field(default_factory=dict)