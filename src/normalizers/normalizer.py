import re

from src.models.canonical_candidate import CanonicalCandidate


class Normalizer:
    """
    Normalizes the CanonicalCandidate before projection.

    Performs:
    - Name normalization
    - Email normalization
    - Phone normalization
    - Skill normalization
    - Duplicate removal
    """

    # ---------------------------------------------

    SKILL_ALIASES = {

        "reactjs": "React",
        "react.js": "React",
        "node": "Node.js",
        "nodejs": "Node.js",
        "express": "Express.js",
        "js": "JavaScript",
        "ts": "TypeScript",
        "mongo": "MongoDB",
        "postgres": "PostgreSQL",

    }

    # ---------------------------------------------

    def normalize(
        self,
        candidate: CanonicalCandidate,
    ) -> CanonicalCandidate:

        candidate.full_name = self.normalize_name(
            candidate.full_name
        )

        candidate.emails = self.normalize_emails(
            candidate.emails
        )

        candidate.phones = self.normalize_phones(
            candidate.phones
        )

        candidate.skills = self.normalize_skills(
            candidate.skills
        )

        return candidate

    # ---------------------------------------------

    def normalize_name(self, name):

        if not name:
            return name

        return " ".join(

            part.capitalize()

            for part in name.split()

        )

    # ---------------------------------------------

    def normalize_emails(self, emails):

        if not emails:
            return []

        seen = set()

        result = []

        for email in emails:

            email = email.strip().lower()

            if email in seen:
                continue

            seen.add(email)

            result.append(email)

        return result

    # ---------------------------------------------

    def normalize_phones(self, phones):

        if not phones:
            return []

        seen = set()

        result = []

        for phone in phones:

            digits = re.sub(
                r"\D",
                "",
                phone,
            )

            if len(digits) == 10:

                digits = "91" + digits

            if not digits.startswith("91"):

                digits = "91" + digits

            phone = "+" + digits

            if phone in seen:
                continue

            seen.add(phone)

            result.append(phone)

        return result

    # ---------------------------------------------

    def normalize_skills(self, skills):

        if not skills:
            return []

        merged = {}

        for skill in skills:

            if isinstance(skill, str):

                name = skill

                category = None

            else:

                name = skill.get(
                    "name",
                    "",
                )

                category = skill.get(
                    "category",
                )

            key = name.lower().strip()

            key = self.SKILL_ALIASES.get(
                key,
                name,
            )

            if key not in merged:

                merged[key] = {

                    "name": key

                }

                if category:

                    merged[key]["category"] = category

            elif category:

                merged[key]["category"] = category

        return list(

            merged.values()

        )