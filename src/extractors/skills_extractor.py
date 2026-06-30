import json
from pathlib import Path

from src.extractors.base_extractor import BaseExtractor


class SkillsExtractor(BaseExtractor):

    def __init__(self):

        config = Path("config") / "skills.json"

        with open(config, "r", encoding="utf-8") as f:
            self.skills = json.load(f)

    def extract(self, sections):

        text = " ".join(sections.get("skills", []))

        text = text.lower()

        found = []

        for category, skills in self.skills.items():

            for canonical, aliases in skills.items():

                for alias in aliases:

                    if alias.lower() in text:

                        found.append(
                            {
                                "name": canonical,
                                "category": category,
                                "confidence": 0.95,
                            }
                        )

                        break

        unique = []

        seen = set()

        for skill in found:

            if skill["name"] not in seen:

                seen.add(skill["name"])

                unique.append(skill)

        confidence = 0.95 if unique else 0.0

        if not unique:

            return self.failure("skills")

        return self.success(
            value=unique,
            confidence=confidence,
            provenance="skills"
        )