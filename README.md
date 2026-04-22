<div align="center">

# ⚙️ PaperMind Industrial

### *Catalogue Intelligence System for Ammar Industrial Corporation*

[![Python](https://img.shields.io/badge/Python-3.10+-1a3a70?style=flat-square&logo=python&logoColor=60a0ff)](https://python.org)
[![LangGraph](https://img.shields.io/badge/LangGraph-Agentic-1a3a70?style=flat-square&logoColor=60a0ff)](https://github.com/langchain-ai/langgraph)
[![Streamlit](https://img.shields.io/badge/Streamlit-UI-1a3a70?style=flat-square&logo=streamlit&logoColor=60a0ff)](https://streamlit.io)
[![Groq](https://img.shields.io/badge/Groq-llama--3.3--70b-1a3a70?style=flat-square&logoColor=60a0ff)](https://console.groq.com)
[![ChromaDB](https://img.shields.io/badge/ChromaDB-Persistent-1a3a70?style=flat-square&logoColor=60a0ff)](https://www.trychroma.com)

---

*Stop flipping through 100-page PDFs to answer a customer.*
*Ask PaperMind.*

</div>

---

## What is PaperMind Industrial?

Ammar Industrial Corporation handles hundreds of customer queries every day — product codes, prices, sizes, availability. The answers are buried across 20+ product catalogues, each a dense PDF of tables and part numbers.

**PaperMind** is a private, office-only AI assistant that reads all those catalogues once, builds a searchable knowledge base, and then answers any product question in seconds — with the exact code number, price, standard pack quantity, and the page it came from.

No internet search. No hallucinated prices. Every answer is pulled directly from the actual catalogue text.

---

## What a query looks like

```
You:  Price of Olive T Male in 1/4 inch?

PaperMind:
  Code No        →  OTM 4
  Product        →  Olive "T" Male Only (BSP)
  Category       →  Brass Compression Fittings
  Size           →  1/4"
  Standard Pack  →  50 pcs
  Rate           →  ₹74.00
  Source         →  AIC_KKI_New_2023.pdf · Page 1
  Confidence     →  92%  HIGH RELEVANCE
```

Clean. Structured. Sourced. No waffle.

---

## Features

- 📄 **PDF ingestion** : drop any catalogue into the `catalogues/` folder and run one command
- 🔍 **Semantic search** : finds the right product even if you don't use the exact code name
- 🧠 **8-node LangGraph agent** : memory, routing, retrieval, self-reflection eval, all wired together
- 🗄️ **Persistent ChromaDB** : database survives restarts; re-ingestion is additive, not destructive
- ✅ **Faithfulness eval loop** : every answer is scored before reaching you; retried if score is below threshold
- 📍 **Page-level source attribution** : every answer tells you exactly which catalogue and which page
- 📊 **Confidence meter** : visual percentage score on every response
- 💬 **Multi-turn memory** : ask a follow-up and it remembers the context from earlier in the session
- ⬆️ **Live catalogue upload** : add a new PDF directly from the sidebar without touching the terminal
- 🌑 **Dark industrial UI** : built for office use, easy on the eyes

---

## Tech Stack

| Component | Technology |
|---|---|
| Orchestration | LangGraph (StateGraph + MemorySaver) |
| LLM | llama-3.3-70b-versatile via Groq API |
| Embedding Model | SentenceTransformer — all-MiniLM-L6-v2 |
| Vector Database | ChromaDB (persistent on-disk) |
| PDF Extraction | pdfplumber (text-based, no OCR needed) |
| Evaluation | LLM-based faithfulness scoring with auto-retry |
| UI | Streamlit with custom dark CSS |
| Language | Python 3.10+ |

---

## Project Structure

```
papermind_industrial/
│
├── app.py              ← Streamlit UI (dark theme, structured answer cards)
├── agent.py            ← LangGraph agent: 8 nodes, State, graph assembly
├── ingest.py           ← One-time PDF ingestion script
├── requirements.txt    ← Python dependencies
│
├── catalogues/         ← DROP YOUR PDF CATALOGUES HERE
│   ├── AIC_KKI_New_2023.pdf
│   ├── SMC_Catalogue.pdf
│   └── ...
│
└── papermind_db/       ← Auto-created by ingest.py (ChromaDB persistent store)
    └── ...
```

---

## Setup — Step by Step

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Add your catalogues

Create a folder called `catalogues/` and drop all your PDF files inside it.

```bash
mkdir catalogues
# copy your PDFs into it
```

### 3. Build the database (run once)

```bash
python ingest.py
```

This reads every PDF page by page, embeds the text, and saves it to a local database. Takes 2–5 minutes for 20 catalogues. Run it again any time you add new PDFs — it only processes new files.

```
Found 20 PDF(s) in './catalogues'
  Processing: AIC_KKI_New_2023.pdf  →  Added 76 pages
  Processing: SMC_Catalogue.pdf      →  Added 112 pages
  ...
══════════════════════════════════════
  Total pages in DB : 1,847
  Database location : ./papermind_db
══════════════════════════════════════
Now run: streamlit run app.py
```

### 4. Launch the app

```bash
streamlit run app.py
```

Opens at `http://localhost:8501`. Enter your Groq API key in the sidebar. Start asking.

---

## Adding a New Catalogue

**Option A — Terminal:**
```bash
# Drop the PDF into catalogues/ then:
python ingest.py
```

**Option B — In the app:**
Use the **Add New Catalogue** section in the sidebar. Upload the PDF directly from the browser — it ingests automatically.

---

## Agent Architecture

```
User Question
      ↓
[memory_node]     →  sliding window (last 6 turns), extract user name
      ↓
[router_node]     →  LLM classifies: retrieve / tool / memory_only
      ↓
[retrieval_node / tool_node / skip_node]
      ↓
[answer_node]     →  structured product answer from catalogue context
      ↓
[eval_node]       →  faithfulness score 0.0–1.0; retry if below 0.70
      ↓
[save_node]       →  append to session history → END
```

**State fields:** `question`, `messages`, `route`, `retrieved`, `sources`, `tool_result`, `answer`, `faithfulness`, `eval_retries`, `user_name`

---

## Deployment (Streamlit Community Cloud)

1. Push this repo to GitHub (private repo is fine)
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect GitHub → select repo → set **Main file** to `app.py`
4. Under **Settings → Secrets**, add:
   ```toml
   GROQ_API_KEY = "gsk_your_key_here"
   ```
5. Deploy and you get a private URL accessible from any browser in the office

> **Note:** The `papermind_db/` folder (your catalogue database) needs to be committed to the repo, or you'll need to run `ingest.py` in the cloud environment. For a fully private local setup, just run on a PC in the office.

---

## Example Queries

| Query | What happens |
|---|---|
| `Price of OTM 4 in 1/4 inch?` | Exact code, price, pack size |
| `All brass ball valve sizes` | Lists every variant with prices |
| `3/8 inch hose nipple male code` | Returns code number and rate |
| `Double gauge oxygen regulator rate` | Finds from gas parts section |
| `Grease nipple 1/4 BSP straight and 45 degree` | Returns both variants |
| `What is today's date?` | Routes to tool, answers directly |
| `How much is 24 plus 18?` | Arithmetic via calculator tool |

---

## Honest Failure Mode

If PaperMind cannot find a product in the catalogues, it says so clearly:

```
Not found: [product] was not found in the available catalogues.
Please contact us at +91 79806 84655.
```

It never invents a price or code number. If it's not in the catalogue, it won't pretend it is.

---

## Future Improvements

- **Multi-language support** : Bengali and Hindi queries for broader team use
- **Price comparison across brands** : query SMC vs Janatics for the same spec
- **Export to quotation** : generate a formatted quote PDF from a chat session
- **Stock integration** : connect to inventory system to show availability alongside price
- **WhatsApp bot** : forward customer queries from WhatsApp directly to PaperMind

---

## About Ammar Industrial Corporation

Established in 2005, Ammar Industrial Corporation is an authorized supplier, dealer, and distributor of precision-engineered pneumatic, hydraulic, instrumentation, and automation products based in Kolkata. Authorized dealer for SMC Pneumatics, Uflow Automation, Camozzi, Janatics, Airtac, and more.

📍 83/85, Netaji Subhas Road, Room No. A-33, Ground Floor, Kolkata — 700 001
📞 +91 79806 84655 · +91-33-2231 6239
🌐 [ammarindustrial.com](https://ammarindustrial.com)
📧 info@ammarindustrial.in

---

<div align="center">

Built with ❤️ for Ammar Industrial Corporation · Kolkata

*PaperMind — because the answer is already in the catalogue.*

</div>
