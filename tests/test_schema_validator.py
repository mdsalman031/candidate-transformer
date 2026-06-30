from pathlib import Path
import json

from src.parsers.resume_parser import ResumeParser
from src.parsers.csv_parser import CSVParser

from src.extractors.resume_extractor import ResumeExtractor

from src.transformer.candidate_transformer import CandidateTransformer
from src.merger.merge_engine import MergeEngine
from src.normalizers.normalizer import Normalizer
from src.projector.projection import ProjectionEngine
from src.validator.schema_validator import SchemaValidator


SAMPLE_RESUME = Path("sample_inputs/Salman_Resume_Google (1).pdf")
SAMPLE_CSV = Path("sample_inputs/recruiter.csv")


class TestSchemaValidator:

    @classmethod
    def setup_class(cls):

        transformer = CandidateTransformer()

        resume_text = ResumeParser().parse(SAMPLE_RESUME)

        extracted = ResumeExtractor().extract(
            resume_text
        )

        resume = transformer.from_resume(
            extracted
        )

        recruiter = transformer.from_csv(
            CSVParser().parse(SAMPLE_CSV)[1]
        )

        merged = MergeEngine().merge(
            [
                ("resume", resume),
                ("recruiter_csv", recruiter),
            ]
        )

        merged = Normalizer().normalize(
            merged
        )

        cls.output = ProjectionEngine().project(
            merged,
            "config/custom.json",
        )

    def test_validator_accepts_output(self):

        validator = SchemaValidator()

        config = json.loads(
            Path("config/custom.json").read_text()
        )

        validator.validate(
            self.output,
            config,
        )

    def test_required_fields_exist(self):

        assert "candidate_name" in self.output
        assert "primary_email" in self.output
        assert "phone" in self.output
        assert "skills" in self.output

    def test_confidence_exists(self):

        assert "overall_confidence" in self.output

    def test_provenance_exists(self):

        assert "provenance" in self.output