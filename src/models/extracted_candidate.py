from pydantic import BaseModel

from src.models.extraction_result import ExtractionResult


class ExtractedCandidate(BaseModel):

    full_name: ExtractionResult
    location: ExtractionResult
    headline: ExtractionResult

    emails: ExtractionResult
    phones: ExtractionResult
    links: ExtractionResult

    skills: ExtractionResult

    education: ExtractionResult

    experience: ExtractionResult

    projects: ExtractionResult

    years_experience: ExtractionResult