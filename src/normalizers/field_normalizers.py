import re


def normalize_email_value(email):
    """
    Lowercases and trims a single email string.
    """

    if not email:
        return email

    return email.strip().lower()


def normalize_phone_e164(phone, default_country_code="91"):
    """
    Normalizes a single phone number string to E.164 format
    (e.g. "+919876543210").

    ASSUMPTION: when a 10-digit number has no explicit country code,
    we default to India (+91) since the sample data is India-based.
    In a production system the country code should come from a
    per-record signal (e.g. candidate location) rather than a
    hardcoded constant. This is called out as a known limitation.
    """

    if not phone:
        return None

    digits = re.sub(r"\D", "", str(phone))

    if not digits:
        return None

    if len(digits) == 10:
        digits = default_country_code + digits
    elif not digits.startswith(default_country_code):
        digits = default_country_code + digits

    return "+" + digits


SKILL_ALIASES = {
    "reactjs": "React",
    "react.js": "React",
    "node": "Node.js",
    "nodejs": "Node.js",
    "express": "Express.js",
    "js": "JavaScript",
    "ts": "TypeScript",
    "mongo": "MongoDB",
    "postgres": "PostgreSQL",
}


def normalize_skill_name(name, aliases=None):
    """
    Maps a single raw skill string to its canonical name using an
    alias table. Unknown skills are returned trimmed but otherwise
    unchanged (never invented).
    """

    if not name:
        return name

    aliases = aliases if aliases is not None else SKILL_ALIASES

    key = name.strip().lower()

    return aliases.get(key, name.strip())


def normalize_skill_canonical(value):
    """
    Applies canonical skill-name normalization. Accepts either a
    single string or a list of strings (the projector hands this a
    list when projecting "skills[].name"), and deduplicates
    case-insensitively while preserving order.
    """

    if value is None:
        return value

    if isinstance(value, list):

        seen = set()
        result = []

        for item in value:

            canon = normalize_skill_name(item)

            if canon is None:
                continue

            key = canon.lower()

            if key in seen:
                continue

            seen.add(key)
            result.append(canon)

        return result

    return normalize_skill_name(value)


KNOWN_CITY_REGIONS = {
    "hyderabad": "Telangana",
    "telangana": "Telangana",
    "bangalore": "Karnataka",
    "bengaluru": "Karnataka",
    "chennai": "Tamil Nadu",
    "mumbai": "Maharashtra",
    "pune": "Maharashtra",
    "delhi": "Delhi",
    "kolkata": "West Bengal",
}


def normalize_location(value, default_country="IN"):
    """
    Normalizes a location into the canonical {city, region, country}
    shape (country as ISO-3166 alpha-2).

    ASSUMPTION: the city/region lookup table currently only covers
    India, matching the sample data. A city outside this table is
    still stored (so we never drop real information), but region and
    country are left null rather than guessed -- an honest gap is
    safer than a wrong value silently polluting the record.
    """

    if value is None or value == "":
        return None

    if isinstance(value, dict):
        return {
            "city": value.get("city"),
            "region": value.get("region"),
            "country": value.get("country"),
        }

    city = str(value).strip()

    key = city.lower()

    known = key in KNOWN_CITY_REGIONS

    return {
        "city": city.title(),
        "region": KNOWN_CITY_REGIONS.get(key),
        "country": default_country if known else None,
    }


def normalize_date_yyyymm(value):
    """
    Normalizes a year (int/str) or year-month value to "YYYY-MM".
    If only a year is available, defaults the month to "01" since we
    have no finer-grained signal — this is an honest approximation,
    not an invented date.
    """

    if value is None or value == "":
        return None

    text = str(value).strip()

    # Already "YYYY-MM"
    match = re.match(r"^(19|20)\d{2}-(0[1-9]|1[0-2])$", text)
    if match:
        return text

    # Just a year, e.g. "2023"
    match = re.match(r"^(19|20)\d{2}$", text)
    if match:
        return f"{text}-01"

    return None


# Registry of normalizers addressable by name from the runtime config's
# per-field "normalize" key. Unknown names are a deliberate no-op (see
# apply_normalizer below) so a typo in config can never crash a run.
FIELD_NORMALIZERS = {
    "E164": normalize_phone_e164,
    "email": normalize_email_value,
    "canonical": normalize_skill_canonical,
    "date_yyyymm": normalize_date_yyyymm,
    "location": normalize_location,
}


def apply_normalizer(name, value):
    """
    Looks up a normalizer by config name and applies it to value.
    If the name isn't recognized, the value is passed through
    unchanged rather than raising — a misconfigured "normalize" key
    should degrade gracefully, not crash the run.
    """

    func = FIELD_NORMALIZERS.get(name)

    if func is None:
        return value

    return func(value)
