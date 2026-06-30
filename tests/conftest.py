from pathlib import Path
import sys

import pytest

# ----------------------------------------------------------
# Make project root importable regardless of where pytest
# is invoked.
# ----------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.parsers.csv_parser import CSVParser
from src.parsers.resume_parser import ResumeParser
from src.extractors.resume_extractor import ResumeExtractor
from src.transformer.candidate_transformer import CandidateTransformer
from src.models.canonical_candidate import CanonicalCandidate

# ----------------------------------------------------------
# Paths
# ----------------------------------------------------------

SAMPLE_DIR = PROJECT_ROOT / "sample_inputs"

RESUME_PATH = SAMPLE_DIR / "Salman_Resume_Google (1).pdf"
CSV_PATH = SAMPLE_DIR / "recruiter.csv"

DEFAULT_CONFIG = PROJECT_ROOT / "config" / "default.json"
CUSTOM_CONFIG = PROJECT_ROOT / "config" / "custom.json"

# ----------------------------------------------------------
# Session-scoped heavy fixtures
# ----------------------------------------------------------


@pytest.fixture(scope="session")
def resume_text():
    return ResumeParser().parse(RESUME_PATH)


@pytest.fixture(scope="session")
def extracted_resume(resume_text):
    return ResumeExtractor().extract(resume_text)


@pytest.fixture(scope="session")
def csv_records():
    return CSVParser().parse(CSV_PATH)

# ----------------------------------------------------------
# Function-scoped canonical candidates
# ----------------------------------------------------------


@pytest.fixture()
def resume_candidate(extracted_resume):
    return CandidateTransformer().from_resume(extracted_resume)


@pytest.fixture()
def csv_candidate(csv_records):
    # Row index 1 corresponds to MD Salman
    return CandidateTransformer().from_csv(csv_records[1])

# ----------------------------------------------------------
# Simple candidate fixture for lightweight unit tests
# ----------------------------------------------------------


@pytest.fixture()
def simple_candidate():
    return CanonicalCandidate(
        candidate_id="TEST001",
        full_name="Test User",
        emails=[
            "test@example.com",
            "test2@example.com",
        ],
        phones=[
            "9876543210",
            "+919876543210",
        ],
        location={
            "city": "Hyderabad",
            "region": "Telangana",
            "country": "IN",
        },
        headline="Software Engineer",
        skills=[
            {
                "name": "reactjs",
                "confidence": 0.95,
            },
            {
                "name": "Node",
                "confidence": 0.90,
            },
            {
                "name": "Python",
                "confidence": 0.90,
            },
        ],
        education=[
            {
                "institution": "CBIT",
                "degree": "B.Tech",
                "field": "CSE",
                "start_year": "2021-01",
                "end_year": "2025-01",
            }
        ],
        experience=[
            {
                "company": "Acme",
                "title": "Intern",
                "start_year": "2024-06",
                "end_year": "2024-12",
                "summary": "Built stuff",
            }
        ],
        overall_confidence=0.90,
    )