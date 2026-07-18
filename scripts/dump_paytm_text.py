import re
import sys
from pathlib import Path

import pdfplumber

path = Path(sys.argv[1])
text = []
with pdfplumber.open(path) as pdf:
    for page in pdf.pages:
        text.append(page.extract_text() or "")

full = "\n".join(text)
Path(sys.argv[2]).write_text(full, encoding="utf-8")

# quick count of amount lines
amounts = re.findall(r"[+-]\s*Rs\.[\d,]+", full)
print("amount markers", len(amounts))
