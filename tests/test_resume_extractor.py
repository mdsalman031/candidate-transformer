from pathlib import Path

from src.parsers.resume_parser import ResumeParser
from src.extractors.resume_extractor import ResumeExtractor
from src.transformer.candidate_transformer import CandidateTransformer


SAMPLE_RESUME = Path("sample_inputs/Salman_Resume_Google (1).pdf")


class TestResumePipeline:

    @classmethod
    def setup_class(cls):

        resume_text = ResumeParser().parse(SAMPLE_RESUME)

        extracted = ResumeExtractor().extract(resume_text)

        cls.candidate = CandidateTransformer().from_resume(extracted)

    def test_candidate_created(self):

        assert self.candidate is not None

    def test_name(self):

        assert self.candidate.full_name is not None
        assert "salman" in self.candidate.full_name.lower()

    def test_email(self):

        assert len(self.candidate.emails) > 0
        assert self.candidate.emails[0] == "031mdsalman@gmail.com"

    def test_phone(self):

        assert len(self.candidate.phones) > 0

    def test_location(self):

        assert self.candidate.location is not None
        assert self.candidate.location["city"] == "Hyderabad"

    def test_links(self):

        assert len(self.candidate.links) >= 2

    def test_skills(self):

        assert len(self.candidate.skills) > 5

    def test_education(self):

        assert len(self.candidate.education) >= 2

    def test_projects(self):

        assert len(self.candidate.projects) >= 1

    def test_confidence_present(self):

        assert isinstance(
            self.candidate.field_confidence,
            dict,
        )

        assert self.candidate.overall_confidence >= 0

    def test_provenance_present(self):

        assert len(self.candidate.provenance) > 0

    def test_resume_source(self):

        assert (
            self.candidate.provenance[0]["source"]
            == "resume"
        )