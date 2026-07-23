# AI-Based DST/SERB Research Proposal Writer Agent

**A B.Tech / B.E. / MCA Final-Year Project**
*Domain: Generative AI, Natural Language Processing (NLP), Retrieval-Augmented Generation (RAG), Web Development (Django)*

---

## 1. Abstract

Preparing a DST/SERB (Department of Science and Technology / Science and
Engineering Research Board) research grant proposal is a time-consuming,
multi-stage process: researchers must survey existing literature, identify
a genuine research gap, articulate objectives and methodology, and prepare
a realistic budget and timeline — all before a single word of the actual
proposal is written.

This project implements an **AI agent that automates this entire workflow**.
A researcher submits a short description of their idea; the system then
retrieves related published work from a literature corpus (Retrieval-
Augmented Generation), analyses it to surface concrete research gaps,
drafts a complete proposal (abstract, introduction, methodology,
innovation, expected outcomes), estimates a budget, builds a project
timeline, scores the draft's quality, and exports everything as a
submission-ready PDF.

The system is built as a Django web application and is designed to run
**entirely offline** (no paid API keys required) using classical NLP and
information-retrieval techniques, while remaining architected so that a
real Large Language Model (Gemini / OpenAI) can be plugged in with a single
environment variable for higher-quality generation.

---

## 2. Problem Statement

Early-career researchers and students frequently struggle to:
1. Efficiently survey relevant literature for a novel idea.
2. Objectively identify what specific gap their proposed work fills.
3. Structure a proposal according to funding-agency conventions.
4. Estimate a realistic budget and timeline without prior grant-writing experience.

## 3. Objectives

1. Build a web application that accepts a research idea and returns a
   complete, structured research proposal.
2. Implement a Retrieval-Augmented Generation pipeline over a literature
   corpus to ground gap analysis and proposal content in real prior work.
3. Automate budget and timeline estimation using domain-aware heuristics.
4. Provide an automated, rule-based quality check of the generated
   proposal before PDF export.

## 4. Scope

This is a **college-level demonstration system**, not a production grant
platform. The literature corpus is a small, curated, offline dataset
(20 papers across 6 domains) rather than a live connection to
CrossRef/Semantic Scholar/IEEE Xplore — this keeps the system fully
reproducible on any machine with no internet access or paid subscriptions,
which is essential for evaluation. The design docstrings in the codebase
explain exactly how each component would be swapped for a production-grade
equivalent (see Section 9, "Design Decisions & Future Scope").

---

## 5. Technology Stack

| Layer               | Technology Used                                                    |
|---------------------|----------------------------------------------------------------------|
| Frontend            | HTML5, Bootstrap 5, minimal custom CSS                             |
| Backend             | Django 5 (Python)                                                   |
| Database            | SQLite (default, zero-config) — MySQL supported via one settings change |
| NLP preprocessing   | Custom tokenizer / stop-word removal / keyword extraction (`proposal/nlp_utils.py`) — swappable for spaCy/NLTK |
| Embeddings & Retrieval (RAG) | Scikit-learn TF-IDF vectors + cosine similarity (`proposal/embeddings.py`) — swappable for Sentence-Transformers + FAISS/ChromaDB |
| Generative AI (LLM) | Pluggable adapter for Gemini / OpenAI (`proposal/generator.py`); rule-based NLP template generator used by default (offline mode) |
| PDF Generation      | ReportLab                                                            |
| Authentication      | Django's built-in auth system (secure password hashing, session auth, password reset) |

> **Why TF-IDF instead of Sentence-Transformers/FAISS, and templates instead of a live LLM by default?**
> The original project brief suggests Sentence-Transformers + FAISS/ChromaDB
> and a live LLM API. Those require downloading large neural network
> weights and (for LLMs) a paid, internet-connected API key. For a project
> that must run reproducibully on a college lab PC or be graded offline,
> this implementation uses the *same conceptual pipeline* — text is
> embedded into vectors, and semantic similarity is computed — via
> **TF-IDF vectors and cosine similarity**, and drafts proposal sections
> using a **template-driven NLP generator** grounded in the retrieved
> literature and identified gap. Both are fully functional, well-
> established IR/NLP techniques in their own right (not "fake" stand-ins),
> and the code is structured so that swapping in
> `sentence-transformers`, `faiss-cpu`/`chromadb`, and a live Gemini/OpenAI
> key is a **localised, one-file change** (see `requirements.txt` and the
> module docstrings in `embeddings.py` / `generator.py`).

