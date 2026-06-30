import json
import os

from dotenv import load_dotenv
from groq import Groq

from src.models.llm_schemas import ResumeFallbackSchema

load_dotenv()


class LLMFallback:

    def __init__(self):

        api_key = os.getenv("GROQ_API_KEY")

        if not api_key:
            raise ValueError("GROQ_API_KEY not found in .env")

        self.client = Groq(api_key=api_key)

        # Recommended model for structured extraction
        self.model = "llama-3.3-70b-versatile"

    # ----------------------------------------------------------

    def extract(self, weak_sections: dict) -> ResumeFallbackSchema | None:

        if not weak_sections:
            return None

        prompt = self.build_prompt(weak_sections)

        try:

            response = self.client.chat.completions.create(

                model=self.model,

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

            return ResumeFallbackSchema.model_validate(parsed)

        except Exception as e:

            print("\n========== LLM ERROR ==========")
            print(e)
            print("================================\n")

            return None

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