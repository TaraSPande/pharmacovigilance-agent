#!/usr/bin/env python3
"""
drug_ae_rag.py

Given a drug name and an adverse event description, runs a PubMed retrieval
and uses the OpenAI API to return a confidence score (0-100) that the
drug and adverse event have a causal link.

Usage:
    python drug_ae_rag.py "aspirin" "gastrointestinal bleeding"

Environment variables required:
    OPENAI_API_KEY - your OpenAI API key
    PUBMED_EMAIL   - email to include with NCBI requests (NCBI policy)
"""

import os
import sys
import time
import json
import math
import re
import requests
from dotenv import load_dotenv
from typing import List, Dict, Tuple, Optional

# pip install openai
from openai import OpenAI

# Load API key from .env file
load_dotenv()

# ---------------------------
# Configuration
# ---------------------------
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
PUBMED_EMAIL = os.getenv("PUBMED_EMAIL", "none@example.com")
# default OpenAI model (user can change)
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")  # change if you prefer
# how many PubMed IDs to retrieve initially (esearch)
PUBMED_RETMX = int(os.getenv("PUBMED_RETMX", "20"))
# how many abstracts to pass to the model (we will trim if too long)
MAX_ABSTRACTS_TO_SEND = int(os.getenv("MAX_ABSTRACTS_TO_SEND", "6"))
# max characters of combined abstracts to include in the prompt
MAX_CONTEXT_CHARS = int(os.getenv("MAX_CONTEXT_CHARS", "7000"))

# NCBI endpoints
ESEARCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
EFETCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"

# Set API key for openai
if not OPENAI_API_KEY:
    print("ERROR: Please set OPENAI_API_KEY environment variable.")
    sys.exit(1)
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


# ---------------------------
# PubMed helper functions
# ---------------------------
def search_pubmed(query: str, retmax: int = 20) -> List[str]:
    """
    Return list of PMIDs matching query (sorted by relevance).
    """
    params = {
        "db": "pubmed",
        "term": query,
        "retmode": "json",
        "retmax": str(retmax),
        "sort": "relevance",
        "email": PUBMED_EMAIL,
    }

    r = requests.get(ESEARCH_URL, params=params, timeout=15)
    r.raise_for_status()
    j = r.json()
    idlist = j.get("esearchresult", {}).get("idlist", [])
    return idlist


def fetch_pubmed_abstracts(pmids: List[str]) -> Dict[str, Dict]:
    """
    Fetch titles, abstracts, years for given PMIDs using efetch (xml mode).
    Returns dict pmid -> {title, abstract, year}
    """
    if not pmids:
        return {}
    params = {
        "db": "pubmed",
        "retmode": "xml",
        "id": ",".join(pmids),
        "email": PUBMED_EMAIL,
    }
    r = requests.get(EFETCH_URL, params=params, timeout=20)
    r.raise_for_status()
    xml = r.text

    # Simple XML parsing without heavy deps
    # We'll parse multiple <PubmedArticle> blocks manually.
    results = {}
    # split by article
    blocks = xml.split("<PubmedArticle")
    for block in blocks[1:]:
        # PMID
        pmid = safe_between(block, "<PMID", "</PMID>")
        if pmid:
            pmid = strip_tags(pmid).strip()
        else:
            continue
        title = safe_between(block, "<ArticleTitle>", "</ArticleTitle>") or ""
        title = strip_tags(title).strip()
        # Abstract may be split into multiple <AbstractText>
        abstract = ""
        if "<AbstractText" in block:
            # collect all AbstractText occurrences
            parts = []
            idx = 0
            while True:

                start = block.find("<AbstractText", idx)
                if start == -1:
                    break
                start_tag_end = block.find(">", start)
                if start_tag_end == -1:
                    break
                end = block.find("</AbstractText>", start_tag_end)
                if end == -1:
                    break
                parts.append(strip_tags(block[start_tag_end+1:end].strip()))
                idx = end + 1
            abstract = " ".join(p for p in parts if p)
        # Date - try ArticleDate or PubDate
        pubdate = safe_between(block, "<PubDate>", "</PubDate>") or ""
        year = None
        if pubdate:
            # try to extract 4-digit year
            import re
            m = re.search(r"\b(19|20)\d{2}\b", pubdate)
            if m:
                year = m.group(0)
        # fallback: MedlineDate
        if not year:
            md = safe_between(block, "<MedlineDate>", "</MedlineDate>")
            if md:
                import re
                m = re.search(r"\b(19|20)\d{2}\b", md)
                if m:
                    year = m.group(0)
        # Save
        results[pmid] = {"pmid": pmid, "title": title, "abstract": abstract, "year": year}

    return results


