from src.extractors.base_extractor import BaseExtractor


class PersonalInfoExtractor(BaseExtractor):
    """
    Extracts:
        - Full Name
        - Location
        - Professional Headline
    """

    KNOWN_CITIES = {
        "hyderabad",
        "bangalore",
        "bengaluru",
        "chennai",
        "mumbai",
        "pune",
        "delhi",
        "kolkata",
        "telangana",
        "india",
    }

    def extract(self, sections):

        return {
            "full_name": self.extract_name(sections),
            "location": self.extract_location(sections),
            "headline": self.extract_headline(sections),
        }

    # --------------------------------------------------

    def extract_name(self, sections):

        header = sections.get("header", [])

        for line in header[:5]:

            line = line.strip()

            if (
                not line
                or "@" in line
                or any(char.isdigit() for char in line)
                or "linkedin" in line.lower()
                or "github" in line.lower()
                or "phone" in line.lower()
            ):
                continue

            return self.success(
                value=line.title(),
                confidence=1.0,
                provenance="header",
            )

        return self.failure("header")

    # --------------------------------------------------

    def extract_location(self, sections):

        # Check header first
        searchable_text = " ".join(sections.get("header", []))

        # If not found, search the entire resume
        if not searchable_text:
            searchable_text = ""

        searchable_text += " " + " ".join(
            [
                " ".join(lines)
                for lines in sections.values()
            ]
        )

        searchable_text = searchable_text.lower()

        for city in self.KNOWN_CITIES:

            if city in searchable_text:

                return self.success(
                    value=city.title(),
                    confidence=0.90,
                    provenance="resume",
                )

        return self.failure("resume")

    # --------------------------------------------------

    def extract_headline(self, sections):

        summary = sections.get("summary", [])

        if summary:

            return self.success(
                value=summary[0],
                confidence=0.95,
                provenance="summary",
            )

        # No summary found -> let LLM handle later
        return self.failure("summary")