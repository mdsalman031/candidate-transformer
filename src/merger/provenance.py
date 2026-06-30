class ProvenanceTracker:
    """
    Stores provenance for every merged field.
    """

    def build(
        self,
        field_name: str,
        source: str,
        method: str,
    ):

        return {
            "field": field_name,
            "source": source,
            "method": method,
        }