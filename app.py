# app.py
import streamlit as st
from rag_pipeline import (
    load_documents,
    create_vector_store,
    load_vector_store,
    rebuild_vector_store,
    create_rag_chain,
    get_answer,
    SUPPORTED_LANGUAGES,
    LANGUAGE_OPTIONS,
)

# ---------------------------------------------------
# PAGE CONFIG
# ---------------------------------------------------
st.set_page_config(
    page_title="Government Scheme Advisor",
    page_icon="🏛️",
    layout="wide",
)

# ---------------------------------------------------
# CUSTOM CSS
# ---------------------------------------------------
st.markdown("""
<style>
/* Main background */
.stApp {
    background: linear-gradient(135deg,#0f172a,#111827);
    color: white;
}

/* Hero section */
.hero {
    background: linear-gradient(135deg,#1e3a8a,#2563eb);
    padding: 28px;
    border-radius: 18px;
    text-align: center;
    margin-bottom: 22px;
    box-shadow: 0 10px 25px rgba(0,0,0,0.25);
}
.hero h1 {
    color: white;
    font-size: 42px;
    margin: 0;
}
.hero p {
    color: #dbeafe;
    font-size: 18px;
    margin-top: 8px;
}

/* Cards */
.answer-card {
    background: #111827;
    padding: 22px;
    border-radius: 16px;
    border: 1px solid #374151;
    margin-top: 18px;
    box-shadow: 0 6px 16px rgba(0,0,0,0.18);
}
.answer-card h3 {
    color: #60a5fa;
    margin-bottom: 12px;
}
.answer-card p {
    color: #f9fafb;
    line-height: 1.8;
    font-size: 16px;
}

/* Chat */
.user-msg {
    background: #1e293b;
    padding: 14px;
    border-radius: 14px;
    margin: 10px 0;
    color: white;
}
.bot-msg {
    background: #111827;
    padding: 14px;
    border-radius: 14px;
    margin: 10px 0;
    color: #d1d5db;
    border-left: 4px solid #3b82f6;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: #0b1220;
}

/* Input */
input {
    border-radius: 12px !important;
}

/* Footer */
.footer {
    text-align:center;
    color:#9ca3af;
    padding:20px;
    font-size:14px;
}
</style>
""", unsafe_allow_html=True)


# SESSION STATE

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []


# SIDEBAR
with st.sidebar:
    st.image("https://upload.wikimedia.org/wikipedia/commons/5/55/Emblem_of_India.svg", width=90)

    st.markdown("## 📌 Project Info")
    st.info("""
AI Powered RAG System
Multilingual Welfare Assistant
""")

    st.markdown("---")

    category = st.selectbox(
        "📂 Select Category",
        ["All Schemes", "🌾 Agriculture", "🏥 Healthcare", "🏠 Housing", "💼 Employment"]
    )

    st.markdown("---")

    selected_language_label = st.selectbox(
        "🌐 Answer Language",
        list(LANGUAGE_OPTIONS.values()),
        index=0
    )

    selected_language_code = next(
        code for code, label in LANGUAGE_OPTIONS.items()
        if label == selected_language_label
    )

    st.markdown("---")

    if st.button("♻️ Rebuild Knowledge Base", use_container_width=True):
        with st.spinner("Rebuilding vector database..."):
            rebuild_vector_store()
        st.session_state.chat_history = []
        st.success("Knowledge Base Rebuilt")
        st.rerun()

    if st.button("🗑️ Clear Conversation", use_container_width=True):
        st.session_state.chat_history = []
        st.rerun()

    st.markdown("---")

    st.markdown("### 💡 Example Questions")
    st.markdown("""
- What is PM Kisan scheme?  
- Who is eligible for Ayushman Bharat?  
- How to apply for PM Awas Yojana?  
- What is MNREGA daily wage?  
- पीएम किसान योजना क्या है?  
- ಆಯುಷ್ಮಾನ್ ಭಾರತ್ ಯೋಜನೆ ಏನು?
""")

# ---------------------------------------------------
# HERO SECTION
# ---------------------------------------------------
st.markdown("""
<div class="hero">
    <h1>🏛️ Government Scheme Advisor</h1>
    <p>AI-powered multilingual assistant for Indian welfare schemes</p>
</div>
""", unsafe_allow_html=True)

# ---------------------------------------------------
# LOAD RAG
# ---------------------------------------------------
@st.cache_resource
def initialize_rag():
    vectorstore = load_vector_store()

    if vectorstore is None:
        docs = load_documents()
        vectorstore = create_vector_store(docs)

    generate_answer, vectorstore = create_rag_chain(vectorstore)
    return generate_answer, vectorstore


with st.spinner("🔄 Loading AI Knowledge Base..."):
    generate_answer, vectorstore = initialize_rag()

# ---------------------------------------------------
# INPUT SECTION
# ---------------------------------------------------
st.markdown("## Ask Your Question")

col1, col2 = st.columns([4,1])

with col1:
    question = st.text_input(
        "",
        placeholder="e.g. What is PM Kisan scheme?",
        label_visibility="collapsed"
    )

with col2:
    submit = st.button("🔍 Ask", use_container_width=True)

# ---------------------------------------------------
# ANSWER LOGIC
# ---------------------------------------------------
if submit:

    if question.strip() == "":
        st.warning("Please enter a question first.")

    else:
        with st.spinner("🔍 Searching schemes and generating answer..."):

            answer, sources, detected_lang = get_answer(
                generate_answer,
                vectorstore,
                question,
                category=category,
                chat_history=st.session_state.chat_history,
                preferred_language=selected_language_code,
            )

        # fallback enhancement
        if "could not find" in answer.lower():
            answer = """
I couldn't find an exact answer in the uploaded scheme documents.

Try asking:
• PM Kisan eligibility  
• Ayushman Bharat benefits  
• PM Awas subsidy  
• Farmer loan schemes
"""

        st.markdown(f"""
        <div class="answer-card">
            <h3>🤖 AI Response</h3>
            <p>{answer}</p>
        </div>
        """, unsafe_allow_html=True)

        # Sources
        if sources:
            with st.expander("📄 View Sources Used"):
                for i, source in enumerate(sources[:3], 1):
                    page = source.metadata.get("page", "N/A")
                    file = source.metadata.get("source", "Unknown")
                    st.write(f"{i}. {file} | Page {page}")

        # save chat
        st.session_state.chat_history.append({
            "question": question,
            "answer": answer
        })

# CHAT HISTORY

if st.session_state.chat_history:
    st.markdown("---")
    st.markdown("## 💬 Recent Conversation")

    for turn in reversed(st.session_state.chat_history[-4:]):

        st.markdown(f"""
        <div class="user-msg">
        🧑 {turn["question"]}
        </div>
        """, unsafe_allow_html=True)

        st.markdown(f"""
        <div class="bot-msg">
        🤖 {turn["answer"]}
        </div>
        """, unsafe_allow_html=True)


# FOOTER
st.markdown("""
<hr>
<div class="footer">
Built with LangChain • Groq • ChromaDB • Streamlit <br>
Major Project 2026
</div>
""", unsafe_allow_html=True)