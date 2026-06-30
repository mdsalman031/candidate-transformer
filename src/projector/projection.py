import json
from pathlib import Path

from src.models.canonical_candidate import CanonicalCandidate


class ProjectionEngine:
    """
    Projects a CanonicalCandidate into the required output schema
    using a runtime configuration.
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

            value = self.resolve_path(
                candidate_dict,
                source,
            )

            # -------------------------------------------------
            # Missing handling
            # -------------------------------------------------

            if value is None or value == "":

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

        return data.get(path)

    # ---------------------------------------------------------

    @staticmethod
    def is_missing(value):

        return (
            value is None
            or value == ""
        )