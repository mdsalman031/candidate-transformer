import re

from src.extractors.base_extractor import BaseExtractor
from src.normalizers.field_normalizers import normalize_date_yyyymm


class ExperienceExtractor(BaseExtractor):
    """
    Extracts work experience from the Experience section.
    """

    YEAR_PATTERN = re.compile(r"(?:19|20)\d{2}")

    DATE_RANGE_PATTERN = re.compile(
        r"(?i)(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)?\.?\s*"
        r"(19|20)\d{2}"
    )

    def extract(self, sections):

        lines = [
            line.strip()
            for line in sections.get("experience", [])
            if line.strip()
        ]

        if not lines:
            return self.failure("experience")

        blocks = self.build_blocks(lines)

        experiences = []

        for block in blocks:

            experiences.append(
                {
                    "job_title": self.extract_title(block),
                    "company": self.extract_company(block),
                    "start_year": self.extract_start_year(block),
                    "end_year": self.extract_end_year(block),
                    "description": self.extract_description(block),
                }
            )

        confidence = self.compute_confidence(experiences)

        return self.success(
            value=experiences,
            confidence=confidence,
            provenance="experience",
        )

    # ----------------------------------------------------

    def build_blocks(self, lines):

        blocks = []
        current = []

        for line in lines:

            if not line:
                continue

            if current and len(line.split()) <= 6:
                blocks.append(current)
                current = []

            current.append(line)

        if current:
            blocks.append(current)

        return blocks

    # ----------------------------------------------------

    def extract_title(self, block):

        return block[0] if block else None

    # ----------------------------------------------------

    def extract_company(self, block):

        company_keywords = (
            "inc",
            "llc",
            "ltd",
            "limited",
            "technologies",
            "solutions",
            "software",
            "systems",
            "labs",
            "private",
            "corp",
            "company",
        )

        for line in block:

            lower = line.lower()

            if any(keyword in lower for keyword in company_keywords):
                return line

        return None

    # ----------------------------------------------------

    def extract_start_year(self, block):

        years = []

        for line in block:
            years.extend(self.YEAR_PATTERN.findall(line))

        if years:
            return normalize_date_yyyymm(years[0])

        return None

    # ----------------------------------------------------

    def extract_end_year(self, block):

        years = []

        for line in block:
            years.extend(self.YEAR_PATTERN.findall(line))

        if len(years) >= 2:
            return normalize_date_yyyymm(years[1])

        return None

    # ----------------------------------------------------

    def extract_description(self, block):

        if len(block) <= 2:
            return ""

        return " ".join(block[2:])

    # ----------------------------------------------------

    def compute_confidence(self, experiences):

        total = 0
        filled = 0

        for exp in experiences:

            for value in exp.values():

                total += 1

                if value not in (None, ""):
                    filled += 1

        if total == 0:
            return 0.0

        return round(filled / total, 2)