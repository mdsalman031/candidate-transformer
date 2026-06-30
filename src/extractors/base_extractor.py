from src.models.extraction_result import ExtractionResult


class BaseExtractor:
    """
    Base class for all extractors.
    """

    def success(
        self,
        value,
        confidence: float = 1.0,
        provenance: str = "",
        used_llm: bool = False,
        metadata: dict | None = None,
    ) -> ExtractionResult:

        return ExtractionResult(
            value=value,
            confidence=confidence,
            provenance=provenance,
            used_llm=used_llm,
            metadata=metadata or {},
        )

    def failure(
        self,
        provenance: str = "",
        metadata: dict | None = None,
    ) -> ExtractionResult:

        return ExtractionResult(
            value=None,
            confidence=0.0,
            provenance=provenance,
            used_llm=False,
            metadata=metadata or {},
        )