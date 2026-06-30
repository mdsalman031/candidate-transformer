import json
from pathlib import Path

from src.models.canonical_candidate import CanonicalCandidate
from src.normalizers.field_normalizers import apply_normalizer


class ProjectionEngine:
    """
    Projects a CanonicalCandidate into the requested output schema
    using a runtime configuration.

    The runtime config can, per field:
        - select which canonical fields to include ("path" / "from")
        - rename / remap a field from a canonical path
        - request per-field normalization via "normalize"
          (e.g. "E164" for phones, "canonical" for skills)
        - mark a field "required"
    and globally:
        - toggle "include_confidence" / "include_provenance"
        - choose "on_missing": "null" | "omit" | "error"

    This keeps the internal canonical record (CanonicalCandidate) and
    the output projection cleanly separated: the canonical record is
    never mutated here, only read from.
    """

    # ---------------------------------------------------------

    def project(
        self,
        candidate: CanonicalCandidate,
        config_path: str | Path,
    ) -> dict:

        config = json.loads(
            Path(config_path).read_text(encoding="utf-8")
        )

        candidate_dict = candidate.model_dump()

        output = {}

        on_missing = config.get("on_missing", "null")

        # -----------------------------------------------------

        for field in config.get("fields", []):

            output_name = field["path"]

            source = field.get("from", output_name)

            required = field.get("required", False)

            normalize_name = field.get("normalize")

            value = self.resolve_path(
                candidate_dict,
                source,
            )

            # -------------------------------------------------
            # Normalization (config-driven)
            # -------------------------------------------------
            # Applied before the missing check, since a normalizer
            # may legitimately turn a garbage value into None (e.g.
            # an unparsable phone number) — that result should still
            # go through on_missing handling below.

            if normalize_name and not self.is_missing(value):

                value = apply_normalizer(
                    normalize_name,
                    value,
                )

            # -------------------------------------------------
            # Missing handling
            # -------------------------------------------------

            if self.is_missing(value):

                if required or on_missing == "error":

                    raise ValueError(
                        f"Missing required field: {output_name}"
                    )

                if on_missing == "omit":
                    continue

                value = None

            # Preserve empty collections instead of converting
            # them to null.

            elif isinstance(value, list) and len(value) == 0:

                value = []

            output[output_name] = value

        # -----------------------------------------------------

        if config.get("include_confidence", True):

            output["field_confidence"] = (
                candidate.field_confidence
            )

            output["overall_confidence"] = (
                candidate.overall_confidence
            )

        if config.get("include_provenance", True):

            output["provenance"] = (
                candidate.provenance
            )

        return output

    # ---------------------------------------------------------

    def resolve_path(
        self,
        data,
        path,
    ):

        # emails[0]

        if "[0]" in path:

            field = path.replace("[0]", "")

            value = data.get(field, [])

            if isinstance(value, list) and value:
                return value[0]

            return None

        # skills[].name

        if "[]" in path:

            left, right = path.split("[]")

            left = left.rstrip(".")

            right = right.lstrip(".")

            array = data.get(left, [])

            result = []

            for item in array:

                if isinstance(item, dict):
                    result.append(item.get(right))

            return result

        # plain key or dotted nested path, e.g. "location.city"

        current = data

        for part in path.split("."):

            if isinstance(current, dict):
                current = current.get(part)
            else:
                return None

        return current

    # ---------------------------------------------------------

    @staticmethod
    def is_missing(value):

        return (
            value is None
            or value == ""
        )
