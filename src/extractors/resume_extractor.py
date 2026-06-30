from src.models.extracted_candidate import ExtractedCandidate

from src.extractors.section_splitter import SectionSplitter
from src.extractors.personal_info_extractor import PersonalInfoExtractor
from src.extractors.contact_extractor import ContactExtractor
from src.extractors.skills_extractor import SkillsExtractor
from src.extractors.education_extractor import EducationExtractor
from src.extractors.experience_extractor import ExperienceExtractor
from src.extractors.projects_extractor import ProjectsExtractor
from src.extractors.years_experience import YearsExperienceExtractor
from src.extractors.llm_fallback import LLMFallback


class ResumeExtractor:
    """
    Orchestrates the complete resume extraction pipeline.
    """

    CONFIDENCE_THRESHOLD = 0.85

    def __init__(self):

        self.section_splitter = SectionSplitter()

        self.personal = PersonalInfoExtractor()
        self.contact = ContactExtractor()
        self.skills = SkillsExtractor()

        self.education = EducationExtractor()
        self.experience = ExperienceExtractor()
        self.projects = ProjectsExtractor()

        self.years = YearsExperienceExtractor()

        self.llm = LLMFallback()

    # ------------------------------------------------------------------

    def extract(self, raw_text: str) -> ExtractedCandidate:

        # --------------------------------------------------------------
        # Split Resume
        # --------------------------------------------------------------

        sections = self.section_splitter.split(raw_text)

        # --------------------------------------------------------------
        # Deterministic Extraction
        # --------------------------------------------------------------

        personal = self.personal.extract(sections)

        contact = self.contact.extract(sections)

        skills = self.skills.extract(sections)

        education = self.education.extract(sections)

        experience = self.experience.extract(sections)

        projects = self.projects.extract(sections)

        years = self.years.extract(experience.value)

        # --------------------------------------------------------------
        # Collect weak sections
        # --------------------------------------------------------------

        weak_sections = {}

        if education.confidence < self.CONFIDENCE_THRESHOLD:

            text = "\n".join(sections.get("education", []))

            if text.strip():
                weak_sections["education"] = text

        if experience.confidence < self.CONFIDENCE_THRESHOLD:

            text = "\n".join(sections.get("experience", []))

            if text.strip():
                weak_sections["experience"] = text

        if projects.confidence < self.CONFIDENCE_THRESHOLD:

            text = "\n".join(sections.get("projects", []))

            if text.strip():
                weak_sections["projects"] = text

        # --------------------------------------------------------------
        # Single Gemini Call
        # --------------------------------------------------------------

        if weak_sections:

            try:

                llm_output = self.llm.extract(weak_sections)

                if llm_output:

                    if "education" in weak_sections:

                        education = education.model_copy(
                            update={
                                "value": [
                                    item.model_dump()
                                    for item in llm_output.education
                                ],
                                "confidence": 0.95,
                                "provenance": "llm",
                                "used_llm": True,
                            }
                        )

                    if "experience" in weak_sections:

                        experience = experience.model_copy(
                            update={
                                "value": [
                                    item.model_dump()
                                    for item in llm_output.experience
                                ],
                                "confidence": 0.95,
                                "provenance": "llm",
                                "used_llm": True,
                            }
                        )

                        # Recalculate years after LLM correction
                        years = self.years.extract(experience.value)

                    if "projects" in weak_sections:

                        projects = projects.model_copy(
                            update={
                                "value": [
                                    item.model_dump()
                                    for item in llm_output.projects
                                ],
                                "confidence": 0.95,
                                "provenance": "llm",
                                "used_llm": True,
                            }
                        )

            except Exception as e:

                print(f"[LLM FALLBACK ERROR] {e}")

        # --------------------------------------------------------------
        # Final Candidate Object
        # --------------------------------------------------------------

        return ExtractedCandidate(

            full_name=personal["full_name"],

            location=personal["location"],

            headline=personal["headline"],

            emails=contact["emails"],

            phones=contact["phones"],

            links=contact["links"],

            skills=skills,

            education=education,

            experience=experience,

            projects=projects,

            years_experience=years,
        )