import streamlit as st
import os
import tempfile
import pandas as pd
from PyPDF2 import PdfReader
from docx import Document
import ollama

from modules.regulations_loader import load_regulations_text
from modules.export_control_checker import analyze_contract, extract_eligible_staff

st.set_page_config(page_title="Export Control Compliance Dashboard", layout="wide")

# 🔧 Optional styling via CSS
st.markdown("""
    <style>
    .main { background-color: #f9f9f9; }
    .block-container { padding-top: 1.5rem; padding-bottom: 2rem; }
    .markdown-text-container { font-size: 16px; }
    .stMarkdown h3 { margin-bottom: 0.3rem; }
    .stExpanderHeader { font-weight: bold; }
    </style>
""", unsafe_allow_html=True)

st.title("🛃 Export Control Compliance Dashboard")

uploaded_file = st.file_uploader("📤 Upload a contract or proposal (PDF, DOCX, or TXT)", type=["pdf", "txt", "docx"])

# Automatically load staff roster from directory
roster_dir = "staff_roster"
roster_path = os.path.join(roster_dir, "staff_roster.xlsx")
staff_df = pd.read_excel(roster_path) if os.path.exists(roster_path) else pd.DataFrame()

if uploaded_file:
    with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(uploaded_file.name)[1]) as tmp:
        tmp.write(uploaded_file.read())
        file_path = tmp.name

    if uploaded_file.name.endswith(".pdf"):
        reader = PdfReader(file_path)
        contract_text = "\n".join([page.extract_text() for page in reader.pages if page.extract_text()])
    elif uploaded_file.name.endswith(".docx"):
        doc = Document(file_path)
        contract_text = "\n".join([para.text for para in doc.paragraphs])
    else:
        with open(file_path, "r", encoding="utf-8") as f:
            contract_text = f.read()

    regulations = load_regulations_text("regulations")
    appendix_path = os.path.join("regulations", "appendix_a.txt")
    appendix_countries = open(appendix_path).read().splitlines() if os.path.exists(appendix_path) else []
    while len(appendix_countries) % 3 != 0:
        appendix_countries.append("")
    appendix_table = [appendix_countries[i:i+3] for i in range(0, len(appendix_countries), 3)]

    with st.status("🧪 Running export control checks...", expanded=False) as status:
        contract_summary_text, controlling_reg, restricted_countries = analyze_contract(contract_text, regulations)
        status.update(label="✅ Export control screening complete", state="complete")

    # 📊 Decision summary
    controlling_reg = str(controlling_reg) if controlling_reg else None
    decision = "Restricted" if controlling_reg else "Not Restricted"
    reason = f"Controlled by {controlling_reg}" if controlling_reg else "No export control restrictions identified."

    col1, col2 = st.columns([1, 4])
    with col1:
        st.metric("Decision", decision)
    with col2:
        if decision == "Restricted":
            st.success(str(reason))
        else:
            st.info(str(reason))

    # 📄 Full Detailed Summary (with collapsible Appendix A)
    st.subheader("📑 Detailed Export Control Analysis")
    if "[[TABLE_APPENDIX_A]]" in contract_summary_text:
        before, after = contract_summary_text.split("[[TABLE_APPENDIX_A]]", 1)
        st.markdown(before, unsafe_allow_html=True)
        with st.expander("🌍 Appendix A Countries (10 CFR 810 eligible nations)", expanded=False):
            st.table(pd.DataFrame(appendix_table, columns=["Country 1", "Country 2", "Country 3"]))
        st.markdown(after, unsafe_allow_html=True)
    else:
        st.markdown(contract_summary_text, unsafe_allow_html=True)

    # 👥 Staff Filtering + Download
    if not staff_df.empty and decision == "Restricted":
        eligible_staff = extract_eligible_staff(staff_df, restricted_countries, appendix_countries)

        if not eligible_staff.empty:
            import io

            output = io.StringIO()
            eligible_staff.to_csv(output, index=False)
            csv_data = output.getvalue().encode('utf-8')  # Ensure proper encoding
            output.close()

            st.subheader("👥 Eligible Staff")
            st.download_button(
                label="⬇️ Download CSV of Eligible Staff",
                data=csv_data,
                file_name="eligible_staff.csv",
                mime="text/csv"
            )
        else:
            st.info("No eligible staff found for this project based on export control restrictions.")

    # 📌 Sidebar Summary
    with st.sidebar:
        st.subheader("📋 Compliance Summary")
        st.write(f"**Controlling Regulation:** {controlling_reg or 'None'}")
        if restricted_countries:
            st.write("**Restricted Countries:**")
            for c in restricted_countries:
                st.write(f"- {c}")
        else:
            st.write("No country-specific restrictions.")

    # 💬 Chatbot Q&A
    st.subheader("💬 Ask About the Contract")
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    user_question = st.text_input("Ask a question about the export control analysis")

    if user_question:
        context = f"""
Contract Text (truncated):
{contract_text[:1000]}

Compliance Summary:
{contract_summary_text}

Controlling Regulation: {controlling_reg}
"""
        full_prompt = f"""You are an export compliance advisor. Clearly answer the user's question based on this context:\n\n{context}\n\nQuestion: {user_question}"""

        response = ollama.chat(
            model="llama3",
            messages=[
                {"role": "system", "content": "You specialize in interpreting export control and compliance requirements."},
                {"role": "user", "content": full_prompt}
            ]
        )
        answer = response["message"]["content"]
        st.session_state.chat_history.append((user_question, answer))

    for q, a in st.session_state.chat_history:
        st.markdown(f"**You:** {q}")
        st.markdown(f"**Assistant:** {a}")
