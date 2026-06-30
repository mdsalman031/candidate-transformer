import re

from src.extractors.base_extractor import BaseExtractor
from src.normalizers.field_normalizers import normalize_date_yyyymm


class EducationExtractor(BaseExtractor):

    DEGREE_PATTERNS = [
        r"\bb\.?tech\b",
        r"\bb\.?e\b",
        r"\bbachelor\b",
        r"\bm\.?tech\b",
        r"\bm\.?e\b",
        r"\bmaster\b",
        r"\bmca\b",
        r"\bbca\b",
        r"\bbsc\b",
        r"\bmsc\b",
        r"\bph\.?d\b",
        r"\bdiploma\b",
        r"\bintermediate\b",
        r"\bhigher secondary\b",
        r"\bsecondary\b",
        r"\bssc\b",
        r"\bhsc\b",
    ]

    YEAR_PATTERN = re.compile(r"(19|20)\d{2}")

    CGPA_PATTERN = re.compile(
        r"(?:cgpa|gpa)\s*[:\-]?\s*([0-9]{1,2}(?:\.[0-9]+)?)",
        re.IGNORECASE,
    )

    PERCENT_PATTERN = re.compile(
        r"([0-9]{1,3}(?:\.[0-9]+)?)\s*%",
        re.IGNORECASE,
    )

    def extract(self, sections):

        lines = [
            line.strip()
            for line in sections.get("education", [])
            if line.strip()
        ]

        if not lines:
            return self.failure("education")

        records = self.build_records(lines)

        education = []

        for record in records:

            education.append(
                {
                    "degree": self.extract_degree(record),
                    "institution": self.extract_institution(record),
                    "start_year": self.extract_start_year(record),
                    "end_year": self.extract_end_year(record),
                    "cgpa": self.extract_cgpa(record),
                }
            )

        confidence = self.compute_confidence(education)

        return self.success(
            value=education,
            confidence=confidence,
            provenance="education",
        )

    # ---------------------------------------------------------

    def build_records(self, lines):

        records = []

        current = []

        for line in lines:

            lower = line.lower()

            if any(
                re.search(pattern, lower)
                for pattern in self.DEGREE_PATTERNS
            ):

                if current:
                    records.append(current)

                current = [line]

            else:

                current.append(line)

        if current:
            records.append(current)

        return records

    # ---------------------------------------------------------

    def extract_degree(self, record):

        return record[0]

    # ---------------------------------------------------------

    def extract_institution(self, record):

        keywords = (
            "college",
            "university",
            "institute",
            "school",
            "academy",
            "polytechnic",
        )

        for line in record:

            lower = line.lower()

            if any(word in lower for word in keywords):
                return line

        return None

    # ---------------------------------------------------------

    def extract_start_year(self, record):

        years = []

        for line in record:

            years.extend(
                re.findall(r"(?:19|20)\d{2}", line)
            )

        if years:
            return normalize_date_yyyymm(years[0])

        return None

    # ---------------------------------------------------------

    def extract_end_year(self, record):

        years = []

        for line in record:

            years.extend(
                re.findall(r"(?:19|20)\d{2}", line)
            )

        if len(years) >= 2:
            return normalize_date_yyyymm(years[1])

        return None

    # ---------------------------------------------------------

    def extract_cgpa(self, record):

        for line in record:

            match = self.CGPA_PATTERN.search(line)

            if match:
                return match.group(1)

        for line in record:

            match = self.PERCENT_PATTERN.search(line)

            if match:
                return match.group(1)

        return None

    # ---------------------------------------------------------

    def compute_confidence(self, education):

        total = 0
        filled = 0

        for edu in education:

            for value in edu.values():

                total += 1

                if value not in (None, ""):
                    filled += 1

        if total == 0:
            return 0.0

        return round(filled / total, 2)