#!/usr/bin/env python3
"""
Fill E2B(R3) template_case.json using ONLY OpenAI, producing a new filled case file each run.

- Inputs:
  * combined_json_path: path to JSON with structure {"step1": {...}, "step2": {...}}
  * template_case.json and example_case.json are read from step3/reference/
- Logic:
  * Make a fresh copy of template_case.json to a new file (timestamped by default)
  * Use OpenAI to fill as many fields as possible using the combined (step1+step2) JSON
    with example_case.json as stylistic/structural reference
  * Instruct OpenAI: any REQUIRED field that cannot be filled MUST be set to "MANUAL".
    OPTIONAL fields must remain as "OPTIONAL" if not derivable.
  * No deterministic or post-processing passes are used; OpenAI performs the mapping and labeling.
- Output:
  * Save the OpenAI-filled case JSON to a new file (default: step3/output/filled_case_<timestamp>.json)

Usage:
  python -m step3.fill_from_steps --input path/to/combined.json \
    [--out step3/output/filled_case_YYYYmmddHHMMSS.json]
"""
import argparse
import json
import os
from datetime import datetime
from typing import Any, Dict

from dotenv import load_dotenv

# Optional OpenAI import
try:
    from openai import OpenAI
except Exception:
    OpenAI = None  # type: ignore

load_dotenv()

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
REFERENCE_DIR = os.path.join(THIS_DIR, "reference")
OUTPUT_DIR = os.path.join(THIS_DIR, "output")
DEFAULT_TEMPLATE_PATH = os.path.join(REFERENCE_DIR, "template_case.json")
DEFAULT_EXAMPLE_PATH = os.path.join(REFERENCE_DIR, "example_case.json")


def load_json(path: str) -> Any:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


essential_rules = (
    "You are an expert in ICH E2B(R3) case construction. Start from the provided template JSON. "
    "Fill fields ONLY using the provided Known Facts JSON as factual source. Use the Example case "
    "only as a stylistic and structural reference. Strict rules: "
    "1) Do not invent PII or facts not present in Known Facts. "
    "2) For any field marked REQUIRED in the template that you cannot confidently fill from Known Facts, set the field value to the literal string MANUAL. "
    "3) For any field marked OPTIONAL in the template that you cannot fill, keep the literal string OPTIONAL. "
    "4) Preserve the exact object/array structure of the template (same keys and shapes). "
    "5) Keep valid code systems and formats if you do fill them (e.g., dates as YYYYMMDD if available). "
    "6) Output ONLY a single JSON object (no code fences, no commentary)."
)


def openai_fill(template: Dict[str, Any], combined: Dict[str, Any], example: Dict[str, Any]) -> Dict[str, Any]:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or OpenAI is None:
        raise RuntimeError(
            "OPENAI_API_KEY not set or OpenAI SDK unavailable. Cannot perform OpenAI-only filling.")

    client = OpenAI(api_key=api_key)

    user_msg = (
        "Template (start from this and preserve structure):\n" + json.dumps(template, indent=2) +
        "\n\nKnown Facts (verified):\n" + json.dumps(combined, indent=2) +
        "\n\nExample case (for reference only; do not copy facts):\n" + json.dumps(example, indent=2) +
        "\n\nTask: Return the fully updated case JSON obeying all rules.\n"
    )

    resp = client.chat.completions.create(
        model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        messages=[
            {"role": "system", "content": essential_rules},
            {"role": "user", "content": user_msg},
        ],
        temperature=0,
        response_format={"type": "json_object"}
    )
    text = resp.choices[0].message.content
    return json.loads(text)


def main():
    parser = argparse.ArgumentParser(description="Fill E2B template via OpenAI only (no deterministic mapping)")
    parser.add_argument("--input", required=True, help="Path to combined step1+step2 JSON")
    parser.add_argument("--template", default=DEFAULT_TEMPLATE_PATH, help="Path to template_case.json")
    parser.add_argument("--example", default=DEFAULT_EXAMPLE_PATH, help="Path to example_case.json")
    parser.add_argument(
        "--out",
        default=None,
        help="Path to write filled case JSON. Default: step3/output/filled_case_<timestamp>.json"
    )
    args = parser.parse_args()

    combined = load_json(args.input)
    template = load_json(args.template)
    example = load_json(args.example)

    # Decide output path; create a fresh file name if not provided
    if args.out:
        out_path = args.out
    else:
        ts = datetime.now().strftime("%Y%m%d%H%M%S")
        out_path = os.path.join(OUTPUT_DIR, f"filled_case_{ts}.json")

    # Ensure directory exists and first copy the template to out_path (fresh file each run)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(template, f, indent=2, ensure_ascii=False)

    # Ask OpenAI to produce the filled JSON
    filled = openai_fill(template, combined, example)

    # Overwrite the new copy with the OpenAI-filled content
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(filled, f, indent=2, ensure_ascii=False)

    print(f"OpenAI-filled case JSON written to: {out_path}")


if __name__ == "__main__":
    main()
