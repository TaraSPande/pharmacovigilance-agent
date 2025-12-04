from flask import Flask, request, jsonify, render_template, Response
from step1 import bp as step1_bp
import json
import re
import fitz  # PyMuPDF for PDF text extraction
from dotenv import load_dotenv
import logging
import os
import subprocess
from datetime import datetime
from flask import send_from_directory

# Load API key from .env file
load_dotenv()

from step1.extract import extract_information
# Step 2 RAG evaluator
from step2.drug_ae_rag import evaluate_drug_ae_causality

# Set up logging configuration
logging.basicConfig(
    level=logging.DEBUG, 
    format='%(asctime)s - %(levelname)s - %(message)s',
    filename='app.log',  # Log to a file
    filemode='w'          # Overwrite the log file each time; use 'a' for append mode
    )
logger = logging.getLogger(__name__)

app = Flask(__name__)#, template_folder="step1/templates")
app.register_blueprint(step1_bp, url_prefix='/step1')

# Launch front end
@app.route("/")
def index() -> str:
    logger.info("Rendering the front-end index page.")
    return render_template("index.html")

# Upon pressing "Extract", return formatted JSON to front end
@app.route("/extract", methods=["POST"]) 
def extract() -> Response:
    logger.info("Received request to extract information.")

    # Parse input: PDF or raw text
    if "file" in request.files:
        file = request.files["file"]
        if file.filename.endswith(".pdf"):
            logger.info(f"Extracting text from PDF file: {file.filename}")
            doc = fitz.open(stream=file.read(), filetype="pdf")
            note = "\n".join([page.get_text() for page in doc])
        else:
            logger.error(f"Unsupported file format: {file.filename}")
            return jsonify({"error": "Unsupported file format"}), 400
    else:
        req_json = request.get_json()
        if not req_json or "text" not in req_json:
            logger.error("Invalid input: No 'text' field in request body.")
            return jsonify({"error": "Invalid input. Expecting plain text in request body."}), 400
        note = req_json["text"]

    # Step 1: Extract & clean OpenAI output
    logger.debug("Starting extraction process (step1).")
    extracted_text = extract_information(note)
    cleaned_text = re.sub(r"```json\n|\n```", "", extracted_text)

    try:
        step1_data = json.loads(cleaned_text)
    except json.JSONDecodeError:
        logger.error("Failed to parse extracted data (step1).")
        return jsonify({"error": "Failed to parse extracted data."}), 500

    logger.info("Extraction (step1) completed successfully.")

    # Step 2: Run drug+AE RAG for each adverse event using suspect drug raw_text
    step2_output = {"drug": None, "results": []}
    try:
        extraction = step1_data.get("extraction", {}) if isinstance(step1_data, dict) else {}
        suspect_drug_raw = None
        sd = extraction.get("suspect_drug") if isinstance(extraction.get("suspect_drug"), dict) else {}
        if isinstance(sd, dict):
            suspect_drug_raw = sd.get("raw_text")
        # Some model variants might return string directly
        if not suspect_drug_raw and isinstance(extraction.get("suspect_drug"), str):
            suspect_drug_raw = extraction.get("suspect_drug")
        step2_output["drug"] = suspect_drug_raw

        adverse_events = extraction.get("adverse_events") or []
        # Normalize to list of dicts with raw_text
        normalized_aes = []
        if isinstance(adverse_events, list):
            for ae in adverse_events:
                if isinstance(ae, dict) and "raw_text" in ae:
                    normalized_aes.append(ae["raw_text"])
                elif isinstance(ae, str):
                    normalized_aes.append(ae)
        elif isinstance(adverse_events, dict) and "raw_text" in adverse_events:
            normalized_aes.append(adverse_events["raw_text"])

        if suspect_drug_raw and normalized_aes:
            for ae_raw in normalized_aes:
                if not ae_raw:
                    continue
                try:
                    rag_result = evaluate_drug_ae_causality(suspect_drug_raw, ae_raw)
                    logger.debug(f'"Searching PubMed for: "{suspect_drug_raw}"[Title/Abstract/Substance Name/MeSH]) AND ("{ae_raw}"[Title/Abstract/MeSH/All Fields])"')
                except Exception as e:
                    logger.exception(f"Step2 RAG evaluation failed for AE '{ae_raw}'")
                    rag_result = {"error": f"RAG evaluation failed: {str(e)}"}
                step2_output["results"].append({
                    "ae_raw_text": ae_raw,
                    "rag": rag_result
                })
        else:
            if not suspect_drug_raw:
                logger.warning("Step2 skipped: suspect_drug.raw_text missing from step1 output.")
            if not normalized_aes:
                logger.warning("Step2 skipped: adverse_events.raw_text missing from step1 output.")
    except Exception:
        logger.exception("Unexpected error during step2 processing.")

    combined = {"report": step1_data, "causality": step2_output}

    # Step 3: Persist combined and generate filled case JSON via OpenAI-only mapper, then FAERS XML
    try:
        ts = datetime.now().strftime("%Y%m%d%H%M%S")
        reference_dir = os.path.join("step3", "reference")
        output_dir = os.path.join("step3", "output")
        os.makedirs(reference_dir, exist_ok=True)
        os.makedirs(output_dir, exist_ok=True)

        combined_path = os.path.join(output_dir, f"raw_extraction_{ts}.json")
        with open(combined_path, "w", encoding="utf-8") as f:
            json.dump(combined, f, indent=2, ensure_ascii=False)

        filled_case_filename = f"filled_case_{ts}.json"
        filled_case_path = os.path.join(output_dir, filled_case_filename)

        # Call OpenAI-only filler
        cmd_fill = [
            "python", "-m", "step3.fill_from_steps",
            "--input", combined_path,
            "--out", filled_case_path
        ]
        logger.info(f"Running: {' '.join(cmd_fill)}")
        fill_res = subprocess.run(cmd_fill, capture_output=True, text=True)
        if fill_res.returncode != 0:
            logger.error(f"fill_from_steps failed: {fill_res.stderr}")
            return jsonify({"error": "Failed to fill case JSON", "details": fill_res.stderr}), 500

        faers_filename = f"E2BR3_{ts}.xml"
        faers_path = os.path.join(output_dir, faers_filename)
        # Use construct_e2br3.py with arguments
        cmd_xml = [
            "python", os.path.join("step3", "construct_e2br3.py"),
            "--batch", os.path.join("step3", "reference", "batch_config.json"),
            "--case", filled_case_path,
            "--out", faers_path
        ]
        logger.info(f"Running: {' '.join(cmd_xml)}")
        xml_res = subprocess.run(cmd_xml, capture_output=True, text=True)
        if xml_res.returncode != 0:
            logger.error(f"construct_e2br3 failed: {xml_res.stderr}")
            return jsonify({"error": "Failed to construct E2BR3 XML", "details": xml_res.stderr}), 500

        response_payload = {
            "summary": combined,
            "downloads": {
                "faers_template_filename": filled_case_filename,
                "e2br3_xml_filename": faers_filename
            }
        }
        return jsonify(response_payload)
    except Exception as e:
        logger.exception("Pipeline step3 failed")
        return jsonify({"error": str(e)}), 500

# Download endpoints
@app.route('/download/case/<path:filename>')
def download_case(filename):
    return send_from_directory(os.path.join('step3', 'output'), filename, as_attachment=True)

@app.route('/download/faers/<path:filename>')
def download_faers(filename):
    return send_from_directory(os.path.join('step3', 'output'), filename, as_attachment=True)

if __name__ == "__main__":
    logger.info("Starting Flask app.")
    app.run(debug=True)