---

## 6. System Architecture

```
                        +----------------------+
                        |      Researcher      |
                        +----------+-----------+
                                   |
                                   v
                     +--------------------------+
                     | Django Web Application   |
                     |  (users app + proposal    |
                     |   app)                    |
                     +-----------+--------------+
                                 |
      --------------------------------------------------------
      |          |             |            |                |
      v          v             v            v                v
+-----------+ +-----------+ +----------+ +----------+ +-------------+
| User Auth | | Research  | | Proposal | | Budget   | | Timeline    |
| Module    | | Input     | | Generator| | Generator| | Generator   |
+-----------+ +-----------+ +----------+ +----------+ +-------------+
                    |
                    v
            +--------------------+
            | NLP Preprocessing  |
            | (nlp_utils.py)     |
            +----------+---------+
                       |
                       v
             +----------------------+
             | Embedding Generator  |
             | (embeddings.py:      |
             |  TF-IDF vectors)     |
             +----------+-----------+
                        |
                        v
              +---------------------+
              | Vector Index/Search |
              | (in-memory cosine   |
              |  similarity search) |
              +----------+----------+
                         |
                         v
              +---------------------+
              | Literature Retriever|
              | (literature.py)     |
              +----------+----------+
                         |
                         v
               +--------------------+
               | Research Gap Finder|
               | (gap_finder.py)    |
               +----------+---------+
                          |
                          v
             +------------------------+
             | Proposal Generation    |
             | (generator.py:         |
             |  template NLP, or LLM  |
             |  if API key present)   |
             +----------+-------------+
                        |
          ------------------------------
          |             |              |
          v             v              v
   +-----------+ +-------------+ +------------+
   | Quality   | | PDF Report  | | SQLite DB  |
   | Checker   | | (ReportLab) | | (persist.) |
   +-----------+ +-------------+ +------------+
```

### 6.1 Application (Django project/app) structure

```
DST_SERB_Proposal_Agent/
├── manage.py
├── requirements.txt
├── db.sqlite3                     # pre-loaded with literature corpus + an admin user
├── proposal_agent/                # Django project config
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py / asgi.py
├── users/                         # Module 1: Authentication
│   ├── models.py                  # UserProfile
│   ├── forms.py                   # RegisterForm, ProfileForm
│   ├── views.py                   # register, login, logout, profile
│   └── urls.py
├── proposal/                      # Modules 2–9
│   ├── models.py                  # Research, LiteraturePaper, LiteratureSearch,
│   │                               # SearchResult, ResearchGap, Proposal
│   ├── nlp_utils.py                # NLP preprocessing (tokenize, keywords)
│   ├── embeddings.py               # Embedding generator + vector index (RAG)
│   ├── literature.py                # Literature Search (Module 3)
│   ├── gap_finder.py                # Research Gap Finder (Module 4)
│   ├── generator.py                 # Proposal Generator + LLM adapter (Module 5)
│   ├── budget.py                    # Budget Generator (Module 6)
│   ├── timeline.py                  # Timeline Generator (Module 7)
│   ├── quality.py                   # Proposal Quality Checker (Module 8)
│   ├── pdf_generator.py             # PDF Generator (Module 9)
│   ├── forms.py, views.py, urls.py, admin.py
│   ├── templatetags/proposal_extras.py
│   ├── data/papers.json             # bundled offline literature corpus (20 papers)
│   └── management/commands/load_papers.py
├── templates/                     # Bootstrap-based HTML templates
│   ├── base.html
│   ├── users/  (login, register, profile, password reset...)
│   └── proposal/ (dashboard, research forms, literature search,
│                  gap result, full proposal view)
└── static/css/style.css
```

### 6.2 Database Design (ER overview)

| Model            | Key Fields                                                                | Relationship |
|-------------------|---------------------------------------------------------------------------|--------------|
| `User` (Django)   | username, email, password (hashed)                                       | 1–1 → `UserProfile` |
| `UserProfile`     | institution, department, designation, phone                              | 1–1 ← `User` |
| `Research`        | title, domain, keywords, problem_statement, objectives, expected_outcome | 1–N ← `User`; 1–1 → `Proposal` |
| `LiteraturePaper` | title, authors, year, doi, domain, abstract                              | M–N ↔ `LiteratureSearch` (via `SearchResult`) |
| `LiteratureSearch`| query, timestamp                                                          | N–1 → `Research` |
| `SearchResult`    | similarity_score                                                          | join table (search ↔ paper) |
| `ResearchGap`     | gap_text                                                                  | N–1 → `Research`; M–N → `LiteraturePaper` |
| `Proposal`        | abstract, introduction, problem_statement, objectives, methodology, innovation, expected_outcomes, references, budget_json, timeline_json, quality_score, quality_report_json, generated_by_llm | 1–1 → `Research` |

