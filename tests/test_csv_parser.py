from pathlib import Path
import sys
from pprint import pprint

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.parsers.csv_parser import CSVParser


def main():

    parser = CSVParser()

    records = parser.parse(
        "sample_inputs/recruiter.csv"
    )

    print(f"\nParsed {len(records)} records\n")

    for i, record in enumerate(records, start=1):

        print("=" * 80)
        print(f"Candidate {i}")
        print("=" * 80)

        pprint(record.model_dump())


if __name__ == "__main__":
    main()