from typing import Any


class SchemaValidator:
    """
    Validates projected output against the runtime configuration.

    Checks:
    - Required fields
    - Missing values
    - Basic data types
    """

    TYPE_MAP = {
        "string": str,
        "number": (int, float),
        "boolean": bool,
        "object": dict,
        "string[]": list,
        "object[]": list,
        "number[]": list,
    }

    # ---------------------------------------------------------

    def validate(
        self,
        projected_output: dict,
        config: dict,
    ) -> None:

        fields = config.get("fields", [])

        for field in fields:

            output_name = field["path"]

            required = field.get("required", False)

            expected_type = field.get("type")

            value = projected_output.get(output_name)

            # ------------------------------------------
            # Required
            # ------------------------------------------

            if required and self.is_missing(value):

                raise ValueError(
                    f"Required field '{output_name}' is missing."
                )

            if value is None:
                continue

            # ------------------------------------------
            # Type Validation
            # ------------------------------------------

            if expected_type is None:
                continue

            self.validate_type(
                output_name,
                value,
                expected_type,
            )

    # ---------------------------------------------------------

    def validate_type(
        self,
        field_name: str,
        value: Any,
        expected: str,
    ):

        if expected.endswith("[]"):

            if not isinstance(value, list):

                raise TypeError(
                    f"{field_name} should be a list."
                )

            element_type = expected[:-2]

            if element_type == "string":

                if not all(
                    isinstance(x, str)
                    for x in value
                ):
                    raise TypeError(
                        f"{field_name} should contain strings."
                    )

            elif element_type == "number":

                if not all(
                    isinstance(x, (int, float))
                    for x in value
                ):
                    raise TypeError(
                        f"{field_name} should contain numbers."
                    )

            elif element_type == "object":

                if not all(
                    isinstance(x, dict)
                    for x in value
                ):
                    raise TypeError(
                        f"{field_name} should contain objects."
                    )

            return

        python_type = self.TYPE_MAP.get(expected)

        if python_type is None:
            return

        if not isinstance(value, python_type):

            raise TypeError(

                f"{field_name} expected {expected}, "

                f"got {type(value).__name__}"

            )

    # ---------------------------------------------------------

    @staticmethod
    def is_missing(value):

        return (

            value is None

            or value == ""

            or value == []

        )