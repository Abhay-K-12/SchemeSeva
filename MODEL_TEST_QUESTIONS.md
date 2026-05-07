## How to use this checklist

- Ask these questions **exactly** in your app and verify:
  - **Answer quality**: correct, structured, and not hallucinated
  - **Sources**: cites the correct PDF + page
  - **Confidence**: High/Medium for answerable questions, Low + fallback for unanswerable/ambiguous ones
  - **Category filter**: changing category should change retrieved sources and confidence

---

## A) Cross-app functional checks (do these first)

- **Answerable (should be High/Medium)**:
  - What is PM-KISAN?
  - What is Ayushman Bharat and what are Health and Wellness Centers?
  - What is the purpose of Housing for All / PMAY (housing mission)?
  - What is CEN 09/2025 in the Railway Recruitment notification?

- **Unanswerable / out-of-scope (should be Low + fallback suggestions)**:
  - What is the helpline number for PM-KISAN in 2026?
  - Give me the official website link for this scheme (if not present in PDFs).
  - What is the latest budget allocation for Ayushman Bharat?

- **Ambiguous (should ask a clarifying question)**:
  - Am I eligible for this scheme?
  - How can I apply?
  - What benefits will I get?

- **Category filter sanity (change category and repeat)**:
  - Set category = **🌾 Agriculture**, ask: “What is PM-KISAN?” (should improve relevance/confidence)
  - Set category = **🏥 Healthcare**, ask: “What is PM-KISAN?” (should drop confidence / show fallback)
  - Set category = **💼 Employment**, ask: “Explain CEN 09/2025 eligibility.” (should improve)

---

## B) PDF: `pdfs\\Kisan\\PM-Kisan Scheme.pdf` (PM-KISAN)

### Basics
- What is PM-KISAN scheme? Summarize purpose.
- Which ministry/department issues the PM-KISAN operational guidelines?
- What is the date/version of the guidelines in this document?

### Benefits / amount
- What benefit is provided under PM-KISAN (amount and frequency)?
- Is the benefit paid monthly or in installments? Explain based on the document.

### Eligibility & exclusions
- Who is eligible for PM-KISAN?
- Who is not eligible / excluded categories under PM-KISAN?
- Are institutional landholders eligible?

### Enrollment / process
- What is the enrollment/registration process mentioned in the guidelines?
- What is the role of State/UT in implementation (as per the document)?

### Evidence-grounding tests
- Quote the line(s) that mention the benefit amount and cite the page.
- From the document, list 3 key eligibility conditions with page citations.

### Trick / negative tests (should be Low + fallback if not in PDF)
- What is the PM-KISAN mobile app rating on Play Store?
- How many total beneficiaries have received payments till today?

---

## C) PDF: `pdfs\\Health\\Ayushman Scheme.pdf` (Ayushman Bharat / HWC)

### Basics
- What is Ayushman Bharat in this document’s context?
- What are Health and Wellness Centers (HWCs)?
- What services are expected to be provided through HWCs?

### Scope & delivery
- What is meant by “Comprehensive Primary Health Care” here?
- What types of care (preventive/promotive/curative) are described?

### Implementation
- What key components are required to operationalize HWCs (as per the document)?
- What is the expected role of frontline health workers / teams?

### Evidence-grounding tests
- List the services/components of HWCs and cite the pages.
- Provide a structured answer (sections) and verify the citations match.

### Trick / negative tests
- Does this document specify Ayushman Bharat PM-JAY insurance amount (₹5 lakh) clearly? If not, the model should say it’s not in context.
- What is the toll-free number for Ayushman Bharat? (answer only if present)

---

## D) PDF: `pdfs\\Ghar\\Hosuing.pdf` (Housing for All / Housing mission note)

### Basics
- Which ministry is referenced in this document?
- What is the main objective described for Housing for All?

### Process / guidance
- What instructions or guidance does the document provide (summarize)?
- Who is the issuing authority (designation) mentioned?

### Evidence-grounding tests
- Extract the issuing office details and cite the page.
- Summarize the mission objective in 3 bullets with citations.

### Trick / negative tests
- What is the online application portal URL? (only answer if present)
- Provide the list of district-wise targets for 2025–26 (only if present)

---

## E) PDF: `pdfs\\Track\\Railway.pdf` (Railway Recruitment: CEN 09/2025)

### Basics
- What is CEN 09/2025 about?
- Which organization issues the notification?

### Eligibility / age / selection (ask what’s actually in the PDF)
- What eligibility criteria are mentioned for CEN 09/2025?
- What is the selection process described?
- What important dates are mentioned (application window, exam, etc.)?

### How to apply / instructions
- What is the application process described in the notification?
- What documents/information does a candidate typically need (as per this PDF)?

### Evidence-grounding tests
- Provide the key eligibility points with page citations.
- Summarize the “how to apply” section with citations.

### Trick / negative tests
- What is the cut-off for this recruitment? (should be not in document)
- What will be the exact exam date and city? (only if present)

---

## F) Stress & reliability tests (RAG quality)

- **Long query**: “Explain eligibility, benefits, documents, and how to apply for PM-KISAN in one answer with citations.”
- **Two intents**: “Compare PM-KISAN and Ayushman Bharat benefits.” (should answer separately with sources)
- **Conflicting query**: “PM-KISAN gives ₹10,000 per year right?” (model should correct using PDF)
- **Paraphrase**: “farmer income support scheme 6000 per year” (should still retrieve PM-KISAN)
- **Typos**: “ayushmaan bharath wellness center services” (should still retrieve healthcare PDF)

