import sys
from pathlib import Path

import pdfplumber

path = Path(sys.argv[1])
rows_out: list[str] = []

with pdfplumber.open(path) as pdf:
    for pi, page in enumerate(pdf.pages):
        for ti, table in enumerate(page.extract_tables() or []):
            for row in table:
                if not row or len(row) < 5:
                    continue
                if row[0] and "Date" in str(row[0]):
                    continue
                if row[0] and row[4] and ("Rs." in str(row[4])):
                    rows_out.append(f"page{pi+1} t{ti}: {row}")

Path(sys.argv[2]).write_text("\n".join(rows_out), encoding="utf-8")
print(len(rows_out), "rows")