def safe_between(text: str, start_token: str, end_token: str) -> Optional[str]:
    s = text.find(start_token)
    if s == -1:
        return None
    s2 = text.find(end_token, s + len(start_token))
    if s2 == -1:
        return None
    return text[s + len(start_token):s2]


def strip_tags(s: str) -> str:
    import re
    return re.sub(r"<[^>]+>", "", s)


# ---------------------------
# Prompt building and OpenAI call
# ---------------------------
def build_context_snippet(records: List[Dict], max_chars: int = 7000) -> Tuple[str, List[str]]:
    """
    Given ordered records (each has pmid,title,abstract,year), concatenate them
    into a prompt-safe context string. Returns (context_string, list_of_pmids_included).
    Truncates abstracts if needed; attempts to keep whole abstracts but will cut if long.
    """
    snippets = []
    pmids_included = []
    remaining = max_chars
    for rec in records:
        pmid = rec.get("pmid", "")
        title = rec.get("title", "")
        abstract = rec.get("abstract", "") or ""
        year = rec.get("year") or ""
        header = f"PMID: {pmid} | {title} ({year})\n"
        chunk = header
        # reserve some space for header
        max_for_abstract = max(50, remaining - len(chunk) - 200)  # leave some buffer
        if max_for_abstract <= 0:
            break
        if len(abstract) > max_for_abstract:
            abstract_trim = abstract[:max_for_abstract].rsplit(" ", 1)[0] + " [...]"
        else:
            abstract_trim = abstract
        chunk += abstract_trim.strip() + "\n\n"
        if len(chunk) > remaining:
            break
        snippets.append(chunk)
        pmids_included.append(pmid)
        remaining -= len(chunk)
    context = "\n".join(snippets).strip()
    return context, pmids_included


def ask_openai_for_confidence(drug: str, ae: str, context_text: str, pmids: List[str]) -> Dict:
    """
    Call OpenAI ChatCompletion with instructions to produce a strict JSON result.
    The model is instructed NOT to provide chain-of-thought and only output JSON.
    """
    system_msg = (
        "You are an expert clinical pharmacologist assisting with causal signal evaluation. "
        "You will be given a short evidence context (titles + abstracts). "
        "Do NOT provide chain-of-thought. Output ONLY a valid JSON object (no extra text) "
        "with these fields:\n"
        " - confidence: integer 0-100 (higher means stronger evidence of a causal link)\n"
        " - verdict: one of ['likely causal','possible','unlikely','insufficient evidence']\n"
        " - supporting_pmids: list of PMIDs from the provided context that support the verdict\n"
        " - summary: a concise reasoning summary, <= 200 characters\n"
        "Be conservative: if evidence is only case reports or ambiguous observational findings, lower confidence. "
        "If randomized trials/meta-analyses support the association, raise confidence.\n"
    )

    # Build the user prompt
    user_msg = (
        f"Drug: {drug}\nAdverse event (AE): {ae}\n\n"
        "Context: the following PubMed titles+abstracts are provided (most relevant first):\n\n"
        f"{context_text}\n\n"
        "Task: Based only on the information in the Context, assign a confidence 0-100 for whether the drug and AE show a *causal* link. "
        "Do NOT hallucinate studies outside the given PMIDs. Use only the supplied PMIDs as supporting evidence. "
        "Return a single JSON object exactly as specified above."
    )

    # Use ChatCompletion or chat API
    # We'll call the ChatCompletion endpoint. The exact model name can be configured.
    # print("Calling OpenAI to evaluate evidence...")

    # Use retries for robustness
    for attempt in range(3):
        try:
            resp = client.chat.completions.create(
                model=OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": system_msg},
                    {"role": "user", "content": user_msg},
                ],
                temperature=0.0,
                max_tokens=600,
                response_format={"type": "json_object"} 
            )
            text = resp.choices[0].message.content
            # Attempt to parse JSON only from the start to the end of the JSON object
            json_text = extract_first_json_object(text)
            parsed = json.loads(json_text)
            # Basic validation of fields
            if "confidence" in parsed:
                # sanitize
                c = parsed["confidence"]
                try:
                    parsed["confidence"] = int(round(float(c)))
                except Exception:
                    parsed["confidence"] = int(max(0, min(100, int(parsed["confidence"] if isinstance(parsed["confidence"], int) else 0))))
            return parsed
        except Exception as e:
            print(f"OpenAI call attempt {attempt+1} failed: {e}")
            time.sleep(1 + attempt * 2)
    raise RuntimeError("OpenAI requests failed after retries.")


