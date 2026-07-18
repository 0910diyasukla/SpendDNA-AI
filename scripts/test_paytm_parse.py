import json
import sys
from pathlib import Path

from app.parser.extract import extract_transactions_from_pdf

path = Path(sys.argv[1])
rows = extract_transactions_from_pdf(path)
debits = sum(abs(r["amount"]) for r in rows if r["amount"] < 0)
credits = sum(r["amount"] for r in rows if r["amount"] > 0)
summary = {
    "count": len(rows),
    "total_debits": round(debits, 2),
    "total_credits": round(credits, 2),
    "sample": rows[:5],
    "last": rows[-3:],
}
Path(sys.argv[2]).write_text(json.dumps(summary, indent=2), encoding="utf-8")
print(json.dumps({"count": len(rows), "debits": debits, "credits": credits}))
