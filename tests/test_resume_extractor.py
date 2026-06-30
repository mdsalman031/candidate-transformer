from pathlib import Path
from pprint import pprint
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))
from src.parsers.resume_parser import ResumeParser
from src.extractors.resume_extractor import ResumeExtractor


def main():

    parser = ResumeParser()
    extractor = ResumeExtractor()

    sample_dir = Path("sample_inputs")

    for resume in sorted(sample_dir.glob("*.pdf")):

        print("\n")
        print("=" * 100)
        print(resume.name)
        print("=" * 100)

        raw_text = parser.parse(resume)

        candidate = extractor.extract(raw_text)

        pprint(candidate.model_dump())


if __name__ == "__main__":
    main()