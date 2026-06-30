from copy import deepcopy

from src.merger.confidence import ConfidenceEngine
from src.merger.provenance import ProvenanceTracker
from src.models.canonical_candidate import CanonicalCandidate


class MergeEngine:
    """
    Merge two CanonicalCandidate objects.

    Priority:
        Recruiter CSV > Resume

    Collections:
        Union + Deduplicate

    Scalars:
        Higher priority wins.
    """

    COLLECTION_FIELDS = {
        "emails",
        "phones",
        "links",
        "skills",
        "education",
        "experience",
        "projects",
    }

    DEFAULT_EMPTY = {
        "emails": [],
        "phones": [],
        "links": [],
        "skills": [],
        "education": [],
        "experience": [],
        "projects": [],
    }

    def __init__(self):

        self.confidence = ConfidenceEngine()

        self.provenance = ProvenanceTracker()

    # ---------------------------------------------------------

    def merge(
        self,
        resume: CanonicalCandidate,
        recruiter: CanonicalCandidate,
    ) -> CanonicalCandidate:

        merged = CanonicalCandidate()

        merged.candidate_id = (
            recruiter.candidate_id
            or resume.candidate_id
        )

        fields = [

            "full_name",
            "emails",
            "phones",
            "location",
            "headline",
            "links",
            "skills",
            "education",
            "experience",
            "projects",
            "years_experience",

        ]

        for field in fields:

            value, confidence, provenance = self.merge_field(

                field,

                getattr(resume, field),

                getattr(recruiter, field),

                resume,

                recruiter,

            )

            setattr(
                merged,
                field,
                deepcopy(value),
            )

            merged.field_confidence[field] = confidence

            merged.provenance.append(provenance)

        merged.overall_confidence = round(
            sum(merged.field_confidence.values())
            / len(merged.field_confidence),
            2,
        )

        return merged

    # ---------------------------------------------------------

    def merge_field(
        self,
        field,
        resume_value,
        recruiter_value,
        resume,
        recruiter,
    ):

        # ----------------------------
        # Collection fields
        # ----------------------------

        if field in self.COLLECTION_FIELDS:

            merged = self.merge_lists(
                resume_value,
                recruiter_value,
            )

            agreement = 2 if (
                resume_value
                and recruiter_value
            ) else 1

            confidence = self.confidence.calculate(
                winner_source="recruiter_csv"
                if recruiter_value
                else "resume",
                agreement_count=agreement,
                conflict=False,
            )

            provenance = {
                "field": field,
                "chosen_source":
                    "both"
                    if recruiter_value and resume_value
                    else (
                        "recruiter_csv"
                        if recruiter_value
                        else "resume"
                    ),
                "candidate_sources": [
                    s
                    for s, v in [
                        ("resume", resume_value),
                        ("recruiter_csv", recruiter_value),
                    ]
                    if not self.is_empty(v)
                ],
                "reason": "merged_collection",
            }

            return merged, confidence, provenance

        # ----------------------------
        # Scalar fields
        # ----------------------------

        recruiter_empty = self.is_empty(
            recruiter_value
        )

        resume_empty = self.is_empty(
            resume_value
        )

        if not recruiter_empty:

            value = recruiter_value

            source = "recruiter_csv"

        elif not resume_empty:

            value = resume_value

            source = "resume"

        else:

            value = None

            source = "resume"

        agreement = 1

        if (
            not recruiter_empty
            and
            not resume_empty
            and
            recruiter_value == resume_value
        ):
            agreement = 2

        # ----------------------------
        # Use extractor confidence
        # ----------------------------

        extractor_confidence = max(
            recruiter.field_confidence.get(field, 0.95),
            resume.field_confidence.get(field, 0.90),
        )

        confidence = min(
            1.0,
            round(
                (
                    self.confidence.calculate(
                        winner_source=source,
                        agreement_count=agreement,
                        conflict=(
                            recruiter_value != resume_value
                            and
                            not recruiter_empty
                            and
                            not resume_empty
                        ),
                    )
                    + extractor_confidence
                ) / 2,
                2,
            ),
        )

        provenance = {
            "field": field,
            "chosen_source": source,
            "candidate_sources": [
                s
                for s, v in [
                    ("resume", resume_value),
                    ("recruiter_csv", recruiter_value),
                ]
                if not self.is_empty(v)
            ],
            "reason":
                "agreement"
                if agreement == 2
                else (
                    "csv_priority"
                    if source == "recruiter_csv"
                    else "csv_missing"
                ),
        }

        return value, confidence, provenance

    # ---------------------------------------------------------

    def merge_lists(self, resume, recruiter):

        resume = resume or []
        recruiter = recruiter or []

        merged = []
        seen = set()

        for item in recruiter + resume:

            if isinstance(item, dict):

                key = item.get("name", "").strip().lower()

                if not key:
                    key = str(item).lower()

            else:

                key = str(item).strip().lower()

            if key in seen:
                continue

            seen.add(key)

            merged.append(item)

        return merged

    # ---------------------------------------------------------

    @staticmethod
    def is_empty(value):

        if value is None:
            return True

        if value == "":
            return True

        if value == []:
            return True

        return False