from pathlib import Path
import sys
from pprint import pprint

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.parsers.resume_parser import ResumeParser
from src.parsers.csv_parser import CSVParser

from src.extractors.resume_extractor import ResumeExtractor

from src.transformer.candidate_transformer import CandidateTransformer


def main():

    transformer = CandidateTransformer()

    # -------------------------------------------------
    # Resume -> Canonical
    # -------------------------------------------------

    resume_text = ResumeParser().parse(
        Path("sample_inputs/Salman_Resume_Google (1).pdf")
    )

    extracted = ResumeExtractor().extract(
        resume_text
    )

    canonical_resume = transformer.from_resume(
        extracted
    )

    print("\n")
    print("=" * 80)
    print("RESUME -> CANONICAL")
    print("=" * 80)

    pprint(canonical_resume.model_dump())

    # -------------------------------------------------
    # CSV -> Canonical
    # -------------------------------------------------

    csv_record = CSVParser().parse(
        Path("sample_inputs/recruiter.csv")
    )[1]

    canonical_csv = transformer.from_csv(
        csv_record
    )

    print("\n")
    print("=" * 80)
    print("CSV -> CANONICAL")
    print("=" * 80)

    pprint(canonical_csv.model_dump())


if __name__ == "__main__":
    main()