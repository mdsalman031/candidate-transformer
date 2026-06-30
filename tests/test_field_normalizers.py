import pytest

from src.normalizers.field_normalizers import (
    normalize_phone_e164,
    normalize_email_value,
    normalize_skill_name,
    normalize_skill_canonical,
    normalize_date_yyyymm,
    normalize_location,
    apply_normalizer,
)


# ----------------------------------------------------------
# Phone Normalization
# ----------------------------------------------------------

class TestPhoneNormalization:

    def test_add_country_code(self):
        assert normalize_phone_e164("9876543210") == "+919876543210"

    def test_remove_spaces(self):
        assert normalize_phone_e164("+91 9032815863") == "+919032815863"

    def test_remove_dashes(self):
        assert normalize_phone_e164("+91-8790084974") == "+918790084974"

    def test_none_returns_none(self):
        assert normalize_phone_e164(None) is None

    def test_empty_returns_none(self):
        assert normalize_phone_e164("") is None

    def test_invalid_returns_none(self):
        assert normalize_phone_e164("abc") is None


# ----------------------------------------------------------
# Email Normalization
# ----------------------------------------------------------

class TestEmailNormalization:

    def test_lowercase(self):
        assert normalize_email_value("ABC@XYZ.COM") == "abc@xyz.com"

    def test_strip(self):
        assert normalize_email_value("  abc@xyz.com  ") == "abc@xyz.com"

    def test_none(self):
        assert normalize_email_value(None) is None

    def test_empty(self):
        assert normalize_email_value("") == ""


# ----------------------------------------------------------
# Skill Normalization
# ----------------------------------------------------------

class TestSkillNormalization:

    def test_single_alias(self):
        assert normalize_skill_name("reactjs") == "React"

    def test_node_alias(self):
        assert normalize_skill_name("nodejs") == "Node.js"

    def test_unknown_skill(self):
        assert normalize_skill_name("Python") == "Python"

    def test_none(self):
        assert normalize_skill_name(None) is None

    def test_list_canonicalization(self):
        skills = normalize_skill_canonical(
            ["reactjs", "React", "nodejs", "Python"]
        )

        assert skills == [
            "React",
            "Node.js",
            "Python",
        ]

    def test_empty_list(self):
        assert normalize_skill_canonical([]) == []


# ----------------------------------------------------------
# Date Normalization
# ----------------------------------------------------------

class TestDateNormalization:

    def test_year_string(self):
        assert normalize_date_yyyymm("2023") == "2023-01"

    def test_year_integer(self):
        assert normalize_date_yyyymm(2022) == "2022-01"

    def test_existing_date(self):
        assert normalize_date_yyyymm("2024-06") == "2024-06"

    def test_invalid(self):
        assert normalize_date_yyyymm("abcd") is None

    def test_none(self):
        assert normalize_date_yyyymm(None) is None


# ----------------------------------------------------------
# Location Normalization
# ----------------------------------------------------------

class TestLocationNormalization:

    def test_known_city(self):
        result = normalize_location("Hyderabad")

        assert result["city"] == "Hyderabad"
        assert result["region"] == "Telangana"
        assert result["country"] == "IN"

    def test_unknown_city(self):
        result = normalize_location("Springfield")

        assert result["city"] == "Springfield"
        assert result["region"] is None
        assert result["country"] is None

    def test_none(self):
        assert normalize_location(None) is None


# ----------------------------------------------------------
# Registry
# ----------------------------------------------------------

class TestApplyNormalizer:

    def test_registry_phone(self):
        assert (
            apply_normalizer("E164", "9876543210")
            == "+919876543210"
        )

    def test_registry_email(self):
        assert (
            apply_normalizer("email", "ABC@XYZ.COM")
            == "abc@xyz.com"
        )

    def test_registry_skill(self):
        assert (
            apply_normalizer("canonical", "reactjs")
            == "React"
        )

    def test_registry_date(self):
        assert (
            apply_normalizer("date_yyyymm", "2023")
            == "2023-01"
        )

    def test_registry_location(self):
        result = apply_normalizer(
            "location",
            "Hyderabad",
        )

        assert result["country"] == "IN"

    def test_unknown_registry(self):
        assert (
            apply_normalizer(
                "UNKNOWN",
                "test",
            )
            == "test"
        )