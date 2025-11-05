# main.py
import argparse
import json
import os
import pandas as pd
from data_loader import load_input
from agents import make_team, run_team_sync
from report_generator import create_pdf_report

def summarize_df(df: pd.DataFrame):
    if df is None:
        return {"note": "No structured table detected."}
    res = {
        "shape": df.shape,
        "columns": df.columns.tolist(),
        "dtypes": {c: str(df[c].dtype) for c in df.columns},
        "missing": {c: int(df[c].isna().sum()) for c in df.columns},
        "sample": df.head(5).to_dict(orient="records")
    }
    numeric = df.select_dtypes(include=["number"])
    if not numeric.empty:
        res["numeric_summary"] = numeric.describe().to_dict()
    return res

def build_dataset_payload(input_paths):
    dfs = []
    key_tables = {}
    meta = {}
    combined_text_parts = []
    for p in input_paths:
        obj, m = load_input(p)
        meta = m
        if isinstance(obj, pd.DataFrame):
            dfs.append(obj)
            key_tables[os.path.basename(p)] = obj
            combined_text_parts.append(f"Table from {p}:\n{obj.head(10).to_string(index=False)}")
        else:
            # textual file (pdf text or docx text)
            combined_text_parts.append(f"Text from {p}:\n{m.get('text','')}")
    df_main = dfs[0] if dfs else None
    return df_main, key_tables, meta, "\n\n".join(combined_text_parts)

def main(args):
    input_paths = args.inputs
    df_main, key_tables, meta, combined_text = build_dataset_payload(input_paths)
    summary = summarize_df(df_main)
    summary_json = json.dumps(summary, indent=2)

    # Prepare prompt / payload for agents
    prompt = (
        "You are a multi-agent finance analysis pipeline. The dataset summary is below.\n\n"
        f"{summary_json}\n\n"
        "Additionally, here is extracted textual content from inputs:\n\n"
        f"{combined_text}\n\n"
        "Task: Data Analyst -> Risk Evaluator -> Market Strategist. Produce structured outputs for each agent and a final consolidated report."
    )

    print("Creating Agno team (Groq+LangChain)...")
    team = make_team()
    print("Running team (will call Groq via LangChain)...")
    resp = run_team_sync(team, prompt, stream=False)

    final_text = getattr(resp, "content", str(resp))
    # Agno Team with show_members_responses may include members' outputs in different structure; keep final_text as fallback.

    output_pdf = args.output or "final_financial_report.pdf"
    create_pdf_report(output_pdf, meta, df_main, final_text, "", "", key_tables)
    print(f"PDF generated: {output_pdf}")
    print("\n--- Team Output (truncated) ---\n")
    print(final_text[:4000])

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--inputs", nargs="+", required=False, default=["data/sample.csv","data/sample.xlsx","data/sample.pdf","data/sample.docx"], help="input paths")
    parser.add_argument("--output", default="final_financial_report.pdf")
    args = parser.parse_args()
    main(args)
