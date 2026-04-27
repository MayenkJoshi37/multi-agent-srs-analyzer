# Multi-Agent AI Software Requirement Analysis System

A multi-agent system that turns raw requirement documents (SRS or natural language) into a structured, professional **software engineering report** (Markdown + PDF) using **CrewAI**, **Streamlit**, and LLMs (**Ollama** or **Groq**).

## Key Features

- **4-agent pipeline** (sequential):
  - **Extractor Agent** → extracts structured requirements (JSON)
  - **Summarizer Agent** → cleans/deduplicates + generates use cases + acceptance criteria (JSON)
  - **Decision Agent** → architecture + planning + story points while preserving requirements/use cases (JSON)
  - **Documentation Agent** → produces a **strictly structured Markdown report**
- **Schema validation + auto-retry** between agents to keep JSON output correct
- **PDF rendering** with support for headings, bold, bullets, and numbered lists
- **Streamlit UI** with progress steps and a **model toggle** (Ollama default, Groq optional)

## Project Structure

```
Project/
  agents/                  # Agent definitions and prompts
  crew/                    # Pipeline orchestration
  schemas/                 # JSON schemas used for validation
  tools/                   # Parsing, chunking, validation, PDF generation, LLM factory
  ui/                      # Streamlit application
  sample_docs/             # Example SRS inputs
  outputs/                 # Generated outputs (report txt + pdf)
  main.py                  # CLI runner (optional)
  requirements.txt
  .env.example
```

## Requirements

- Python 3.10+ (recommended: 3.11+)
- One LLM provider:
  - **Ollama** (local, default)
  - **Groq** (cloud API)

## Installation

From the `Project/` directory:

```bash
pip install -r requirements.txt
```

## Configuration

Copy the example env file and edit as needed:

```bash
cp .env.example .env
```

### Environment Variables

- **Groq**
  - `GROQ_API_KEY` (required if using Groq)
  - `GROQ_MODEL` (optional)
- **Ollama**
  - `OLLAMA_BASE_URL` (optional, default: `http://localhost:11434`)
  - `OLLAMA_MODEL` (optional, default: `ollama/llama3.1:8b`)

> The Streamlit UI lets you select **Ollama** or **Groq** at runtime.

## Running (Streamlit UI)

From `Project/`:

```bash
streamlit run ui/streamlit_app.py
```

Then:
- Select **Model Provider** (Ollama / Groq)
- Upload one or more requirement documents
- Fill in company profile fields
- Click **Run Analysis**
- Download the generated PDF

### Supported Input Formats

- `.txt`
- `.pdf`
- `.docx`

## Running (CLI) — Optional

From `Project/`:

```bash
python main.py
```

Outputs are written to:
- `outputs/final_report.txt`
- `outputs/final_report.pdf`

## Output Sections

The report is generated with strict sections in this order:
- Project Overview
- Functional Requirements
- Non-Functional Requirements
- Use Cases
- Architecture Decisions
- Technology Stack
- Project Management Plan
- Sprint Plan
- Risks and Missing Requirements
- Story Points

## Troubleshooting

### Ollama connection refused

- Start Ollama:

```bash
ollama serve
```

- Pull a model if needed:

```bash
ollama pull llama3.1:8b
```

Or switch the UI dropdown to **Groq** and set `GROQ_API_KEY`.

### “Analysis failed: Invalid JSON …”

This usually means the model returned malformed JSON. Try again, or use a clearer input document / a more capable model.

## Tech Stack

- Python
- CrewAI
- Streamlit
- LiteLLM (via CrewAI)
- ReportLab (PDF generation)
- jsonschema (schema validation)
- pdfplumber / python-docx (document parsing)
- langchain-text-splitters (chunking)

## License

Add a license of your choice (MIT/Apache-2.0/etc.) before publishing publicly.
