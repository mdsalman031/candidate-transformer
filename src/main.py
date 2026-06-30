import argparse
import json
from pathlib import Path

from src.parsers.resume_parser import ResumeParser
from src.parsers.csv_parser import CSVParser

from src.extractors.resume_extractor import ResumeExtractor

from src.transformer.candidate_transformer import CandidateTransformer

from src.merger.merge_engine import MergeEngine

from src.normalizers.normalizer import Normalizer

from src.projector.projection import ProjectionEngine

from src.validator.schema_validator import SchemaValidator


class CandidateTransformerPipeline:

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

    def run(

        self,

        resume_path,

        csv_path,

        config_path,

        output_path,

        candidate_index=0,

    ):

        print("\nParsing Resume...")

        resume_text = self.resume_parser.parse(
            resume_path
        )

        print("Extracting Resume...")

        extracted = self.resume_extractor.extract(
            resume_text
        )

        resume_candidate = self.transformer.from_resume(
            extracted
        )

        print("Reading Recruiter CSV...")

        csv_records = self.csv_parser.parse(
            csv_path
        )

        if candidate_index >= len(csv_records):

            raise IndexError(
                "Candidate index out of range."
            )

        csv_candidate = self.transformer.from_csv(

            csv_records[candidate_index]

        )

        print("Merging...")

        merged = self.merger.merge(

            resume_candidate,

            csv_candidate,

        )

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


# -------------------------------------------------------------

def main():

    parser = argparse.ArgumentParser(

        description="Candidate Transformer"

    )

    parser.add_argument(

        "--resume",

        required=True,

        help="Resume PDF/DOCX path",

    )

    parser.add_argument(

        "--csv",

        required=True,

        help="Recruiter CSV path",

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