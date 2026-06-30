from pathlib import Path

from src.parsers.resume_parser import ResumeParser
from src.parsers.csv_parser import CSVParser

from src.extractors.resume_extractor import ResumeExtractor
from src.transformer.candidate_transformer import CandidateTransformer
from src.merger.merge_engine import MergeEngine
from src.normalizers.normalizer import Normalizer
from src.projector.projection import ProjectionEngine


SAMPLE_RESUME = Path("sample_inputs/Salman_Resume_Google (1).pdf")
SAMPLE_CSV = Path("sample_inputs/recruiter.csv")


class TestProjection:

    @classmethod
    def setup_class(cls):

        transformer = CandidateTransformer()

        resume_text = ResumeParser().parse(SAMPLE_RESUME)

        extracted = ResumeExtractor().extract(resume_text)

        resume = transformer.from_resume(extracted)

        recruiter = transformer.from_csv(
            CSVParser().parse(SAMPLE_CSV)[1]
        )

        merged = MergeEngine().merge(
            [
                ("resume", resume),
                ("recruiter_csv", recruiter),
            ]
        )

        merged = Normalizer().normalize(merged)

        projector = ProjectionEngine()

        cls.default_output = projector.project(
            merged,
            "config/default.json",
        )

        cls.custom_output = projector.project(
            merged,
            "config/custom.json",
        )

    def test_default_contains_candidate_id(self):

        assert "candidate_id" in self.default_output

    def test_default_contains_provenance(self):

        assert "provenance" in self.default_output

    def test_default_contains_confidence(self):

        assert "overall_confidence" in self.default_output

    def test_custom_renamed_fields(self):

        assert "candidate_name" in self.custom_output
        assert "primary_email" in self.custom_output
        assert "phone" in self.custom_output
        assert "city" in self.custom_output

    def test_custom_projection_values(self):

        assert self.custom_output["candidate_name"] == "Md Salman"

        assert self.custom_output["primary_email"] == (
            "031mdsalman@gmail.com"
        )

        assert self.custom_output["phone"].startswith("+91")

    def test_skills_projected(self):

        assert isinstance(
            self.custom_output["skills"],
            list,
        )

        assert "Java" in self.custom_output["skills"]

    def test_projection_removes_unused_fields(self):

        assert "education" not in self.custom_output
        assert "projects" not in self.custom_output