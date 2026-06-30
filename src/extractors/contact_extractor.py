import re

from src.extractors.base_extractor import BaseExtractor


class ContactExtractor(BaseExtractor):
    """
    Extracts:
        - Emails
        - Phone Numbers
        - Social / Coding Profile Links
    """

    EMAIL_PATTERN = re.compile(
        r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"
    )

    PHONE_PATTERN = re.compile(
        r"(?:\+91[\s-]?)?[6-9]\d{9}"
    )

    URL_PATTERNS = {
        "linkedin": re.compile(
            r"(https?://)?(www\.)?linkedin\.com/[^\s|•]+",
            re.IGNORECASE,
        ),
        "github": re.compile(
            r"(https?://)?(www\.)?github\.com/[^\s|•]+",
            re.IGNORECASE,
        ),
        "leetcode": re.compile(
            r"(https?://)?(www\.)?leetcode\.com/[^\s|•]+",
            re.IGNORECASE,
        ),
        "codeforces": re.compile(
            r"(https?://)?(www\.)?codeforces\.com/[^\s|•]+",
            re.IGNORECASE,
        ),
        "codechef": re.compile(
            r"(https?://)?(www\.)?codechef\.com/[^\s|•]+",
            re.IGNORECASE,
        ),
        "hackerrank": re.compile(
            r"(https?://)?(www\.)?hackerrank\.com/[^\s|•]+",
            re.IGNORECASE,
        ),
    }

    def extract(self, sections):

        header = "\n".join(sections.get("header", []))

        emails = self.extract_emails(header)
        phones = self.extract_phones(header)
        links = self.extract_links(header)

        email_conf = 1.0 if emails else 0.0
        phone_conf = 1.0 if phones else 0.0
        link_conf = 1.0 if links else 0.0

        return {
            "emails": self.success(
                value=emails,
                confidence=email_conf,
                provenance="header",
            ),

            "phones": self.success(
                value=phones,
                confidence=phone_conf,
                provenance="header",
            ),

            "links": self.success(
                value=links,
                confidence=link_conf,
                provenance="header",
            ),
        }

    # --------------------------------------------------

    def extract_emails(self, text):

        emails = self.EMAIL_PATTERN.findall(text)

        return sorted(
            {
                email.lower().strip()
                for email in emails
            }
        )

    # --------------------------------------------------

    def extract_phones(self, text):

        phones = self.PHONE_PATTERN.findall(text)

        cleaned = []

        for phone in phones:

            phone = re.sub(r"[^\d+]", "", phone)

            cleaned.append(phone)

        return sorted(set(cleaned))

    # --------------------------------------------------

    def extract_links(self, text):

        links = []

        for platform, pattern in self.URL_PATTERNS.items():

            for match in pattern.finditer(text):

                url = match.group(0).rstrip(".,;)")

                if not url.startswith("http"):
                    url = "https://" + url

                links.append(
                    {
                        "platform": platform,
                        "url": url,
                    }
                )

        return links