---

## 7. Module-by-Module Mapping to Project Specification

| # | Module (spec)              | Implementation                                                                                  |
|---|------------------------------|--------------------------------------------------------------------------------------------------|
| 1 | User Authentication          | `users/` app — Django auth (register, login, logout, password reset, dashboard)                |
| 2 | Research Idea Submission     | `proposal/models.py::Research`, `proposal/views.py::research_create`                            |
| 3 | Literature Search             | `proposal/literature.py`, `proposal/embeddings.py` (TF-IDF + cosine similarity RAG retriever)   |
| 4 | Research Gap Finder           | `proposal/gap_finder.py` — rule-based limitation-sentence extraction + keyword-gap analysis     |
| 5 | Proposal Generator             | `proposal/generator.py` — template NLP generator (default) / LLM adapter (optional)             |
| 6 | Budget Generator                | `proposal/budget.py` — domain- and scope-aware rule-based estimator                             |
| 7 | Timeline Generator               | `proposal/timeline.py` — Gantt-style month-by-month plan                                        |
| 8 | Proposal Quality Checker          | `proposal/quality.py` — grammar/objectives/methodology/duplicate-content scoring (0–100)        |
| 9 | PDF Generator                       | `proposal/pdf_generator.py` — ReportLab, cover page + sections + budget/timeline tables + refs   |

---

## 8. Algorithms Used

* **User Authentication** — Django's PBKDF2-based password hashing + session authentication.
* **Text Preprocessing** — regex-based tokenisation, stop-word removal, lightweight rule-based lemmatisation (`nlp_utils.py`).
* **Keyword Extraction** — term-frequency based extraction (conceptually equivalent to TF-IDF/KeyBERT top-keyword extraction).
* **Embedding Generation** — TF-IDF vectorisation (`sklearn.feature_extraction.text.TfidfVectorizer`).
* **Semantic Search / Retrieval-Augmented Generation (RAG)** — cosine similarity between the query vector and corpus vectors, returning the top-k most relevant papers, which are then used to ground gap analysis and proposal drafting.
* **Research Gap Detection** — rule-based limitation-sentence extraction (marker phrases such as "however", "limited", "does not") combined with keyword-set differencing between the user's idea and retrieved literature.
* **Proposal Generation** — template-based natural language generation that conditions each section on the research idea, retrieved literature, and identified gap; optionally replaced end-to-end by a Large Language Model (Gemini/OpenAI) if an API key is configured.
* **Budget Estimation** — rule-based multiplier model driven by project domain (e.g. IoT/hardware-heavy vs. compute-heavy AI work) and scope (number of objectives).
* **Timeline Generation** — heuristic phase-scheduling scaled to project scope (6–24 months).
* **Proposal Quality Scoring** — composite rule-based score (readability heuristics, objective count, methodology completeness/evaluation-mention check, cross-section duplicate-content detection via `difflib.SequenceMatcher`, section completeness) totalling 0–100.
* **PDF Generation** — ReportLab `SimpleDocTemplate`/`Table`/`Paragraph` layout engine.

---

## 9. Design Decisions & Future Scope (for viva / evaluation)

This section explicitly documents where the implementation simplifies the
original spec for reproducibility, and how it could be extended in a
production/publication setting:

