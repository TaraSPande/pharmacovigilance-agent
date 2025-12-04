# Pharmacoviligence Agent for Pharma Companies

### 1. Get Reports
- Input: Scrape incoming emails/fax/pdfs/call transcripts (raw string txt)
  - Agent 1: Parse the following:
    1. Identifiable Patient
    2. Identificable Reporter (source)
    3. Suspect Drug (WhoDrug Notation)
    4. Adverse Effect/Event (MedDRA notation)
    5. Date of effect (not date of report) + when drug originally taken
       - If something is missing, entire report is not valid
- Output: JSON

### 2. Determine Causality Between Drug and AE
- Input: output of step 1
  1. Determine causality of drug in producing reported effect using PubMed scraping as scientific reference
     - Agent 2A: Parses PubMed
     - Agent 2B: Determine causality confidence score (0 - 100)

### 3. Send to FDA FAERS and other governing bodies
- Agent 3:
  - Output: E2B(R3) XML sent every 1-2 weeks for serious cases

### Fancy Diagram of our Agentic System
```
Agent 1 -> Agent 2A -> Agent 2B -> Agent 3
```

# Instructions

### Installation
1) Download code locally
2) Setup Virtual Environment
```
conda create -n pv-agent python=3.12
```
3) Activate Virtual Environment
```
conda activate pv-agent
```
4) Install required packages (in repo root)
```
pip install -r requirements.txt
```
5) Add .env file for OpenAIKey and PubMed Email
```
OPENAI_API_KEY=""
PUBMED_EMAIL=""
```
6) Deactivate Virtual Environment
```
conda deactivate
```

### Running Flask Server (local)

1) Activate Virtual Environment
```
conda activate pv-agent
```
2) Run server (in repo root)
```
flask run
```
3) Load server in browser
```
http://127.0.0.1:5000
```
4) CTRL+C to quit
5) Deactivate Virtual Environment
```
conda deactivate
```