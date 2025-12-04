from openai import OpenAI
import os

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def extract_information(note: str) -> str:
    prompt = f"""
    You are a Pharmacovigilance Safety Agent. Your goal is to parse raw clinical text into structured JSON.
    
    EXTRACT THE FOLLOWING FIELDS:
    1. Identifiable Patient (Look for Subject IDs, Initials, or Patient Numbers. Do NOT use names if an ID is present.)
    2. Identifiable Reporter (The primary source/physician reporting the event)
    3. Suspect Drug (Attempt to map the raw text to standard WhoDrug notation if possible, otherwise use the trade name)
    4. Adverse Effect/Event (Extract the reaction and map it to the closest MedDRA Preferred Term (PT) notation)
    5. Date of Effect (The date the reaction happened, NOT the date the email was sent)
    6. Date Drug Originally Taken (Start date of the medication)

    VALIDATION LOGIC:
    - A report is ONLY valid if ALL 6 fields above can be found or inferred from the text.
    - If any field is "Unknown" or missing, set "is_valid_report" to false.

    INPUT TEXT:
    {note}

    OUTPUT FORMAT (JSON ONLY):
    {{
        "is_valid_report": boolean,
        "missing_information": [list of missing fields, if any],
        "extraction": {{
            "patient_id": "string",
            "reporter": "string",
            "suspect_drug": {{
                "raw_text": "string",
                "whodrug_notation": "string"
            }},
            "adverse_events": [
                {{
                    "raw_text": "string",
                    "meddra_term": "string"
                }}
            ],
            "dates": {{
                "drug_start_date": "YYYY-MM-DD",
                "event_onset_date": "YYYY-MM-DD"
            }}
        }}
    }}
    """

    response = client.chat.completions.create(
        model="gpt-4o-mini",  
        messages=[
            {"role": "system", "content": "You are an expert PV scientist extracting safety data."},
            {"role": "user", "content": prompt}
        ],
        temperature=0, 
        response_format={"type": "json_object"} 
    )

    return response.choices[0].message.content