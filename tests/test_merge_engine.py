from pathlib import Path
import sys
from pprint import pprint

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.parsers.resume_parser import ResumeParser
from src.parsers.csv_parser import CSVParser

from src.extractors.resume_extractor import ResumeExtractor

from src.transformer.candidate_transformer import CandidateTransformer

from src.merger.merge_engine import MergeEngine

from src.normalizers.normalizer import Normalizer


def main():

    transformer = CandidateTransformer()

    # ---------------- Resume ----------------

    resume_text = ResumeParser().parse(
        Path("sample_inputs/Salman_Resume_Google (1).pdf")
    )

    extracted = ResumeExtractor().extract(
        resume_text
    )

    resume = transformer.from_resume(
        extracted
    )

    # ---------------- CSV ----------------

    csv = CSVParser().parse(
        Path("sample_inputs/recruiter.csv")
    )[1]

    recruiter = transformer.from_csv(
        csv
    )

    # ---------------- Merge ----------------

    merged = MergeEngine().merge(
        [
            ("recruiter_csv", recruiter),
            ("resume", resume),
        ]
    )

    # ---------------- Normalize ----------------

    merged = Normalizer().normalize(
        merged
    )

    pprint(merged.model_dump())


if __name__ == "__main__":
    main()