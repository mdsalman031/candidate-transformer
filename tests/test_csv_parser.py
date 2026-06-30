import pytest

from src.parsers.csv_parser import CSVParser
from src.transformer.candidate_transformer import CandidateTransformer


# ----------------------------------------------------------
# CSV Parser
# ----------------------------------------------------------

class TestCSVParser:

    def test_parses_expected_row_count(self, csv_records):
        assert len(csv_records) == 5

    def test_all_records_have_correct_source(self, csv_records):
        for record in csv_records:
            assert record.source == "recruiter_csv"

    def test_all_records_have_full_name(self, csv_records):
        for record in csv_records:
            assert record.fields.get("full_name")

    def test_salman_row(self, csv_records):
        salman = csv_records[1]

        assert salman.fields["candidate_id"] == "C002"
        assert salman.fields["full_name"] == "MD Salman"
        assert salman.fields["email"] == "031mdsalman@gmail.com"

    def test_skills_present(self, csv_records):
        for record in csv_records:
            assert "skills" in record.fields


# ----------------------------------------------------------
# CSV Parser Edge Cases
# ----------------------------------------------------------

class TestCSVParserEdgeCases:

    def test_missing_csv_file(self):
        with pytest.raises(Exception):
            CSVParser().parse("sample_inputs/does_not_exist.csv")

    def test_empty_csv(self, tmp_path):

        empty = tmp_path / "empty.csv"

        empty.write_text(
            "candidate_id,full_name,email\n"
        )

        records = CSVParser().parse(empty)

        assert records == []

    def test_sparse_row(self, tmp_path):

        sparse = tmp_path / "sparse.csv"

        sparse.write_text(
            "candidate_id,full_name,email,skills\n"
            "C100,Jane Doe,jane@example.com,Python\n"
        )

        records = CSVParser().parse(sparse)

        assert len(records) == 1

        assert records[0].fields["full_name"] == "Jane Doe"

        assert "phone" not in records[0].fields

    def test_blank_rows_are_skipped(self, tmp_path):

        csv_file = tmp_path / "blank.csv"

        csv_file.write_text(
            "candidate_id,full_name,email\n"
            "C001,Alice,alice@test.com\n"
            ",,\n"
            "C002,Bob,bob@test.com\n"
        )

        records = CSVParser().parse(csv_file)

        assert len(records) == 2


# ----------------------------------------------------------
# CandidateTransformer.from_csv
# ----------------------------------------------------------

class TestCanonicalCandidateFromCSV:

    def test_candidate_name(self, csv_candidate):
        assert csv_candidate.full_name == "MD Salman"

    def test_email_list(self, csv_candidate):
        assert isinstance(csv_candidate.emails, list)
        assert csv_candidate.emails[0] == "031mdsalman@gmail.com"

    def test_phone_list(self, csv_candidate):
        assert isinstance(csv_candidate.phones, list)

    def test_location_structure(self, csv_candidate):

        location = csv_candidate.location

        assert isinstance(location, dict)

        assert location["city"] == "Hyderabad"
        assert location["region"] == "Telangana"
        assert location["country"] == "IN"

    def test_skill_structure(self, csv_candidate):

        for skill in csv_candidate.skills:

            assert isinstance(skill, dict)

            assert "name" in skill
            assert "confidence" in skill

            assert isinstance(skill["confidence"], float)

    def test_provenance(self, csv_candidate):

        sources = [
            item["source"]
            for item in csv_candidate.provenance
        ]

        assert "recruiter_csv" in sources

    def test_overall_confidence(self, csv_candidate):

        assert 0.0 <= csv_candidate.overall_confidence <= 1.0