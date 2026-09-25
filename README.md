# Multi-Agent AI Software Requirement Analysis System

An AI-powered multi-agent system that transforms **raw software requirements** — from SRS documents or natural-language specifications — into a structured **software engineering analysis report**.

The system uses a sequential team of specialized AI agents to extract requirements, refine them, make architecture and planning decisions, and produce a professional report in **Markdown and PDF**.

Built with **CrewAI, Streamlit, and LLMs**, with support for both **local Ollama models** and **Groq**.

---

## Overview

Turning an unstructured requirements document into an actionable software plan usually involves several stages of analysis.

This project automates that workflow through a **four-agent pipeline**, where each agent focuses on a specific stage of requirements engineering.

```text
                    Requirement Document
                            │
                            ▼
                    ┌─────────────────┐
                    │ Extractor Agent │
                    │                 │
                    │ Requirements   │
                    │ extraction     │
                    └────────┬────────┘
                             │
                             ▼
                   ┌──────────────────┐
                   │ Summarizer Agent │
                   │                  │
                   │ Refinement       │
                   │ Use Cases        │
                   │ Acceptance       │
                   │ Criteria         │
                   └─────────┬────────┘
                             │
                             ▼
                    ┌─────────────────┐
                    │ Decision Agent  │
                    │                 │
                    │ Architecture   │
                    │ Planning       │
                    │ Technology     │
                    │ Story Points   │
                    └────────┬────────┘
                             │
                             ▼
                  ┌────────────────────┐
                  │ Documentation Agent│
                  │                    │
                  │ Structured Report │
                  └─────────┬──────────┘
                            │
                   ┌────────┴────────┐
                   ▼                 ▼
                Markdown            PDF
```

Each stage passes **structured data** to the next agent rather than relying entirely on free-form text.

---

## Key Features

### Multi-Agent Requirements Pipeline

The system uses four specialized agents:

| Agent                   | Responsibility                                                                                                                             |
| ----------------------- | ------------------------------------------------------------------------------------------------------------------------------------------ |
| **Extractor Agent**     | Extracts functional and non-functional requirements from the source document                                                               |
| **Summarizer Agent**    | Cleans and deduplicates requirements, then generates use cases and acceptance criteria                                                     |
| **Decision Agent**      | Produces architecture decisions, technology recommendations, project planning, and story points while preserving the analyzed requirements |
| **Documentation Agent** | Converts the final structured analysis into a consistently formatted engineering report                                                    |

### Structured Agent Communication

Agent outputs are validated against predefined **JSON schemas** before being passed downstream.

When an agent produces invalid JSON, the system can automatically retry the generation rather than allowing malformed data to propagate through the pipeline.

### Multiple LLM Providers

The application supports:

* **Ollama** for local inference
* **Groq** for cloud-based inference

The provider can be selected directly from the Streamlit interface.

### Document Processing

Requirement documents can be supplied as:

* `.txt`
* `.pdf`
* `.docx`

### Professional Report Generation

The final analysis can be exported as:

* **Markdown**
* **PDF**

The PDF renderer supports common report formatting such as:

* headings
* bold text
* bullet lists
* numbered lists

### Interactive UI

The Streamlit interface provides:

* model-provider selection
* document upload
* company/project profile input
* pipeline progress
* generated report preview
* PDF download

---

## Report Contents

The generated report follows a fixed structure:

```text
1. Project Overview
2. Functional Requirements
3. Non-Functional Requirements
4. Use Cases
5. Architecture Decisions
6. Technology Stack
7. Project Management Plan
8. Sprint Plan
9. Risks and Missing Requirements
10. Story Points
```

This keeps the output consistent and makes the generated reports easier to review and compare.

---

## Project Structure

```text
Project/
│
├── agents/
│   └── Agent definitions and prompts
│
├── crew/
│   └── Multi-agent pipeline orchestration
│
├── schemas/
│   └── JSON schemas for structured agent outputs
│
├── tools/
│   ├── Document parsing
│   ├── Text chunking
│   ├── Schema validation
│   ├── PDF generation
│   └── LLM provider factory
│
├── ui/
│   └── Streamlit application
│
├── sample_docs/
│   └── Example requirement documents
│
├── outputs/
│   └── Generated reports
│
├── main.py
│   └── Optional CLI entry point
│
├── requirements.txt
├── .env.example
└── README.md
```

