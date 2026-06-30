import json
from copy import deepcopy
from typing import List, Tuple

from src.merger.confidence import ConfidenceEngine
from src.merger.provenance import ProvenanceTracker
from src.models.canonical_candidate import CanonicalCandidate
from src.normalizers.field_normalizers import normalize_skill_name


class MergeEngine:
    """
    Merges N CanonicalCandidate objects -- one per source -- into a
    single canonical record.

    `sources` is an ordered list of (source_name, CanonicalCandidate)
    tuples. Order encodes priority: earlier sources win scalar
    conflicts. Any number of sources is supported (1..N), including
    just a single source, so adding GitHub / LinkedIn / ATS JSON /
    recruiter notes later only means appending another tuple to this
    list -- the merge logic itself doesn't change.

    Collections (emails, phones, links, education, experience,
    projects): union + de-duplicate across all sources.

    Skills: union + de-duplicate by canonical name, additionally
    tracking which source(s) contributed each skill and the highest
    confidence seen for it -- matching the canonical
    {name, confidence, sources[]} shape.

    Scalars (full_name, location, headline, years_experience):
    first non-empty value wins by source priority; agreement across
    sources raises confidence, disagreement (conflict) lowers it.
    """

    COLLECTION_FIELDS = (
        "emails",
        "phones",
        "links",
        "education",
        "experience",
        "projects",
    )

    SCALAR_FIELDS = (
        "full_name",
        "location",
        "headline",
        "years_experience",
    )

    def __init__(self):

        self.confidence = ConfidenceEngine()

        self.provenance = ProvenanceTracker()

    # ---------------------------------------------------------

    def merge(
        self,
        sources: List[Tuple[str, CanonicalCandidate]],
    ) -> CanonicalCandidate:

        if not sources:
            return CanonicalCandidate()

        merged = CanonicalCandidate()

        merged.candidate_id = self.first_non_empty(
            [candidate.candidate_id for _, candidate in sources]
        )

        # ----------------------------
        # Scalars
        # ----------------------------

        for field in self.SCALAR_FIELDS:

            values = [
                (name, getattr(candidate, field))
                for name, candidate in sources
            ]

            value, confidence, provenance = self.merge_scalar_field(
                field,
                values,
                sources,
            )

            setattr(merged, field, deepcopy(value))

            merged.field_confidence[field] = confidence

            merged.provenance.append(provenance)

        # ----------------------------
        # Collections
        # ----------------------------

        for field in self.COLLECTION_FIELDS:

            values = [
                (name, getattr(candidate, field))
                for name, candidate in sources
            ]

            value, confidence, provenance = self.merge_collection_field(
                field,
                values,
            )

            setattr(merged, field, deepcopy(value))

            merged.field_confidence[field] = confidence

            merged.provenance.append(provenance)

        # ----------------------------
        # Skills (dedicated: tracks per-skill sources)
        # ----------------------------

        skill_values = [
            (name, candidate.skills) for name, candidate in sources
        ]

        skills, skills_confidence, skills_provenance = (
            self.merge_skill_field(skill_values)
        )

        merged.skills = skills

        merged.field_confidence["skills"] = skills_confidence

        merged.provenance.append(skills_provenance)

        # ----------------------------

        merged.overall_confidence = (
            round(
                sum(merged.field_confidence.values())
                / len(merged.field_confidence),
                2,
            )
            if merged.field_confidence
            else 0.0
        )

        return merged

    # ---------------------------------------------------------

    def merge_scalar_field(self, field, values, sources):

        non_empty = [
            (name, value)
            for name, value in values
            if not self.is_empty(value)
        ]

        if not non_empty:

            value = None
            winner_source = "none"
            agreement = 1
            conflict = False

        else:

            # `values` is already ordered by source priority, so the
            # first non-empty entry is the priority winner.
            winner_source, value = non_empty[0]

            distinct_values = {
                self.hashable(v) for _, v in non_empty
            }

            agreement = len(non_empty)
            conflict = len(distinct_values) > 1

        # Best extractor-reported confidence across all sources that
        # had a non-empty value for this field, used to blend with
        # the source-priority confidence below.

        extractor_confidences = [
            candidate.field_confidence.get(field)
            for _, candidate in sources
            if candidate.field_confidence.get(field) is not None
        ]

        extractor_confidence = (
            max(extractor_confidences)
            if extractor_confidences
            else 0.70
        )

        base_confidence = self.confidence.calculate(
            winner_source=winner_source,
            agreement_count=max(agreement, 1),
            conflict=conflict,
        )

        confidence = (
            round((base_confidence + extractor_confidence) / 2, 2)
            if non_empty
            else 0.0
        )

        contributing_sources = [
            name for name, v in values if not self.is_empty(v)
        ]

        if not non_empty:
            method = "missing"
        elif agreement > 1 and not conflict:
            method = "agreement"
        elif conflict:
            method = "conflict_resolved_by_priority"
        else:
            method = "priority"

        provenance = self.provenance.build(
            field,
            winner_source,
            method,
        )

        provenance["candidate_sources"] = contributing_sources

        return value, confidence, provenance

    # ---------------------------------------------------------

    def merge_collection_field(self, field, values):

        lists = [value or [] for _, value in values]

        merged = self.merge_lists(*lists)

        contributing_sources = [
            name for name, value in values if not self.is_empty(value)
        ]

        confidence = self.confidence.calculate(
            winner_source=(
                contributing_sources[0]
                if contributing_sources
                else "none"
            ),
            agreement_count=max(len(contributing_sources), 1),
            conflict=False,
        )

        method = "union_dedup" if contributing_sources else "missing"

        provenance = self.provenance.build(
            field,
            contributing_sources[0] if contributing_sources else "none",
            method,
        )

        provenance["candidate_sources"] = contributing_sources

        return merged, confidence, provenance

    # ---------------------------------------------------------

    def merge_skill_field(self, values):
        """
        values: list of (source_name, skills_list) across all
        sources. Builds the canonical {name, confidence, sources[]}
        shape, deduplicated by canonical skill name.
        """

        combined = {}

        for source_name, skills in values:

            for skill in skills or []:

                if isinstance(skill, dict):

                    name = skill.get("name", "").strip()

                    skill_confidence = skill.get("confidence", 0.5)

                else:

                    name = str(skill).strip()

                    skill_confidence = 0.5

                if not name:
                    continue

                canonical_name = normalize_skill_name(name)

                key = canonical_name.lower()

                if key not in combined:

                    combined[key] = {
                        "name": canonical_name,
                        "confidence": skill_confidence,
                        "sources": [source_name],
                    }

                else:

                    entry = combined[key]

                    if source_name not in entry["sources"]:
                        entry["sources"].append(source_name)

                    entry["confidence"] = round(
                        max(entry["confidence"], skill_confidence), 2
                    )

        skills = list(combined.values())

        contributing_sources = [
            name
            for name, skill_list in values
            if not self.is_empty(skill_list)
        ]

        confidence = self.confidence.calculate(
            winner_source=(
                contributing_sources[0]
                if contributing_sources
                else "none"
            ),
            agreement_count=max(len(contributing_sources), 1),
            conflict=False,
        )

        method = "skill_union" if contributing_sources else "missing"

        provenance = self.provenance.build(
            "skills",
            contributing_sources[0] if contributing_sources else "none",
            method,
        )

        provenance["candidate_sources"] = contributing_sources

        return skills, confidence, provenance

    # ---------------------------------------------------------

    def merge_lists(self, *lists):
        """
        Union + de-duplicate across any number of lists, in the
        order given (priority order). Works for both dict-shaped
        items (keyed by "name") and plain scalar items.
        """

        merged = []

        seen = set()

        for items in lists:

            for item in items or []:

                if isinstance(item, dict):

                    key = item.get("name", "").strip().lower()

                    if not key:
                        key = json.dumps(item, sort_keys=True)

                else:

                    key = str(item).strip().lower()

                if key in seen:
                    continue

                seen.add(key)

                merged.append(item)

        return merged

    # ---------------------------------------------------------

    @staticmethod
    def first_non_empty(values):

        for value in values:

            if value not in (None, ""):
                return value

        return None

    # ---------------------------------------------------------

    @staticmethod
    def hashable(value):
        """
        Makes dict/list values (e.g. the new location object)
        comparable for agreement/conflict detection.
        """

        if isinstance(value, (dict, list)):
            return json.dumps(value, sort_keys=True)

        return value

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
