# data_loader.py
from pathlib import Path
import pandas as pd
import pdfplumber
from docx import Document
from typing import Tuple, Dict, Optional

def load_csv(path: str) -> Tuple[pd.DataFrame, Dict]:
    df = pd.read_csv(path)
    return df, {"source": path, "format": "csv", "shape": df.shape}

def load_excel(path: str) -> Tuple[pd.DataFrame, Dict]:
    xls = pd.ExcelFile(path)
    sheet = xls.sheet_names[0]
    df = pd.read_excel(xls, sheet_name=sheet)
    return df, {"source": path, "format": "excel", "sheet": sheet, "shape": df.shape}

def extract_text_from_pdf(path: str) -> str:
    texts = []
    with pdfplumber.open(path) as pdf:
        for p in pdf.pages:
            texts.append(p.extract_text() or "")
    return "\n".join(texts)

def try_extract_table_from_pdf(path: str):
    with pdfplumber.open(path) as pdf:
        for p in pdf.pages:
            tables = p.extract_tables()
            if tables:
                for t in tables:
                    rows = [row for row in t if any(cell is not None and cell != "" for cell in row)]
                    if len(rows) >= 2:
                        header = rows[0]
                        data = rows[1:]
                        import pandas as pd
                        df = pd.DataFrame(data, columns=header)
                        return df
    return None

def load_docx(path: str):
    doc = Document(path)
    text = "\n".join([p.text for p in doc.paragraphs if p.text and p.text.strip()])
    tables = []
    for table in doc.tables:
        rows = []
        for r in table.rows:
            rows.append([c.text for c in r.cells])
        if len(rows) >= 2:
            header = rows[0]
            df = pd.DataFrame(rows[1:], columns=header)
            tables.append(df)
    if tables:
        return tables[0], {"source": path, "format": "docx", "text": text}
    return None, {"source": path, "format": "docx", "text": text}

def load_input(path: str):
    p = Path(path)
    ext = p.suffix.lower()
    if ext == ".csv":
        return load_csv(str(p))
    if ext in [".xls", ".xlsx"]:
        return load_excel(str(p))
    if ext == ".pdf":
        table = try_extract_table_from_pdf(str(p))
        if table is not None:
            return table, {"source": str(p), "format": "pdf", "extracted_table": True, "shape": table.shape}
        text = extract_text_from_pdf(str(p))
        return None, {"source": str(p), "format": "pdf", "text": text}
    if ext == ".docx":
        return load_docx(str(p))
    raise ValueError(f"Unsupported file: {path}")
