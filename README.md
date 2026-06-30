# Multi-Source Candidate Data Transformer

Engineering Internship Assignment – Eightfold AI (Jul–Dec 2026)

---

## Overview

The pipeline extracts candidate information, normalizes key fields, merges records into a canonical profile, assigns confidence scores, tracks provenance, validates the output, supports configurable output projections, and includes a comprehensive automated pytest suite for validation.

Currently supported input sources:

- **Structured Source**
  - Recruiter CSV

- **Unstructured Source**
  - Resume (PDF)

The pipeline extracts candidate information, normalizes key fields, merges records into a canonical profile, assigns confidence scores, tracks provenance, validates the output, and supports configurable output projections.

---

## Project Structure

```text
candidate-transformer/

config/
    default.json
    custom.json

sample_inputs/

src/
    extractors/
    merger/
    models/
    normalizers/
    parsers/
    projector/
    transformer/
    validator/
    main.py

tests/

requirements.txt
README.md
.env.example
```

---

## Prerequisites

- Python 3.11+
- pip

Install dependencies:

```bash
pip install -r requirements.txt
```

---

## Environment Setup

The resume extractor uses **Groq** as an LLM fallback when deterministic extraction confidence falls below a predefined threshold.

### Step 1

Copy the example environment file.

Linux/macOS

```bash
cp .env.example .env
```

Windows PowerShell

```powershell
Copy-Item .env.example .env
```

Or simply duplicate `.env.example` and rename it to `.env`.

### Step 2

Replace the placeholder API key inside `.env`.

```env
GROQ_API_KEY=your_groq_api_key_here
```

A free API key can be obtained from:

https://console.groq.com/keys

---

## Running the Project

The repository already contains sample resumes and recruiter CSV data inside the `sample_inputs` directory.

### Default Projection

```powershell
python -m src.main `
  --resume "sample_inputs/Salman_Resume_Google (1).pdf" `
  --csv "sample_inputs/recruiter.csv" `
  --candidate 1 `
  --config "config/default.json"
```

### Custom Projection

```powershell
python -m src.main `
  --resume "sample_inputs/Salman_Resume_Google (1).pdf" `
  --csv "sample_inputs/recruiter.csv" `
  --candidate 1 `
  --config "config/custom.json"
```

The generated candidate profile is printed to the console.

---

## Running Tests

The project includes a comprehensive **pytest** test suite covering the major pipeline components.

Install pytest (if not already installed):

```bash
pip install pytest
```

Run all tests:

```bash
pytest
```

Run with verbose output:

```bash
pytest -v
```

Run an individual test module:

```bash
pytest tests/test_resume_extractor.py -v

pytest tests/test_csv_parser.py -v

pytest tests/test_merge_engine.py -v

pytest tests/test_projection.py -v

pytest tests/test_schema_validator.py -v

pytest tests/test_field_normalizers.py -v
```

---

## Runtime Configuration

Two sample runtime configurations are included.

| Configuration | Description |
|--------------|-------------|
| `config/default.json` | Outputs the complete canonical candidate profile |
| `config/custom.json` | Demonstrates configurable field selection and renaming |

---

## Sample Output

A sample projected candidate profile generated using the custom runtime configuration is included for reference.

```
output/
└── final_candidate.json
```

To generate the sample output yourself, run:

```powershell
python -m src.main `
  --resume "sample_inputs/Salman_Resume_Google (1).pdf" `
  --csv "sample_inputs/recruiter.csv" `
  --candidate 1 `
  --config "config/custom.json"
```

The generated JSON will follow the schema defined in `config/custom.json`.

Preview:

```json
{
  "candidate_name": "Md Salman",
  "primary_email": "031mdsalman@gmail.com",
  "phone": "+916304694529",
  "city": "Hyderabad",
  "skills": [
    "Java",
    "Python",
    "React",
    "FastAPI",
    "MongoDB",
    "JavaScript",
    "SQL",
    "Node.js",
    "Express.js",
    "MySQL",
    "Git",
    "GitHub",
    "Machine Learning",
    "RAG",
    "HTML",
    "CSS",
    "VS Code",
    "LaTeX"
  ],
  "overall_confidence": 0.78
}
```

The complete projected output, including field-level confidence scores and provenance metadata, is available in:

```
output/final_candidate.json
```

---

## Assignment Requirements Coverage

| Requirement | Status |
|-------------|--------|
| Recruiter CSV (Structured Source) | ✅ |
| Resume PDF (Unstructured Source) | ✅ |
| Resume Extraction | ✅ |
| Canonical Candidate Schema | ✅ |
| Merge Across Sources | ✅ |
| Conflict Resolution | ✅ |
| Confidence Scoring | ✅ |
| Provenance Tracking | ✅ |
| Runtime Configurable Output | ✅ |
| Schema Validation | ✅ |
| CLI Interface | ✅ |
| Deterministic Processing | ✅ |
| Graceful Handling of Missing Data | ✅ |
| Automated Test Suite | ✅ |

---

## Notes

Current implementation supports:

- Recruiter CSV (Structured Source)
- Resume PDF (Unstructured Source)

The architecture is modular and can be extended to additional source types such as ATS JSON, LinkedIn profiles, GitHub profiles, and recruiter notes without changing the core pipeline.

---

## Author

**MD Salman**

Eightfold AI Engineering Internship Assignment