from pathlib import Path

from src.parsers.resume_parser import ResumeParser
from src.parsers.csv_parser import CSVParser

from src.extractors.resume_extractor import ResumeExtractor

from src.transformer.candidate_transformer import CandidateTransformer
from src.merger.merge_engine import MergeEngine
from src.normalizers.normalizer import Normalizer


SAMPLE_RESUME = Path("sample_inputs/Salman_Resume_Google (1).pdf")
SAMPLE_CSV = Path("sample_inputs/recruiter.csv")


class TestMergeEngine:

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

        cls.candidate = Normalizer().normalize(merged)

    def test_candidate_id(self):

        assert self.candidate.candidate_id == "C002"

    def test_name(self):

        assert "salman" in self.candidate.full_name.lower()

    def test_email_merged(self):

        assert len(self.candidate.emails) >= 1

        assert (
            "031mdsalman@gmail.com"
            in self.candidate.emails
        )

    def test_phone_normalized(self):

        assert self.candidate.phones[0].startswith("+91")

    def test_location_structure(self):

        assert self.candidate.location["city"] == "Hyderabad"

        assert self.candidate.location["country"] == "IN"

    def test_skills_merged(self):

        names = {
            s["name"]
            for s in self.candidate.skills
        }

        assert "Java" in names
        assert "React" in names
        assert "FastAPI" in names

    def test_projects_preserved(self):

        assert len(self.candidate.projects) >= 1

    def test_provenance_exists(self):

        assert len(self.candidate.provenance) > 0

    def test_confidence_exists(self):

        assert isinstance(
            self.candidate.field_confidence,
            dict,
        )

        assert self.candidate.overall_confidence > 0

    def test_merge_keeps_resume_links(self):

        assert len(self.candidate.links) >= 2