# Letter of Methodology (LOM)

## Objective
Implement a multi-agent finance analysis pipeline using Agno. The system ingests CSV/XLSX/PDF/DOCX, coordinates three specialist agents (Data Analyst, Risk Evaluator, Market Strategist) and outputs a consolidated PDF report.

## Agent design
- **Data Analyst**: validates and summarizes structured inputs; detects date columns and numeric types; computes base indicators.
- **Risk Evaluator**: computes/estimates risk metrics (volatility, drawdown, Sharpe, VaR) and provides interpretation.
- **Market Strategist**: proposes 2–3 actionable strategies and allocation/operational suggestions given the data and risk findings.

## Coordination (Agno)
- Agents are Agent instances in a `Team(mode="coordinate")`.
- The Team leader orchestrates: call Data Analyst → pass to Risk Evaluator → pass to Market Strategist → synthesize final summary.
- We used Agno for state, conversation context, and structured coordination.

## Data handling
- `data_loader.py` reads CSV/Excel (pandas), extracts tables from PDF (pdfplumber), and reads docx (python-docx).
- Deterministic numeric processing (summary tables) done in Python; LLMs (Groq via LangChain) used for interpretation, reasoning, and text synthesis.

## Model backend
- Groq Llama accessed via LangChain provider (or langchain_groq). The repository supports multiple import fallbacks to work across environments.

## Report
- `report_generator.py` builds a PDF (ReportLab) with textual summaries, a sample chart (matplotlib), and key tables.

## Run & Reproducibility
- Set `GROQ_API_KEY` environment variable.
- `python main.py` runs end-to-end and produces `final_financial_report.pdf`.

## Notes & Limitations
- For critical numeric metrics (accounting, compliance), prefer deterministic Python computations rather than LLM estimates.
- PDF and DOCX table extraction is heuristic; production systems require robust parsers or manual verification.
