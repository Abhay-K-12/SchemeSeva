import os
import shutil
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
PDF_DIR = "pdfs"
VECTOR_DB_DIR = "vector_db"

# Language detection map
SUPPORTED_LANGUAGES = {
    "en": "English",
    "hi": "Hindi",
    "kn": "Kannada",
    "te": "Telugu",
    "ta": "Tamil",
    "mr": "Marathi",
    "bn": "Bengali",
}

LANGUAGE_OPTIONS = {"auto": "Auto detect", **SUPPORTED_LANGUAGES}

CATEGORY_KEYWORDS = {
    "🌾 Agriculture": ["farmer", "agriculture", "kisan", "crop", "fertilizer", "irrigation", "livestock", "fisheries"],
    "🏥 Healthcare": ["health", "hospital", "medical", "ayushman", "insurance", "treatment", "medicine", "wellness"],
    "🏠 Housing": ["housing", "awas", "house", "home", "construction", "subsidy", "rent", "plot"],
    "💼 Employment": ["employment", "job", "skill", "training", "wage", "mgnrega", "mnrega", "livelihood"],
}

# ── Document loading & vector store ──────────────────────────────────────────

def load_documents():
    all_documents = []
    for root, dirs, files in os.walk(PDF_DIR):
        for filename in files:
            if filename.endswith(".pdf"):
                file_path = os.path.join(root, filename)
                loader = PyPDFLoader(file_path)
                docs = loader.load()
                all_documents.extend(docs)
                print(f"Loaded: {file_path}")
    return all_documents


def create_vector_store(documents):
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    chunks = text_splitter.split_documents(documents)
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=VECTOR_DB_DIR,
    )
    if hasattr(vectorstore, "persist"):
        vectorstore.persist()
    print("Vector store created successfully!")
    return vectorstore


def load_vector_store():
    if os.path.exists(VECTOR_DB_DIR) and os.listdir(VECTOR_DB_DIR):
        embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        vectorstore = Chroma(persist_directory=VECTOR_DB_DIR, embedding_function=embeddings)
        print("Loaded existing vector store!")
        try:
            if vectorstore._collection.count() == 0:
                print("Vector store exists but is empty; will rebuild.")
                return None
        except Exception:
            pass
        return vectorstore
    return None


def rebuild_vector_store():
    if os.path.exists(VECTOR_DB_DIR):
        shutil.rmtree(VECTOR_DB_DIR, ignore_errors=True)
    documents = load_documents()
    return create_vector_store(documents)


# ── Language helpers ──────────────────────────────────────────────────────────

def detect_language(llm: ChatGroq, text: str) -> str:
    """
    Ask the LLM to detect the language of *text*.
    Returns a BCP-47 language code such as 'en', 'hi', 'kn', etc.
    Falls back to 'en' on any error.
    """
    prompt = (
        "Detect the language of the following text and reply with ONLY the two-letter "
        "ISO 639-1 language code (e.g. en, hi, kn, te, ta, mr, bn). "
        "No explanation, no punctuation — just the code.\n\n"
        f"Text: {text}"
    )
    try:
        result = StrOutputParser().invoke(llm.invoke(prompt)).strip().lower()
        # Keep only the first 2 characters in case the model adds extra text
        code = result[:2]
        return code if code in SUPPORTED_LANGUAGES else "en"
    except Exception:
        return "en"


def translate_to_english(llm: ChatGroq, text: str, source_lang: str) -> str:
    """Translate *text* from *source_lang* to English. Returns original text if already English."""
    if source_lang == "en":
        return text
    lang_name = SUPPORTED_LANGUAGES.get(source_lang, source_lang)
    prompt = (
        f"Translate the following {lang_name} text to English. "
        "Reply with ONLY the translated text, nothing else.\n\n"
        f"Text: {text}"
    )
    try:
        return StrOutputParser().invoke(llm.invoke(prompt)).strip()
    except Exception:
        return text


def translate_from_english(llm: ChatGroq, text: str, target_lang: str) -> str:
    """Translate *text* from English to *target_lang*. Returns original text if target is English."""
    if target_lang == "en":
        return text
    lang_name = SUPPORTED_LANGUAGES.get(target_lang, target_lang)
    prompt = (
        f"Translate the following English text to {lang_name}. "
        "Preserve all formatting, bullet points, and structure. "
        "Reply with ONLY the translated text, nothing else.\n\n"
        f"Text: {text}"
    )
    try:
        return StrOutputParser().invoke(llm.invoke(prompt)).strip()
    except Exception:
        return text


