# Agno Multi-Agent Finance Demo

This demo builds a 3-agent financial analysis pipeline using **Agno**.

## Features
- Accepts CSV / Excel / PDF / DOCX inputs (table extraction & text extraction)
- Uses Agno `Team` (coordinate mode) to orchestrate three agents:
  - Data Analyst
  - Risk Evaluator
  - Market Strategist
- Produces a consolidated PDF report with charts, tables and textual summaries.

## Groq (Llama) via LangChain setup

This repo is configured to run agents with **Groq Llama** accessed via **LangChain**.

Install dependencies:
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

