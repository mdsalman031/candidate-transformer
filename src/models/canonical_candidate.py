from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class CanonicalCandidate(BaseModel):
    """
    Canonical representation used throughout the pipeline.
    Every source (Resume, Recruiter CSV, etc.) is transformed
    into this model before merging.
    """

    candidate_id: Optional[str] = None

    full_name: Optional[str] = None

    emails: List[str] = Field(default_factory=list)

    phones: List[str] = Field(default_factory=list)

    location: Optional[Dict[str, Any]] = None

    headline: Optional[str] = None

    links: List[Dict[str, Any]] = Field(default_factory=list)

    years_experience: Optional[float] = None

    skills: List[Dict[str, Any]] = Field(default_factory=list)

    education: List[Dict[str, Any]] = Field(default_factory=list)

    experience: List[Dict[str, Any]] = Field(default_factory=list)

    projects: List[Dict[str, Any]] = Field(default_factory=list)

    provenance: List[Dict[str, Any]] = Field(default_factory=list)

    field_confidence: Dict[str, float] = Field(default_factory=dict)

    overall_confidence: float = 0.0