# ── RAG chain (with memory support) ──────────────────────────────────────────

def create_rag_chain(vectorstore):
    llm = ChatGroq(
        groq_api_key=GROQ_API_KEY,
        model_name="llama-3.3-70b-versatile",
        temperature=0.2,
    )

    # ── Main answer prompt (always receives English input) ────────────────────
    template = """You are a helpful assistant that answers questions about Indian government schemes.
Use only the information provided in the context below to answer the question.
If the answer is not in the context, do NOT guess. Say you could not find it, and ask 1 clarifying question.
Keep the answer clear and structured (Scheme, Eligibility, Benefits, How to Apply, Notes).
Always mention which scheme the information is from (if present in context).

Previous conversation (for context — use this to resolve follow-up questions):
{chat_history}

Context from documents:
{context}

Question: {question}

Answer:"""

    prompt = PromptTemplate(
        template=template,
        input_variables=["chat_history", "context", "question"],
    )
    parser = StrOutputParser()

    def generate_answer(context: str, question: str, chat_history: str = "") -> str:
        prompt_value = prompt.format(
            chat_history=chat_history or "None",
            context=context,
            question=question,
        )
        return parser.invoke(llm.invoke(prompt_value))

    # Attach llm to the closure so get_answer can reuse it for translation
    generate_answer._llm = llm
    return generate_answer, vectorstore


# ── Retrieval helpers ─────────────────────────────────────────────────────────

def _format_docs(docs) -> str:
    return "\n\n".join(doc.page_content for doc in docs)


def retrieve_docs(vectorstore, question: str, category: str, k: int = 4, fetch_k: int = 12):
    query = question
    keywords = CATEGORY_KEYWORDS.get(category)
    if keywords:
        query = f"{question}\n\nCategory hint: {category}. Related terms: {', '.join(keywords[:6])}."

    results = vectorstore.similarity_search_with_score(query, k=fetch_k)
    if not results:
        return []

    if keywords:
        filtered = []
        for doc, score in results:
            text = (doc.page_content or "").lower()
            if any(kw.lower() in text for kw in keywords):
                filtered.append((doc, score))
        if len(filtered) >= 2:
            results = filtered

    top = results[:k]
    return [d for (d, _) in top]


def _format_chat_history(chat_history: list) -> str:
    """
    Convert the session chat_history list into a plain-text string for the prompt.
    Each entry: {"question": ..., "answer": ..., "category": ...}
    We only pass the last 4 turns to keep context manageable.
    """
    if not chat_history:
        return ""
    lines = []
    for turn in chat_history[-4:]:
        lines.append(f"User: {turn['question']}")
        lines.append(f"Assistant: {turn['answer']}")
    return "\n".join(lines)


# ── Public entry-point ────────────────────────────────────────────────────────

def get_answer(
    generate_answer,
    vectorstore,
    question: str,
    category: str = "All Schemes",
    chat_history: list = None,
    preferred_language: str = "auto",
):
    """
    Full pipeline:
      1. Detect language of the user question
      2. Translate question → English (if needed)
      3. Retrieve relevant docs (in English)
      4. Generate answer (in English), with conversation memory
      5. Translate answer → user's language (if needed)

    Returns (answer_in_user_language, source_docs, detected_language_code)
    """
    chat_history = chat_history or []
    # Streamlit caching + hot reload can return an older function without the attached attribute.
    llm = getattr(generate_answer, "_llm", None)
    if llm is None:
        llm = ChatGroq(
            groq_api_key=GROQ_API_KEY,
            model_name="llama-3.3-70b-versatile",
            temperature=0.2,
        )
        try:
            generate_answer._llm = llm
        except Exception:
            pass

    # 1 & 2 — language detection + translation
    detected_lang = detect_language(llm, question)
    source_lang = detected_lang if preferred_language == "auto" else preferred_language
    english_question = translate_to_english(llm, question, source_lang)

    # 3 — retrieval (always in English)
    docs = retrieve_docs(vectorstore, english_question, category=category, k=4, fetch_k=12)
    context = _format_docs(docs)

    # 4 — generate answer with conversation memory
    history_str = _format_chat_history(chat_history)
    if context:
        english_answer = generate_answer(
            context=context,
            question=english_question,
            chat_history=history_str,
        )
    else:
        english_answer = (
            "I could not find this information in the provided documents. "
            "Could you please clarify which scheme or topic you are asking about?"
        )

    # 5 — translate answer back to user's language
    final_answer = translate_from_english(llm, english_answer, source_lang)

    return final_answer, docs, source_lang