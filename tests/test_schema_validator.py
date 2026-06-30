from pathlib import Path
import sys
import json

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.parsers.resume_parser import ResumeParser
from src.parsers.csv_parser import CSVParser

from src.extractors.resume_extractor import ResumeExtractor

from src.transformer.candidate_transformer import CandidateTransformer

from src.merger.merge_engine import MergeEngine

from src.normalizers.normalizer import Normalizer

from src.projector.projection import ProjectionEngine

from src.validator.schema_validator import SchemaValidator


def main():

    transformer = CandidateTransformer()

    # -------------------------------------------------
    # Resume
    # -------------------------------------------------

    resume_text = ResumeParser().parse(
        Path("sample_inputs/Salman_Resume_Google (1).pdf")
    )

    extracted = ResumeExtractor().extract(
        resume_text
    )

    resume = transformer.from_resume(
        extracted
    )

    # -------------------------------------------------
    # CSV
    # -------------------------------------------------

    csv = CSVParser().parse(
        Path("sample_inputs/recruiter.csv")
    )[1]

    recruiter = transformer.from_csv(
        csv
    )

    # -------------------------------------------------
    # Merge
    # -------------------------------------------------

    merged = MergeEngine().merge(
        [
            ("recruiter_csv", recruiter),
            ("resume", resume),
        ]
    )

    # -------------------------------------------------
    # Normalize
    # -------------------------------------------------

    merged = Normalizer().normalize(
        merged
    )

    # -------------------------------------------------
    # Projection
    # -------------------------------------------------

    projector = ProjectionEngine()

    projected = projector.project(
        merged,
        "config/default.json",
    )

    # -------------------------------------------------
    # Load Config
    # -------------------------------------------------

    config = json.loads(
        Path("config/default.json").read_text(
            encoding="utf-8"
        )
    )

    # -------------------------------------------------
    # Validation
    # -------------------------------------------------

    validator = SchemaValidator()

    validator.validate(
        projected,
        config,
    )

    print("\n")
    print("=" * 80)
    print("SCHEMA VALIDATION PASSED")
    print("=" * 80)
    print("\nThe projected output conforms to the configured schema.\n")


if __name__ == "__main__":
    main()