| Spec suggestion                        | What is implemented                              | How to upgrade |
|------------------------------------------|---------------------------------------------------|----------------|
| Sentence-Transformers embeddings          | TF-IDF embeddings (`embeddings.py`)               | `pip install sentence-transformers`; replace `TfidfVectorizer` calls in `VectorIndex` with `SentenceTransformer('all-MiniLM-L6-v2').encode(...)` |
| FAISS / ChromaDB vector database          | In-memory cosine-similarity search                | Wrap the same `build_index`/`search` interface around a `faiss.IndexFlatIP` or a `chromadb.Client()` collection |
| Live literature APIs (CrossRef, etc.)     | Bundled offline corpus (`proposal/data/papers.json`, 20 papers) | Add a fetcher that calls the CrossRef/Semantic Scholar REST API and populates `LiteraturePaper` |
| Gemini/GPT/Llama for generation           | Rule-based template generator by default; Gemini/OpenAI adapter included and auto-used if `LLM_API_KEY` env var is set | Set `LLM_PROVIDER=gemini` (or `openai`) and `LLM_API_KEY=<key>` as environment variables before running the server |
| spaCy / NLTK NLP                          | Lightweight custom tokenizer (`nlp_utils.py`)     | Replace `tokenize()`/`extract_keywords()` internals with spaCy pipeline calls |
| MySQL database                            | SQLite (zero-config default)                      | Update `DATABASES` in `settings.py` (template already included as a comment) and `pip install mysqlclient` |

---

## 10. Installation & Setup

### 10.1 Prerequisites
* Python 3.10+
* pip

### 10.2 Steps

```bash
# 1. Extract/clone the project and enter the folder
cd DST_SERB_Proposal_Agent

# 2. Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Apply database migrations
python manage.py migrate

# 5. Load the bundled literature corpus (required for Module 3/4/5 to work)
python manage.py load_papers

# 6. (Optional) Create an admin account for the Django admin panel
python manage.py createsuperuser

# 7. Run the development server
python manage.py runserver
```

Then open **http://127.0.0.1:8000/** in a browser, register a new account,
and submit your first research idea.

> A database (`db.sqlite3`) is already included, pre-loaded with the 20-paper
> literature corpus and one admin account:
> **username:** `admin` **password:** `Admin@12345`
> (Change this password immediately if deploying anywhere beyond local grading/demo.)

### 10.3 (Optional) Enabling a real LLM

By default the system runs fully offline using the template-based
generator. To use Google Gemini or OpenAI for richer proposal text, set
environment variables before starting the server:

```bash
export LLM_PROVIDER=gemini        # or: openai
export LLM_API_KEY=your-api-key-here
python manage.py runserver
```

If the API call fails for any reason (no internet, invalid key, rate
limit), the system automatically falls back to the offline template
generator so the demo never breaks mid-viva.

---

## 11. How to Use (Demo Walkthrough)

1. **Register** an account (Module 1).
2. From the **Dashboard**, click **"+ New Research Idea"** and fill in the
   title, domain, keywords, problem statement, objectives, and expected
   outcome (Module 2).
3. You'll be taken to **Literature Search** — the system automatically
   searches the corpus using your idea; you can also enter a custom query
   (Module 3).
4. Click **"Next: Find Research Gaps"** to run the Gap Finder (Module 4).
5. Click **"Generate Full Proposal"** — this single action runs the
   Proposal Generator, Budget Generator, Timeline Generator, and Quality
   Checker together (Modules 5–8) and shows the complete result.
6. Click **"Download PDF"** to export the submission-ready proposal
   (Module 9).

---

## 12. Suggested Project Timeline (12 Weeks)

| Week | Task                                           |
|------|-------------------------------------------------|
| 1    | Requirement analysis and UI design              |
| 2    | Django project setup and authentication         |
| 3    | Database schema and research submission module  |
| 4    | NLP preprocessing and keyword extraction         |
| 5    | Embedding generation and vector search setup     |
| 6    | Literature retrieval (RAG)                       |
| 7    | Proposal generation (template engine + LLM adapter) |
| 8    | Budget and timeline modules                      |
| 9    | Proposal quality evaluation                       |
| 10   | PDF generation and report export                  |
| 11   | Testing, debugging, and optimisation               |
| 12   | Documentation, presentation, and deployment         |

---

## 13. Limitations

* The literature corpus is a small, curated offline dataset (20 papers) for
  reproducibility — retrieval quality and gap analysis are only as good as
  this corpus's coverage of a given topic.
* The default rule-based generator produces structurally sound,
  grammatically correct proposal drafts, but a live LLM (when configured)
  will generally produce more nuanced, publication-quality prose.
* The Quality Checker uses heuristic rules rather than a trained grammar
  or plagiarism-detection model; it is intended as a formative aid, not a
  guarantee of grant-readiness.

## 14. Conclusion

This project demonstrates an end-to-end, practically deployable pipeline
combining NLP preprocessing, retrieval-augmented generation, rule-based
and (optionally) LLM-based content generation, and automated document
production — all within a single, well-documented Django web application
suitable for a college-level final-year submission and viva demonstration.
