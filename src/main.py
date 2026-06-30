import argparse
import json
import logging
from pathlib import Path

from src.parsers.resume_parser import ResumeParser
from src.parsers.csv_parser import CSVParser

from src.extractors.resume_extractor import ResumeExtractor

from src.transformer.candidate_transformer import CandidateTransformer

from src.merger.merge_engine import MergeEngine

from src.normalizers.normalizer import Normalizer

from src.projector.projection import ProjectionEngine

from src.validator.schema_validator import SchemaValidator

from src.models.canonical_candidate import CanonicalCandidate


logging.basicConfig(level=logging.INFO, format="%(message)s")
logger = logging.getLogger("candidate_transformer")


class CandidateTransformerPipeline:
    """
    detect -> extract -> normalize -> merge -> confidence ->
    project-to-output -> validate

    Robustness contract: a missing or garbage source must not crash
    the run. Each source is loaded independently and, on any failure
    (missing file, unsupported format, unparsable content, an
    out-of-range CSV row, ...), degrades to an empty CanonicalCandidate
    for that source instead of raising. Unknown values become null,
    never invented.
    """

    def __init__(self):

        self.resume_parser = ResumeParser()
        self.csv_parser = CSVParser()

        self.resume_extractor = ResumeExtractor()

        self.transformer = CandidateTransformer()

        self.merger = MergeEngine()

        self.normalizer = Normalizer()

        self.projector = ProjectionEngine()

        self.validator = SchemaValidator()

    # -------------------------------------------------------

    def load_resume_source(self, resume_path):
        """
        Returns a CanonicalCandidate for the resume source, or None
        if no resume_path was given at all. Never raises: a missing
        file, an unsupported format, or a parse/extraction failure
        all degrade to an empty CanonicalCandidate so the rest of the
        pipeline can still run on whatever other sources are usable.
        """

        if not resume_path:
            return None

        try:

            resume_text = self.resume_parser.parse(resume_path)

            if not resume_text or not resume_text.strip():

                logger.warning(
                    "Resume '%s' produced no extractable text; "
                    "treating the resume source as empty.",
                    resume_path,
                )

                return CanonicalCandidate()

            extracted = self.resume_extractor.extract(resume_text)

            return self.transformer.from_resume(extracted)

        except Exception as exc:

            logger.warning(
                "Resume source '%s' failed (%s); degrading to an "
                "empty resume record instead of failing the run.",
                resume_path,
                exc,
            )

            return CanonicalCandidate()

    # -------------------------------------------------------

    def load_csv_source(self, csv_path, candidate_index):
        """
        Returns a CanonicalCandidate for the recruiter CSV source, or
        None if no csv_path was given at all. Never raises: a missing
        file, an empty/malformed CSV, or an out-of-range candidate
        index all degrade to an empty CanonicalCandidate.
        """

        if not csv_path:
            return None

        try:

            csv_records = self.csv_parser.parse(csv_path)

            if not csv_records:

                logger.warning(
                    "Recruiter CSV '%s' produced no usable rows; "
                    "treating the CSV source as empty.",
                    csv_path,
                )

                return CanonicalCandidate()

            if candidate_index >= len(csv_records):

                logger.warning(
                    "Candidate index %s is out of range for '%s' "
                    "(%s rows); treating the CSV source as empty.",
                    candidate_index,
                    csv_path,
                    len(csv_records),
                )

                return CanonicalCandidate()

            return self.transformer.from_csv(
                csv_records[candidate_index]
            )

        except Exception as exc:

            logger.warning(
                "Recruiter CSV source '%s' failed (%s); degrading "
                "to an empty CSV record instead of failing the run.",
                csv_path,
                exc,
            )

            return CanonicalCandidate()

    # -------------------------------------------------------

    def run(

        self,

        resume_path,
        csv_path,
        config_path,
        output_path,
        candidate_index=0,

    ):

        print("\nParsing & extracting sources...")

        resume_candidate = self.load_resume_source(resume_path)

        csv_candidate = self.load_csv_source(
            csv_path,
            candidate_index,
        )

        # Priority order: recruiter CSV first, then resume. Any
        # number of (source_name, CanonicalCandidate) tuples can be
        # appended here for additional source types (GitHub,
        # LinkedIn, ATS JSON, recruiter notes, ...) without changing
        # MergeEngine at all. A source whose path wasn't provided at
        # all is simply absent from this list, rather than included
        # as a fake "attempted but empty" entry.

        sources = []

        if csv_candidate is not None:
            sources.append(("recruiter_csv", csv_candidate))

        if resume_candidate is not None:
            sources.append(("resume", resume_candidate))

        if not sources:

            raise ValueError(
                "No usable source was provided. At least one of "
                "--resume or --csv is required."
            )

        print("Merging...")

        merged = self.merger.merge(sources)

        print("Normalizing...")

        merged = self.normalizer.normalize(
            merged
        )

        print("Projecting...")

        projected = self.projector.project(

            merged,

            config_path,

        )

        config = json.loads(

            Path(config_path).read_text(

                encoding="utf-8"

            )

        )

        print("Validating Schema...")

        self.validator.validate(

            projected,

            config,

        )

        Path(output_path).parent.mkdir(

            parents=True,

            exist_ok=True,

        )

        with open(

            output_path,

            "w",

            encoding="utf-8",

        ) as f:

            json.dump(

                projected,

                f,

                indent=4,

                ensure_ascii=False,

            )

        print("\nDone!")

        print(f"Output written to:\n{output_path}")

        return projected


# -------------------------------------------------------------

def main():

    parser = argparse.ArgumentParser(

        description="Candidate Transformer"

    )

    parser.add_argument(

        "--resume",

        required=False,

        default=None,

        help="Resume PDF/DOCX path (optional if --csv is given)",

    )

    parser.add_argument(

        "--csv",

        required=False,

        default=None,

        help="Recruiter CSV path (optional if --resume is given)",

    )

    parser.add_argument(

        "--config",

        default="config/default.json",

    )

    parser.add_argument(

        "--output",

        default="output/final_candidate.json",

    )

    parser.add_argument(

        "--candidate",

        type=int,

        default=0,

        help="Candidate index inside recruiter CSV",

    )

    args = parser.parse_args()

    CandidateTransformerPipeline().run(

        resume_path=args.resume,

        csv_path=args.csv,

        config_path=args.config,

        output_path=args.output,

        candidate_index=args.candidate,

    )


if __name__ == "__main__":
    main()
