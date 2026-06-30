import json
import os

from dotenv import load_dotenv

from src.models.llm_schemas import ResumeFallbackSchema
from src.normalizers.field_normalizers import normalize_date_yyyymm

load_dotenv()


class LLMFallback:
    """
    Optional LLM-based fallback extractor for weak resume sections
    (education / experience / projects scoring below the resume
    extractor's confidence threshold).

    Robustness contract: this class must never raise just because an
    API key or the groq package isn't available. If the LLM can't be
    used, extract() simply returns None and the caller keeps the
    deterministic, lower-confidence values it already had -- an
    honestly-lower-confidence value beats a crashed pipeline.
    """

    MODEL = "llama-3.3-70b-versatile"

    def __init__(self):

        self.client = None

        api_key = os.getenv("GROQ_API_KEY")

        if not api_key:

            print(
                "[LLM FALLBACK] GROQ_API_KEY not set; LLM fallback is "
                "disabled for this run. Weak sections will keep their "
                "deterministic (lower-confidence) values instead."
            )

            return

        try:

            from groq import Groq

            self.client = Groq(api_key=api_key)

        except Exception as exc:

            print(
                f"[LLM FALLBACK] Could not initialize the Groq client "
                f"({exc}); LLM fallback is disabled for this run."
            )

            self.client = None

    # ----------------------------------------------------------

    def extract(self, weak_sections: dict) -> ResumeFallbackSchema | None:

        if not weak_sections:
            return None

        if self.client is None:
            return None

        prompt = self.build_prompt(weak_sections)

        try:

            response = self.client.chat.completions.create(

                model=self.MODEL,

                temperature=0,

                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are an expert resume parser. "
                            "Your ONLY job is to return valid JSON."
                        ),
                    },
                    {
                        "role": "user",
                        "content": prompt,
                    },
                ],
            )

            content = response.choices[0].message.content.strip()

            # Sometimes models wrap JSON in markdown
            if content.startswith("```"):

                content = (
                    content.replace("```json", "")
                    .replace("```", "")
                    .strip()
                )

            parsed = json.loads(content)

            schema = ResumeFallbackSchema.model_validate(parsed)

            return self.normalize_dates(schema)

        except Exception as e:

            print("\n========== LLM ERROR ==========")
            print(e)
            print("================================\n")

            return None

    # ----------------------------------------------------------

    @staticmethod
    def normalize_dates(schema: ResumeFallbackSchema) -> ResumeFallbackSchema:
        """
        The LLM returns start_year/end_year as plain integer years
        (per the prompt's JSON schema). Convert those to the
        canonical "YYYY-MM" format here, in one place, so callers
        downstream never have to know the difference between a
        deterministically-extracted date and an LLM-extracted one.
        """

        for item in schema.education:

            item.start_year = normalize_date_yyyymm(item.start_year)
            item.end_year = normalize_date_yyyymm(item.end_year)

        for item in schema.experience:

            item.start_year = normalize_date_yyyymm(item.start_year)
            item.end_year = normalize_date_yyyymm(item.end_year)

        return schema

    # ----------------------------------------------------------

    def build_prompt(self, weak_sections: dict) -> str:

        schema = """
Return ONLY valid JSON.

Never return markdown.

Never explain anything.

Never return text before or after the JSON.

Never invent information.

Never add extra keys.

Missing values MUST be null.

Missing sections MUST be [].

The JSON MUST EXACTLY follow this schema.

{
  "education": [
    {
      "degree": string | null,
      "institution": string | null,
      "start_year": integer | null,
      "end_year": integer | null,
      "cgpa": number | null
    }
  ],

  "experience": [
    {
      "job_title": string | null,
      "company": string | null,
      "start_year": integer | null,
      "end_year": integer | null,
      "description": string | null
    }
  ],

  "projects": [
    {
      "name": string | null,
      "description": string | null,
      "technologies": [
        string
      ]
    }
  ]
}

Rules:

1. technologies MUST be an array.

2. description MUST be a single string.

3. start_year MUST be an integer.

4. end_year MUST be an integer.

5. cgpa MUST be a decimal number.

6. If a section is absent, return [].

7. Do not output repository, github, links,
   responsibilities, location, title, field,
   duration, period, achievements or any
   keys other than the schema.

"""

        prompt = schema + "\n\n"

        for section, text in weak_sections.items():

            prompt += f"""
==============================
{section.upper()}
==============================

{text}

"""

        return prompt
