from datetime import datetime

from src.extractors.base_extractor import BaseExtractor


class YearsExperienceExtractor(BaseExtractor):
    """
    Calculates total years of experience from extracted experience records.
    """

    def extract(self, experiences):

        if not experiences:
            return self.failure("experience")

        total_years = 0.0

        current_year = datetime.now().year

        for exp in experiences:

            try:

                start = exp.get("start_year")
                end = exp.get("end_year")

                if start is None:
                    continue

                start = int(start)

                if end is None:
                    end = current_year
                else:
                    end = int(end)

                if end >= start:
                    total_years += (end - start)

            except Exception:
                continue

        confidence = 1.0 if total_years > 0 else 0.0

        return self.success(
            value=round(total_years, 1),
            confidence=confidence,
            provenance="experience",
        )