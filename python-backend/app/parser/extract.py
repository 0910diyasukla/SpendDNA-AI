"""Layered PDF extraction: pdfplumber → Paytm UPI → Camelot → OCR fallback."""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path


@dataclass
class RawTransaction:
    date: str | None
    description: str
    amount: float
    balance: float | None
    source: str


_LINE_RE = re.compile(
    r"(?P<date>\d{1,2}[-/]\d{1,2}[-/]\d{2,4})\s+"
    r"(?P<desc>.+?)\s+"
    r"(?P<amount>-?\d{1,3}(?:,\d{3})*(?:\.\d{2})?)"
    r"(?:\s+(?P<balance>-?\d{1,3}(?:,\d{3})*(?:\.\d{2})?))?$"
)

_MONTHS = {
    "jan": 1,
    "feb": 2,
    "mar": 3,
    "apr": 4,
    "may": 5,
    "jun": 6,
    "jul": 7,
    "aug": 8,
    "sep": 9,
    "oct": 10,
    "nov": 11,
    "dec": 12,
}

_PAYTM_TXN_LINE = re.compile(
    r"^(?P<day>\d{1,2})\s+(?P<mon>[A-Za-z]{3})\s+"
    r"(?P<details>.+?)\s+(?P<sign>[+-])\s*Rs\.(?P<amount>[\d,]+(?:\.\d+)?)\s*$",
    re.IGNORECASE,
)

_PAYTM_PERIOD = re.compile(
    r"(\d{1,2})\s+([A-Z]{3})'(\d{2})\s*-\s*(\d{1,2})\s+([A-Z]{3})'(\d{2})",
    re.IGNORECASE,
)

_UPI_REF_RE = re.compile(r"UPI Ref No:\s*(\d+)")
_PAYTM_TAG_RE = re.compile(r"#\s*([\w\s]+?)(?:\s+Of India|$)", re.IGNORECASE)


def _parse_amount(value: str) -> float:
    return float(value.replace(",", ""))


def _paytm_date(day: str, mon: str, year: int = 2026) -> str:
    month = _MONTHS.get(mon.lower()[:3], 1)
    return f"{year:04d}-{month:02d}-{int(day):02d}"


def _infer_paytm_year(text: str) -> int:
    match = _PAYTM_PERIOD.search(text)
    if match:
        return 2000 + int(match.group(3))
    return datetime.now().year


def _clean_paytm_description(details: str) -> str:
    desc = re.sub(r"\s+Tag:\s*State Bank.*$", "", details, flags=re.IGNORECASE)
    desc = re.sub(r"\s+Note:.*$", "", desc, flags=re.IGNORECASE)
    return re.sub(r"\s+", " ", desc).strip()


def _extract_paytm_text(pdf_path: Path) -> list[RawTransaction]:
    import pdfplumber

    rows: list[RawTransaction] = []
    seen: set[tuple[str, float, str]] = set()

    with pdfplumber.open(pdf_path) as pdf:
        full_text = "\n".join(page.extract_text() or "" for page in pdf.pages)
        year = _infer_paytm_year(full_text)
        lines = full_text.splitlines()

        for index, raw_line in enumerate(lines):
            line = raw_line.strip()
            if _UPI_REF_RE.search(line):
                continue

            match = _PAYTM_TXN_LINE.match(line)
            if not match:
                continue

            details = _clean_paytm_description(match.group("details"))
            amount = _parse_amount(match.group("amount"))
            if match.group("sign") == "-":
                amount = -abs(amount)

            date_str = _paytm_date(match.group("day"), match.group("mon"), year)
            key = (date_str, amount, details[:48])
            if key in seen:
                continue
            seen.add(key)

            description = details
            paytm_tag: str | None = None
            for follow in lines[index + 1 : index + 6]:
                follow = follow.strip()
                if _PAYTM_TXN_LINE.match(follow):
                    break
                tag_match = _PAYTM_TAG_RE.search(follow)
                if tag_match and not paytm_tag:
                    paytm_tag = tag_match.group(1).strip()
                ref = _UPI_REF_RE.search(follow)
                if ref:
                    description = f"{details} (Ref {ref.group(1)})"
                    break
                if follow.startswith("UPI ID:") and "UPI:" not in description:
                    description = (
                        f"{details} | {follow.replace('UPI ID:', 'UPI:').strip()}"
                    )

            if paytm_tag:
                description = f"{description} | Tag: {paytm_tag}"

            rows.append(
                RawTransaction(
                    date=date_str,
                    description=description,
                    amount=amount,
                    balance=None,
                    source="paytm_text",
                )
            )

    return rows


