class ConfidenceEngine:
    """
    Computes confidence for merged values.
    """

    SOURCE_WEIGHTS = {
        "recruiter_csv": 0.95,
        "resume": 0.90,
    }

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
            0.50
        )

        if agreement_count > 1:
            score += self.AGREEMENT_BONUS * (agreement_count - 1)

        if conflict:
            score -= self.CONFLICT_PENALTY

        return max(
            0.0,
            min(round(score, 2), 1.0)
        )