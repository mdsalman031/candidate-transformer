import re


class SectionSplitter:
    """
    Splits a resume into logical sections.
    """

    SECTION_ALIASES = {
        "summary": [
            "summary",
            "professional summary",
            "profile",
            "objective",
            "about me"
        ],

        "education": [
            "education",
            "academic background",
            "academic qualification",
            "qualifications"
        ],

        "experience": [
            "experience",
            "work experience",
            "professional experience",
            "employment",
            "internship",
            "internships"
        ],

        "projects": [
            "projects",
            "academic projects",
            "personal projects"
        ],

        "skills": [
            "skills",
            "technical skills",
            "technical expertise",
            "technologies"
        ],

        "certifications": [
            "certifications",
            "certificates"
        ],

        "achievements": [
            "achievements",
            "awards",
            "honors"
        ],

        "positions": [
            "positions of responsibility",
            "leadership",
            "responsibility"
        ],

        "coursework": [
            "relevant coursework",
            "course work",
            "coursework"
        ],

        "activities": [
            "activities",
            "extra curricular",
            "extracurricular",
            "volunteer",
            "leadership experience"
        ],

        "publications": [
            "publications",
            "research",
            "papers"
        ]
    }

    def split(self, text: str) -> dict:

        sections = {"header": []}

        current = "header"

        for line in text.splitlines():

            line = line.strip()

            if not line:
                continue

            normalized = re.sub(r"\s+", " ", line.lower())

            found = False

            for section, aliases in self.SECTION_ALIASES.items():

                if normalized in aliases:

                    current = section

                    sections.setdefault(current, [])

                    found = True

                    break

            if not found:

                sections.setdefault(current, []).append(line)

        return sections