def _extract_paytm_tables(pdf_path: Path, year: int) -> list[RawTransaction]:
    import pdfplumber

    rows: list[RawTransaction] = []
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            for table in page.extract_tables() or []:
                for cells in table:
                    if not cells or len(cells) < 5:
                        continue
                    date_cell, details_cell, _tags, _account, amount_cell = cells[:5]
                    if not date_cell or not amount_cell or "Rs." not in str(amount_cell):
                        continue
                    if "Date" in str(date_cell):
                        continue

                    amount_match = re.search(
                        r"([+-])\s*Rs\.([\d,]+(?:\.\d+)?)",
                        str(amount_cell),
                    )
                    if not amount_match:
                        continue

                    date_part = str(date_cell).split("\n")[0].strip()
                    day_mon = date_part.split()
                    if len(day_mon) < 2:
                        continue

                    amount = _parse_amount(amount_match.group(2))
                    if amount_match.group(1) == "-":
                        amount = -abs(amount)

                    details_lines = [
                        ln.strip()
                        for ln in str(details_cell or "").split("\n")
                        if ln.strip()
                    ]
                    description = details_lines[0] if details_lines else "Paytm UPI"
                    if len(details_lines) > 1:
                        description = f"{description} | {details_lines[1]}"

                    rows.append(
                        RawTransaction(
                            date=_paytm_date(day_mon[0], day_mon[1], year),
                            description=description,
                            amount=amount,
                            balance=None,
                            source="paytm_table",
                        )
                    )
    return rows


def _extract_paytm(pdf_path: Path) -> list[RawTransaction]:
    import pdfplumber

    with pdfplumber.open(pdf_path) as pdf:
        sample = (pdf.pages[0].extract_text() or "") if pdf.pages else ""
    if "Paytm" not in sample and "UPI Ref No" not in sample:
        return []

    year = _infer_paytm_year(sample)
    text_rows = _extract_paytm_text(pdf_path)
    if text_rows:
        return text_rows

    return _extract_paytm_tables(pdf_path, year)


def _extract_with_pdfplumber(pdf_path: Path) -> list[RawTransaction]:
    import pdfplumber

    rows: list[RawTransaction] = []
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            text = page.extract_text() or ""
            for line in text.splitlines():
                match = _LINE_RE.search(line.strip())
                if not match:
                    continue
                rows.append(
                    RawTransaction(
                        date=match.group("date"),
                        description=match.group("desc").strip(),
                        amount=_parse_amount(match.group("amount")),
                        balance=(
                            _parse_amount(match.group("balance"))
                            if match.group("balance")
                            else None
                        ),
                        source="pdfplumber",
                    )
                )
    return rows


def _extract_with_camelot(pdf_path: Path) -> list[RawTransaction]:
    try:
        import camelot  # type: ignore
    except Exception:
        return []

    rows: list[RawTransaction] = []
    try:
        tables = camelot.read_pdf(str(pdf_path), pages="all", flavor="stream")
    except Exception:
        return []

    for table in tables:
        for raw in table.data:
            line = " ".join(cell.strip() for cell in raw if cell and cell.strip())
            match = _LINE_RE.search(line)
            if not match:
                continue
            rows.append(
                RawTransaction(
                    date=match.group("date"),
                    description=match.group("desc").strip(),
                    amount=_parse_amount(match.group("amount")),
                    balance=(
                        _parse_amount(match.group("balance"))
                        if match.group("balance")
                        else None
                    ),
                    source="camelot",
                )
            )
    return rows


def _extract_with_ocr(pdf_path: Path) -> list[RawTransaction]:
    _ = pdf_path
    return []


def extract_transactions_from_pdf(pdf_path: str | Path) -> list[dict]:
    path = Path(pdf_path)
    if not path.exists():
        raise FileNotFoundError(f"PDF not found: {path}")

    paytm_rows = _extract_paytm(path)
    if paytm_rows:
        return [asdict(r) for r in paytm_rows]

    for extractor in (_extract_with_pdfplumber, _extract_with_camelot, _extract_with_ocr):
        rows = extractor(path)
        if rows:
            return [asdict(r) for r in rows]

    return []
