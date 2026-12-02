"""Raster-only and mixed fixtures from the original synthetic contract; no restricted content."""

from pathlib import Path

import pypdfium2
from pypdf import PdfReader, PdfWriter
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas

folder = Path("data/fixtures/synthetic")
folder.mkdir(parents=True, exist_ok=True)
source = Path("apps/web/public/samples/contract.pdf")
document = pypdfium2.PdfDocument(str(source))
scanned = folder / "scanned-contract.pdf"
canvas = Canvas(str(scanned), pagesize=(595.2756, 841.8898), invariant=1)
for p in document:
    image = p.render(scale=2.5).to_pil()
    canvas.drawImage(ImageReader(image), 0, 0, width=595.2756, height=841.8898)
    canvas.showPage()
canvas.save()
writer = PdfWriter()
writer.add_page(PdfReader(source).pages[0])
writer.add_page(PdfReader(scanned).pages[1])
with (folder / "mixed-contract.pdf").open("wb") as stream:
    writer.write(stream)
print("Created two-page scanned and mixed synthetic contracts")

# Original synthetic ruled table for actual layout/cell verification.
table_path = folder / "table-contract.pdf"
c = Canvas(str(table_path), invariant=1)
c.setFont("Helvetica-Bold", 18)
c.drawString(55, 780, "SYNTHETIC SERVICES SCHEDULE")
c.setFont("Helvetica", 11)
c.drawString(55, 750, "Synthetic fixture. No real contract or personal data.")
xs, ys = [55, 260, 420, 540], [700, 660, 620, 580, 540]
for x in xs:
    c.line(x, 540, x, 700)
for y in ys:
    c.line(55, y, 540, y)
for i, row in enumerate(
    [
        ["Service", "Frequency", "Fee"],
        ["Research", "Monthly", "100"],
        ["Review", "Quarterly", "200"],
        ["Support", "Annual", "300"],
    ]
):
    for j, text in enumerate(row):
        c.drawString(xs[j] + 8, ys[i] - 25, text)
c.save()
