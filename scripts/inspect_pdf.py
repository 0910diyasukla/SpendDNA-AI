import sys
from pathlib import Path

import pdfplumber

path = Path(sys.argv[1])
out = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("inspect_output.txt")
lines: list[str] = []

with pdfplumber.open(path) as pdf:
    lines.append(f"pages {len(pdf.pages)}")
    for i, page in enumerate(pdf.pages[:4]):
        lines.append(f"\n--- page {i + 1} ---")
        lines.append(page.extract_text() or "")
        tables = page.extract_tables()
        lines.append(f"tables: {len(tables)}")
        for ti, table in enumerate(tables[:2]):
            lines.append(f"table {ti} ({len(table)} rows):")
            for row in table[:12]:
                lines.append(str(row))

out.write_text("\n".join(lines), encoding="utf-8")
print(f"wrote {out}")
