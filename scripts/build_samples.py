"""Original synthetic fixtures, explicitly separate from CUAD benchmark data."""

import json
from pathlib import Path

from app.extraction import extract
from app.parsing import parse
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parents[1]
PAGES = [
    [
        "SERVICES AGREEMENT",
        "Synthetic example. Not a real agreement.",
        "",
        "1. PARTIES",
        "Northstar Studio Ltd. and Fieldwork Labs Inc. enter into this agreement.",
        "",
        "2. EFFECTIVE DATE",
        "This Agreement is effective as of January 15, 2026.",
        "",
        "3. SERVICES",
        "Fieldwork will prepare a monthly research report for Northstar.",
        "",
        "4. GOVERNING LAW",
        "This Agreement shall be governed by the laws of the State of New York.",
    ],
    [
        "SERVICES AGREEMENT / CONTINUED",
        "Synthetic example. Not a real agreement.",
        "",
        "5. TERM",
        "The initial term expires on January 14, 2027.",
        "",
        "6. RENEWAL",
        "This Agreement will automatically renew for successive one-year terms.",
        "",
        "7. AUDIT",
        "Northstar may audit the service records on ten business days written notice.",
        "",
        "8. TERMINATION",
        "Either party may terminate for convenience on thirty days written notice.",
        "",
        "End of synthetic sample.",
    ],
]


def build():
    folder = ROOT / "apps/web/public/samples"
    folder.mkdir(parents=True, exist_ok=True)
    pdf = folder / "contract.pdf"
    canvas = Canvas(str(pdf), pagesize=A4, invariant=1)
    canvas.setTitle("Synthetic Services Agreement")
    for i, lines in enumerate(PAGES):
        canvas.setFillColorRGB(0.13, 0.16, 0.19)
        canvas.setFont("Helvetica-Bold", 16)
        canvas.drawString(55, 785, lines[0])
        canvas.setFont("Helvetica", 10)
        for j, line in enumerate(lines[1:]):
            canvas.drawString(55, 755 - j * 25, line)
        canvas.drawString(55, 45, f"Synthetic fixture / page {i + 1}")
        canvas.showPage()
    canvas.save()
    doc = parse(pdf, "synthetic-services-v1", pdf.name)
    results = extract(doc)
    (folder / "contract.json").write_text(
        json.dumps({**doc.model_dump(), "results": [r.model_dump() for r in results]}, indent=2),
        encoding="utf-8",
    )
    print(
        f"Generated {len(doc.pages)} pages; {sum(bool(r.values) for r in results)} evidence-backed categories"
    )


if __name__ == "__main__":
    build()
