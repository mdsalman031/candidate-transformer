from pathlib import Path
from typing import List

import pandas as pd

from src.models.source_record import SourceRecord


class CSVParser:
    """
    Parses recruiter CSV files into SourceRecord objects.

    Responsibilities:
    - Validate CSV existence
    - Remove empty rows
    - Remove empty columns
    - Trim whitespace
    - Normalize missing values
    - Return generic SourceRecord objects
    """

    def parse(self, file_path: str | Path) -> List[SourceRecord]:

        file_path = Path(file_path)

        if not file_path.exists():
            raise FileNotFoundError(f"CSV not found: {file_path}")

        df = pd.read_csv(file_path)

        if df.empty:
            return []

        # Remove completely empty rows
        df = df.dropna(how="all")

        # Normalize column names
        df.columns = [
            str(col).strip()
            for col in df.columns
        ]

        records: List[SourceRecord] = []

        for row in df.to_dict(orient="records"):

            cleaned = {}

            for key, value in row.items():

                if pd.isna(value):
                    continue

                if isinstance(value, str):
                    value = value.strip()

                    if value == "":
                        continue

                cleaned[key] = value

            if not cleaned:
                continue

            records.append(

                SourceRecord(

                    source="recruiter_csv",

                    fields=cleaned
                )

            )

        return records