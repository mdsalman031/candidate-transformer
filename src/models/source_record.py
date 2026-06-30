from pydantic import BaseModel, Field
from typing import Any, Dict


class SourceRecord(BaseModel):
    """
    Represents data extracted from a single source.
    """

    source: str = Field(..., description="Source name (e.g., recruiter_csv, resume)")
    fields: Dict[str, Any] = Field(
        default_factory=dict,
        description="Extracted raw fields from the source"
    )