from src.models.canonical_candidate import CanonicalCandidate
from src.normalizers.field_normalizers import (
    normalize_email_value,
    normalize_location,
    normalize_phone_e164,
    normalize_skill_name,
)


class Normalizer:
    """
    Normalizes the CanonicalCandidate before projection.

    Performs:
    - Name normalization
    - Email normalization
    - Phone normalization (E.164)
    - Location normalization ({city, region, country})
    - Skill canonicalization (preserving per-skill confidence/sources)

    The actual normalization rules live in
    src.normalizers.field_normalizers, shared with the config-driven
    ProjectionEngine's per-field "normalize" key. That keeps exactly
    one implementation of each rule (e.g. E.164 phone formatting)
    instead of two copies that could silently drift apart.
    """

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

        candidate.location = normalize_location(
            candidate.location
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

            email = normalize_email_value(email)

            if not email or email in seen:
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

            phone = normalize_phone_e164(phone)

            if not phone or phone in seen:
                continue

            seen.add(phone)

            result.append(phone)

        return result

    # ---------------------------------------------

    def normalize_skills(self, skills):
        """
        Canonicalizes skill names while preserving the per-skill
        "confidence" and "sources" populated by MergeEngine. This is
        idempotent: running it again on already-merged skills just
        re-confirms the canonical name and dedupes safely.
        """

        if not skills:
            return []

        merged = {}

        for skill in skills:

            if isinstance(skill, dict):

                name = skill.get("name", "")

                confidence = skill.get("confidence", 0.5)

                sources = skill.get("sources", [])

            else:

                name = str(skill)

                confidence = 0.5

                sources = []

            canonical_name = normalize_skill_name(name)

            if not canonical_name:
                continue

            key = canonical_name.lower()

            if key not in merged:

                merged[key] = {

                    "name": canonical_name,
                    "confidence": confidence,
                    "sources": list(sources),

                }

            else:

                entry = merged[key]

                entry["confidence"] = round(
                    max(entry["confidence"], confidence), 2
                )

                for source in sources:

                    if source not in entry["sources"]:
                        entry["sources"].append(source)

        return list(merged.values())
