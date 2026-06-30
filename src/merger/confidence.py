class ConfidenceEngine:
    """
    Computes confidence for merged values.

    Source weights represent how much a source is trusted by default,
    independent of any specific field's own extractor confidence.
    Listing every source type named in the problem statement here
    means a new source can be plugged into MergeEngine without this
    class needing any changes -- unknown source names simply fall
    back to DEFAULT_WEIGHT.
    """

    SOURCE_WEIGHTS = {
        "recruiter_csv": 0.95,
        "ats_json": 0.95,
        "resume": 0.90,
        "linkedin": 0.85,
        "github": 0.85,
        "recruiter_notes": 0.60,
    }

    DEFAULT_WEIGHT = 0.50

    AGREEMENT_BONUS = 0.05
    CONFLICT_PENALTY = 0.15

    def calculate(
        self,
        winner_source: str,
        agreement_count: int,
        conflict: bool,
    ) -> float:

        score = self.SOURCE_WEIGHTS.get(
            winner_source,
            self.DEFAULT_WEIGHT,
        )

        if agreement_count > 1:
            score += self.AGREEMENT_BONUS * (agreement_count - 1)

        if conflict:
            score -= self.CONFLICT_PENALTY

        return max(
            0.0,
            min(round(score, 2), 1.0)
        )
