# Export Control Analyzer

This Python-based application analyzes contract and proposal documents for export control concerns and filters eligible staff based on citizenship. The tool supports analysis under:

- ITAR (International Traffic in Arms Regulations)
- 10 CFR 810 (Assistance to Foreign Atomic Energy Activities)
- EAR (Export Administration Regulations)
- Contractual restrictions (e.g., "U.S. Persons Only")

It is designed for use by compliance teams, legal counsel, and government contractors who need a repeatable method to screen documents and identify export control risks.

---

## Features

- Uploads PDF or TXT versions of contracts and proposals
- Identifies export control concerns from:
  - Contract language (e.g., "U.S. Persons Only")
  - Statutory and regulatory triggers in ITAR, EAR, and 10 CFR 810
- Automatically loads and filters a staff roster by citizenship and country of origin
- Generates downloadable compliance reports
- Allows follow-up questions via local LLM chat integration
- Presents analysis in a streamlined, dashboard-style layout

---

## How It Works

1. Upload a contract or proposal in PDF or TXT format.
2. The application checks for:
   - Contract-level restrictions (e.g., "must be U.S. citizen")
   - ITAR, 10 CFR 810, and EAR keyword triggers
3. A staff directory (CSV format) is scanned to determine which employees are eligible to work on the project based on the restrictions found.
4. A compliance summary and detailed analysis are generated.
5. Users can interact with the local LLM to clarify or explore flagged content.

---

## Use Cases

- Export compliance reviews prior to project kickoff
- Staff eligibility filtering for restricted projects
- Due diligence for government contractors
- Proposal and contract screening by legal or operations teams

---

## Technology Stack

- Python
- Streamlit
- Ollama (for local LLM interaction)
- PyPDF2 / PyMuPDF for document parsing
- Pandas for data filtering and analysis
- Regex and fuzzy matching for restriction detection

---

## Setup Instructions

1. Clone the repository:

   ```bash
   git clone https://github.com/YOUR_USERNAME/export-control-analyzer.git
   cd export-control-analyzer


2. Install the dependencies:

pip install -r requirements.txt


3. Start the Streamlit app:
streamlit run app.py

Note: You must have Ollama running locally and a support model (e.g., llama3) available for the chat functionality.


4. File Structure:
export-control-analyzer/
├── app.py
├── modules/
│   ├── export_control_checker.py
│   └── utils.py
├── regulations/
│   ├── ear.txt
│   ├── itar.txt
│   └── 10cfr810.txt
├── staff_directory/
│   └── staff.csv
├── README.md
└── requirements.txt


DISCLAIMER: This tool is for informational and research purposes only and is not a substitute for formal legal or regulatory review. The outputs from this program are not legal advice. Always consult a qualified compliance or legal professional for export control decisions.
