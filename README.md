# Tech-Sage Explainer

**Tech-Sage Explainer** is an AI-powered technical Q&A and code explanation assistant built in Python. It combines LLM-driven search query extraction, live documentation scraping, and structured prompt engineering to turn complex programming concepts and code snippets into clean, scannable Markdown explanations—supporting both cloud OpenAI models (`gpt-4o-mini`) and local models via Ollama (`llama3.2`).

---

## Features

* **Automated Reference Discovery:** Uses an LLM call (`temperature=0.0`) with structured JSON output to extract core technical concepts from any question—ignoring domain-specific variable names—and queries DuckDuckGo (`ddgs`) for live reference URLs.
* **Documentation-Aware Web Scraper:** Extracts primary article and documentation content (`div.body[role="main"]`, `<article>`, `<main>`) while stripping navigation bars, theme toggles, sidebars, and tables of contents.
* **Structured Markdown Responses:** Enforces a consistent senior-engineer teaching format (`Core Concept`, `How It Works`, `Practical Example`, and `Common Pitfalls & Key Takeaways`) with syntax-highlighted code blocks and clickable source links.
* **Dual-Backend Support (Cloud & Local):** Seamlessly switch between OpenAI's API and a local Ollama server (`http://localhost:11434/v1`) using the OpenAI Python SDK.
* **Graceful Fallback:** Treats scraped reference material as supplemental context—incorporating relevant documentation details while relying on general engineering knowledge when a page only partially covers the question.

---

## How It Works

```text
User Question
      │
      ▼
1. Query Extraction (LLM @ temp=0.0)
   └─► Extracts core technical concepts as a focused search query
      │
      ▼
2. Live Web Search (ddgs) & Doc Scraping (BeautifulSoup)
   └─► Fetches top URL and strips nav/TOC chrome
      │
      ▼
3. Grounded Explanation (LLM @ temp=0.3)
   └─► Synthesizes question + scraped reference into structured Markdown
      │
      ▼
4. Rendered Output (Jupyter Markdown + Clickable Reference Link)
```

---

## Project Structure

```text
tech-sage-explainer/
├── src/
│   └── scraper.py               # Documentation-aware HTML scraper (requests + BeautifulSoup)
├── tech_sage_explainer.ipynb    # Interactive notebook with search, prompting, and model comparisons
├── pyproject.toml               # Project dependencies managed with uv
├── .env                         # API keys (not committed to version control)
└── README.md
```

---

## Prerequisites & Setup

### 1. Clone and Install Dependencies
This project uses [`uv`](https://docs.astral.sh/uv/) for fast Python dependency management:

```bash
git clone <your-repo-url>
cd tech-sage-explainer
uv sync
```

*(Key packages include `openai`, `requests`, `beautifulsoup4`, `ddgs`, `python-dotenv`, and `ipython`.)*

### 2. Configure Environment Variables
Create a `.env` file in the project root and add your OpenAI API key:

```env
OPENAI_API_KEY=sk-your-openai-api-key-here
```

### 3. (Optional) Set Up Local Models with Ollama
To run explanations locally with zero API costs:

1. Install and start [Ollama](https://ollama.com/).
2. Pull the local model:
   ```bash
   ollama pull llama3.2
   ```
3. Verify the model is available:
   ```bash
   ollama list
   ```

---

## Usage

Open `tech_sage_explainer.ipynb` and run the cells using either the cloud OpenAI client or your local Ollama client:

```python
from openai import OpenAI

# Cloud OpenAI client
openai_client = OpenAI()

# Local Ollama client
ollama_client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama",
)

question = """
Please explain what this code does and why someone would write it this way:

yield from {book.get("author") for book in books if book.get("author")}
"""

# Run with OpenAI (gpt-4o-mini)
run_explainer(question, openai_client, "gpt-4o-mini")

# Or run locally with Ollama (llama3.2)
run_explainer(question, ollama_client, "llama3.2")
```

### Example Output Structure
Every response is rendered directly in Markdown with:
1. **Core Concept:** High-level summary in plain English.
2. **How It Works:** Step-by-step breakdown of the underlying mechanics.
3. **Practical Example:** Runnable, syntax-highlighted code snippet.
4. **Common Pitfalls & Key Takeaways:** Edge cases and engineering trade-offs.
5. **Reference Source:** Direct clickable link to the scraped documentation page.

---

## Model Comparison Notes

Testing identical multi-part technical questions across both backends highlights key trade-offs in LLM engineering:
* **`gpt-4o-mini`:** Consistently generates sharper search queries, answers every sub-part of complex prompts, ignores unrelated noise in scraped pages, and produces accurate, runnable code examples.
* **`llama3.2` (3B local):** Fast and completely private/free to run on local hardware, though smaller parameter counts can occasionally latch onto irrelevant sections of scraped pages or miss secondary sub-questions.
