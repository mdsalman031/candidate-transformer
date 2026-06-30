import re

from src.extractors.base_extractor import BaseExtractor


class ProjectsExtractor(BaseExtractor):
    """
    Extracts projects from the Projects section.
    """

    TECHNOLOGY_PATTERN = re.compile(
        r"\b(Java|Python|C\+\+|JavaScript|TypeScript|React|Node\.?js|Express|FastAPI|Flask|Django|Spring Boot|MongoDB|MySQL|PostgreSQL|SQLite|Docker|AWS|Git|HTML|CSS)\b",
        re.IGNORECASE,
    )

    def extract(self, sections):

        lines = [
            line.strip()
            for line in sections.get("projects", [])
            if line.strip()
        ]

        if not lines:
            return self.failure("projects")

        blocks = self.build_blocks(lines)

        projects = []

        for block in blocks:

            projects.append(
                {
                    "name": self.extract_name(block),
                    "description": self.extract_description(block),
                    "technologies": self.extract_technologies(block),
                }
            )

        confidence = self.compute_confidence(projects)

        return self.success(
            value=projects,
            confidence=confidence,
            provenance="projects",
        )

    # --------------------------------------------------

    def build_blocks(self, lines):

        blocks = []
        current = []

        for line in lines:

            if current and len(line.split()) <= 8:
                blocks.append(current)
                current = []

            current.append(line)

        if current:
            blocks.append(current)

        return blocks

    # --------------------------------------------------

    def extract_name(self, block):

        if not block:
            return None

        return block[0]

    # --------------------------------------------------

    def extract_description(self, block):

        if len(block) <= 1:
            return ""

        return " ".join(block[1:])

    # --------------------------------------------------

    def extract_technologies(self, block):

        text = " ".join(block)

        technologies = set()

        for match in self.TECHNOLOGY_PATTERN.findall(text):
            technologies.add(match)

        return sorted(technologies)

    # --------------------------------------------------

    def compute_confidence(self, projects):

        total = 0
        filled = 0

        for project in projects:

            for value in project.values():

                total += 1

                if value not in (None, "", []):
                    filled += 1

        if total == 0:
            return 0.0

        return round(filled / total, 2)