---

## Tech Stack

| Area                  | Technology               |
| --------------------- | ------------------------ |
| Language              | Python                   |
| Multi-Agent Framework | CrewAI                   |
| UI                    | Streamlit                |
| LLM Abstraction       | LiteLLM via CrewAI       |
| Local LLMs            | Ollama                   |
| Cloud LLMs            | Groq                     |
| PDF Generation        | ReportLab                |
| Schema Validation     | jsonschema               |
| PDF Parsing           | pdfplumber               |
| DOCX Parsing          | python-docx              |
| Text Chunking         | langchain-text-splitters |

---

## Requirements

* **Python 3.10+**
* Python **3.11+ recommended**
* At least one supported LLM provider:

  * Ollama
  * Groq

---

## Installation

Clone the repository and enter the project directory:

```bash
git clone <repository-url>
cd Project
```

Create and activate a virtual environment:

```bash
python -m venv .venv
```

### Windows

```powershell
.venv\Scripts\Activate.ps1
```

### macOS / Linux

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

---

## Configuration

Create your environment file:

```bash
cp .env.example .env
```

Then configure the LLM provider you want to use.

### Groq

```env
GROQ_API_KEY=your_api_key
GROQ_MODEL=your_model
```

`GROQ_MODEL` is optional when a default model is configured by the application.

### Ollama

```env
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=ollama/llama3.1:8b
```

The Streamlit application allows the provider to be selected at runtime.

---

## Running the Application

### Streamlit UI

Start the application with:

```bash
streamlit run ui/streamlit_app.py
```

Then:

1. Select **Ollama** or **Groq**.
2. Upload one or more requirement documents.
3. Enter the relevant company/project information.
4. Start the analysis.
5. Review the generated report.
6. Download the resulting PDF.

---

## CLI

A command-line entry point is also available:

```bash
python main.py
```

Generated files are written to:

```text
outputs/
├── final_report.txt
└── final_report.pdf
```

---

## Example Workflow

A typical analysis looks like this:

```text
SRS / Requirements Document
            │
            ▼
      Document Parsing
            │
            ▼
     Extract Requirements
            │
            ▼
    Refine + Deduplicate
            │
            ├── Use Cases
            └── Acceptance Criteria
            │
            ▼
   Architecture + Planning
            │
            ├── Architecture
            ├── Technology Stack
            ├── Sprint Plan
            ├── Risks
            └── Story Points
            │
            ▼
     Structured Report
            │
       ┌────┴────┐
       ▼         ▼
   Markdown      PDF
```

---

## Validation & Reliability

Because the agents exchange structured information, every major handoff can be validated against a predefined JSON schema.

```text
Agent Output
     ↓
JSON Parsing
     ↓
Schema Validation
     │
 ┌───┴────┐
 │        │
Valid    Invalid
 │        │
 ▼        ▼
Next     Retry
Agent
```

This helps prevent malformed agent responses from breaking downstream stages.

---

## Troubleshooting

### Ollama connection refused

Make sure Ollama is running:

```bash
ollama serve
```

Then pull the configured model:

```bash
ollama pull llama3.1:8b
```

Alternatively, switch the provider to **Groq** and configure `GROQ_API_KEY`.

### Invalid JSON from an agent

The pipeline includes validation and retry handling, but some models may still struggle with strict structured output.

Try:

* running the analysis again
* using a more capable model
* providing a clearer requirement document
* reducing ambiguous or incomplete requirements

### Dependency errors

Recreate the virtual environment and reinstall dependencies:

```bash
python -m venv .venv
pip install -r requirements.txt
```

---

## Why a Multi-Agent Approach?

Requirements analysis combines several distinct tasks: extraction, refinement, interpretation, planning, and documentation.

Instead of asking a single LLM to perform all of these tasks at once, this system separates them into **specialized agents with explicit responsibilities and structured handoffs**.

That makes the workflow easier to inspect, validate, and extend while keeping the final report format consistent.

---

## License

Add an appropriate license before publishing the project publicly.