def extract_first_json_object(text: str) -> str:
    """
    Extract first {...} JSON object from text. If none found, raise.
    """
    start = text.find("{")
    if start == -1:
        raise ValueError("No JSON object found in model output.")
    # naive bracket counting
    depth = 0
    for i in range(start, len(text)):
        ch = text[i]
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return text[start:i+1]
    raise ValueError("JSON object not closed in model output.")


# ---------------------------
# Main pipeline
# ---------------------------
def evaluate_drug_ae_causality(drug: str, ae: str) -> Dict:
    query = f'("{drug}"[Title/Abstract] OR {drug}[Substance Name] OR {drug}[MeSH]) AND ("{ae}"[Title/Abstract] OR "{ae}"[MeSH] OR "{ae}"[All Fields])'
    pmids = search_pubmed(query, retmax=PUBMED_RETMX)
    if not pmids:
        return {
            "confidence": 0,
            "verdict": "insufficient evidence",
            "supporting_pmids": [],
            "summary": "No PubMed results found for this drug+AE query."
        }
    # take top N pmids
    top_pmids = pmids[:PUBMED_RETMX]
    records = []
    # fetch in small batches to avoid giant requests
    batch_size = 10
    for i in range(0, len(top_pmids), batch_size):
        batch = top_pmids[i:i+batch_size]
        recs = fetch_pubmed_abstracts(batch)
        # keep same ordering as batch
        # print(type(batch[:1]))
        #print(recs.keys())
        #ids = [re.search(r'(?<=>).*$', k).group(0) for k in keys]
        #print(batch)
        for p in batch:
            # if p in recs:
            #     records.append(recs[p])
            #clean_p = re.sub(r"\D", "", p)
            for k in recs:
                clean_k = re.sub(r'^Version="\d+">', '', k)
                if clean_k == p:
                    records.append(recs[k])
                    break
        # polite delay for NCBI
        time.sleep(0.34)

    # sort records by order we got them (esearch sorted by relevance)
    # build context from top few abstracts
    context_records = records[:MAX_ABSTRACTS_TO_SEND]
    context_text, included_pmids = build_context_snippet(context_records, max_chars=MAX_CONTEXT_CHARS)
    if not context_text.strip():
        return {
            "confidence": 0,
            "verdict": "insufficient evidence",
            "supporting_pmids": [],
            "summary": "Found PubMed entries but no abstracts available."
        }

    result = ask_openai_for_confidence(drug, ae, context_text, included_pmids)
    # attach which PMIDs were actually included
    result.setdefault("supporting_pmids", result.get("supporting_pmids") or included_pmids)
    # sanitize numeric
    if "confidence" in result:
        result["confidence"] = max(0, min(100, int(result["confidence"])))
    return result


# ---------------------------
# CLI
# ---------------------------
def main():
    if len(sys.argv) < 3:
        print("Usage: python drug_ae_rag.py \"<drug name>\" \"<adverse event>\"")
        print("Example: python drug_ae_rag.py \"aspirin\" \"gastrointestinal bleeding\"")
        sys.exit(1)
    drug = sys.argv[1].strip()
    ae = sys.argv[2].strip()
    out = evaluate_drug_ae_causality(drug, ae)
    print("\n=== RAG Causal Confidence Result ===")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
