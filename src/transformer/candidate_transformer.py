from src.models.canonical_candidate import CanonicalCandidate
from src.models.extracted_candidate import ExtractedCandidate
from src.models.source_record import SourceRecord
from src.normalizers.field_normalizers import normalize_location


class CandidateTransformer:
    """
    Transforms different source-specific models into a single
    CanonicalCandidate representation.

    This is also where each source's own shape gets reduced to the
    canonical schema shape -- e.g. the resume skills extractor's
    internal "category" field is dropped here, since the canonical
    schema only defines {name, confidence, sources[]} for skills.
    """

    # ---------------------------------------------------------

    def from_resume(
        self,
        candidate: ExtractedCandidate,
    ) -> CanonicalCandidate:

        return CanonicalCandidate(

            full_name=self.get_value(candidate.full_name),

            emails=self.to_list(
                self.get_value(candidate.emails)
            ),

            phones=self.to_list(
                self.get_value(candidate.phones)
            ),

            location=normalize_location(
                self.get_value(candidate.location)
            ),

            headline=self.get_value(candidate.headline),

            links=self.get_value(candidate.links) or [],

            skills=self.to_canonical_skills(
                self.get_value(candidate.skills),
                default_confidence=candidate.skills.confidence,
            ),

            education=self.get_value(candidate.education) or [],

            experience=self.get_value(candidate.experience) or [],

            projects=self.get_value(candidate.projects) or [],

            years_experience=self.get_value(
                candidate.years_experience
            ),

            provenance=[

                {
                    "field": "_source",
                    "source": "resume",
                    "method": "resume_extractor",
                }

            ],

            field_confidence={

                "full_name": candidate.full_name.confidence,
                "emails": candidate.emails.confidence,
                "phones": candidate.phones.confidence,
                "location": candidate.location.confidence,
                "headline": candidate.headline.confidence,
                "skills": candidate.skills.confidence,
                "education": candidate.education.confidence,
                "experience": candidate.experience.confidence,
                "projects": candidate.projects.confidence,
                "years_experience": candidate.years_experience.confidence,
            },

            overall_confidence=self.average_confidence(candidate)

        )

    # ---------------------------------------------------------

    def from_csv(
        self,
        record: SourceRecord,
    ) -> CanonicalCandidate:

        fields = record.fields

        raw_skills = []

        if "skills" in fields:

            raw_skills = [

                {"name": skill.strip()}

                for skill in fields["skills"].split(",")

                if skill.strip()
            ]

        skills = self.to_canonical_skills(
            raw_skills,
            # Recruiter-entered skills are treated as high-confidence
            # direct input, not inferred from free text.
            default_confidence=0.99,
        )

        phones = []

        if fields.get("phone"):

            phones.append(fields["phone"])

        emails = []

        if fields.get("email"):

            emails.append(fields["email"])

        return CanonicalCandidate(

            candidate_id=fields.get("candidate_id"),

            full_name=fields.get("full_name"),

            emails=emails,

            phones=phones,

            location=normalize_location(fields.get("location")),

            headline=fields.get("headline"),

            skills=skills,

            provenance=[

                {
                    "field": "_source",
                    "source": "recruiter_csv",
                    "method": "csv_parser",
                }

            ],

            overall_confidence=0.95

        )

    # ---------------------------------------------------------

    @staticmethod
    def to_canonical_skills(skills, default_confidence=0.5):
        """
        Reduces any source-specific skill shape (which may include
        extra keys like "category") down to the canonical
        {name, confidence} shape. The "sources" list is intentionally
        not set here -- it gets populated once, at merge time, where
        the source name is actually known.
        """

        if not skills:
            return []

        result = []

        for skill in skills:

            if isinstance(skill, dict):

                name = skill.get("name", "").strip()

                confidence = skill.get(
                    "confidence",
                    default_confidence,
                )

            else:

                name = str(skill).strip()

                confidence = default_confidence

            if not name:
                continue

            result.append(
                {
                    "name": name,
                    "confidence": confidence,
                }
            )

        return result

    # ---------------------------------------------------------

    @staticmethod
    def get_value(result):

        if result is None:
            return None

        return result.value

    # ---------------------------------------------------------

    @staticmethod
    def to_list(value):

        if value is None:
            return []

        if isinstance(value, list):
            return value

        return [value]

    # ---------------------------------------------------------

    @staticmethod
    def average_confidence(candidate: ExtractedCandidate):

        scores = [

            candidate.full_name.confidence,

            candidate.location.confidence,

            candidate.headline.confidence,

            candidate.emails.confidence,

            candidate.phones.confidence,

            candidate.skills.confidence,

            candidate.education.confidence,

            candidate.experience.confidence,

            candidate.projects.confidence,

            candidate.years_experience.confidence,

        ]

        scores = [

            score

            for score in scores

            if score is not None

        ]

        if not scores:
            return 0.0

        return round(

            sum(scores) / len(scores),

            2

        )
