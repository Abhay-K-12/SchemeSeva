# SchemeSeva 🏛️
### AI-Powered Indian Government Scheme Advisor

SchemeSeva is a Retrieval-Augmented Generation (RAG) based question-answering system that helps Indian citizens access accurate information about government welfare schemes in plain natural language. Instead of reading through lengthy official PDF documents, citizens can simply ask questions and get structured, document-grounded answers instantly.

---

## 🎯 Problem Statement

Millions of Indian citizens are unaware of government welfare schemes they are eligible for — simply because the information is buried in complex official documents. SchemeSeva bridges this gap by allowing anyone to ask questions in plain English and receive accurate answers directly from official government sources.

---

## 🚀 Features

- 📄 Multi-PDF knowledge base from official government sources
- 🔍 Semantic search using HuggingFace sentence transformers
- 🤖 LLM-powered structured answers using Groq (Llama 3.3 70B)
- 📂 Category-based filtering — Agriculture, Healthcare, Housing, Employment
- 📌 Source document citations with page numbers
- 🕐 Chat history for previous questions
- ♻️ Rebuild knowledge base directly from UI
- 🎨 Clean professional Streamlit interface

---

## 🛠️ Tech Stack

| Component | Technology |
|---|---|
| Programming Language | Python 3.x |
| RAG Framework | LangChain |
| Large Language Model | Groq API (Llama 3.3 70B) |
| Embedding Model | HuggingFace all-MiniLM-L6-v2 |
| Vector Database | ChromaDB |
| Document Processing | PyPDF |
| User Interface | Streamlit |

---

## 📁 Project Structure

```
SchemeSeva/
│
├── pdfs/                    
│   ├── Kisan/               
│   ├── Health/              
│   ├── Ghar/                
│   └── Track/               
│
├── app.py                   
├── rag_pipeline.py          
├── .env                     
├── requirements.txt         
└── README.md
```

---

## ⚙️ Setup Instructions

### 1. Clone the repository
```bash
git clone https://github.com/Abhay-K-12/SchemeSeva.git
cd SchemeSeva
```

### 2. Install dependencies
```bash
pip install langchain langchain-community langchain-groq langchain-huggingface chromadb sentence-transformers streamlit pypdf python-dotenv
```

### 3. Set up API key
Create a `.env` file in the root folder:
```
GROQ_API_KEY=your_groq_api_key_here
```
Get your free Groq API key at: https://console.groq.com

### 4. Add government scheme PDFs
Place official government scheme PDFs inside the relevant category folders under `pdfs/`.

### 5. Run the application
```bash
python -m streamlit run app.py
```

Open your browser at `http://localhost:8501`

---

## 💡 How It Works

1. Official government scheme PDFs are loaded and split into text chunks
2. Each chunk is converted into a vector using HuggingFace sentence transformers
3. Vectors are stored persistently in ChromaDB vector database
4. User asks a question in plain natural language
5. Question is embedded and semantically matched against stored vectors
6. Most relevant document chunks are retrieved
7. Groq LLM generates a structured answer from retrieved context only
8. Answer is displayed with source document and page number citations

---

## 📊 Supported Schemes

- 🌾 **Agriculture** — PM Kisan Samman Nidhi (PM-KISAN)
- 🏥 **Healthcare** — Ayushman Bharat PMJAY
- 🏠 **Housing** — Pradhan Mantri Awas Yojana (PMAY)
- 💼 **Employment** — MNREGA, Railway Recruitment

---

## 🖥️ Demo

> Ask questions like:
> - *"Who is eligible for PM Kisan scheme?"*
> - *"How much money does a farmer get under PM Kisan?"*
> - *"What documents are needed for Ayushman Bharat?"*
> - *"How to apply for PM Awas Yojana?"*

---

## ⚠️ Disclaimer

This system provides information based on official government documents. Always verify important decisions with official government portals.

---

## 🙌 Built With

- [LangChain](https://langchain.com)
- [Groq](https://console.groq.com)
- [ChromaDB](https://www.trychroma.com)
- [HuggingFace](https://huggingface.co)
- [Streamlit](https://streamlit.io)
