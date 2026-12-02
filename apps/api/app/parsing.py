"""Local PDF parsers. No network fetches or remote OCR."""

import hashlib
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import Protocol

from pypdf import PdfReader

from .schemas import Block, CanonicalDocument, Page

MAX_BYTES = 20 * 1024 * 1024
MAX_PAGES = 100


def parse_isolated(path: Path, document_id: str, filename: str, strategy: str = "auto") -> CanonicalDocument:
    """A hung parser cannot occupy a worker forever. OS memory isolation is still required for hostile files."""
    try:
        result = subprocess.run(
            [sys.executable, "-X", "utf8", "-m", "app.parse_cli", str(path), document_id, filename, strategy],
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=120,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError("PDF parsing exceeded the 120-second subprocess deadline") from exc
    if result.returncode:
        # Do not copy arbitrary third-party stderr or document text into public errors.
        if "Docling is not installed" in result.stderr:
            raise RuntimeError(
                "Docling is not installed; install the layout extra and local OCR dependencies"
            )
        raise ValueError("PDF parser failed; unsupported layout or unavailable local OCR dependency")
    return CanonicalDocument.model_validate_json(result.stdout)


def inspect_pdf(data: bytes) -> PdfReader:
    from io import BytesIO

    if not data or len(data) > MAX_BYTES:
        raise ValueError("PDF must be between 1 byte and 20 MiB")
    if not data.startswith(b"%PDF-"):
        raise ValueError("Invalid PDF signature")
    try:
        reader = PdfReader(BytesIO(data), strict=True)
        if reader.is_encrypted:
            raise ValueError("Encrypted PDFs are unsupported")
        if not 1 <= len(reader.pages) <= MAX_PAGES:
            raise ValueError("PDF must have 1–100 pages")
        return reader
    except Exception as exc:
        raise ValueError("Invalid, encrypted or unsupported PDF") from exc


def page(number: int, text: str, ocr: bool = False) -> Page:
    blocks = []
    for i, match in enumerate(re.finditer(r"[^\n]+(?:\n(?!\n)[^\n]+)*", text)):
        value = match.group()
        blocks.append(
            Block(
                id=f"p{number}-b{i}",
                text=value,
                start=match.start(),
                end=match.end(),
                kind="heading" if len(value) < 100 and value.isupper() else "paragraph",
            )
        )
    return Page(number=number, text=text, blocks=blocks, ocr=ocr)


class Parser(Protocol):
    def parse(self, path: Path, document_id: str, filename: str) -> CanonicalDocument: ...


class NativeParser:
    def parse(self, path: Path, document_id: str, filename: str) -> CanonicalDocument:
        started = time.perf_counter()
        data = path.read_bytes()
        reader = inspect_pdf(data)
        pages = [page(i + 1, p.extract_text() or "") for i, p in enumerate(reader.pages)]
        return CanonicalDocument(
            id=document_id,
            filename=filename,
            checksum=hashlib.sha256(data).hexdigest(),
            pages=pages,
            parser="pypdf",
            route_reason="native text inspection",
            duration_seconds=time.perf_counter() - started,
        )


class DoclingParser:
    def parse(self, path: Path, document_id: str, filename: str) -> CanonicalDocument:
        # Optional dependencies imported only when the layout route is selected.
        try:
            from docling.datamodel.base_models import InputFormat
            from docling.datamodel.pipeline_options import PdfPipelineOptions, TesseractCliOcrOptions
            from docling.document_converter import DocumentConverter, PdfFormatOption
        except ImportError as exc:
            raise RuntimeError("Docling is not installed; install the layout extra with Python 3.12") from exc
        started = time.perf_counter()
        options = PdfPipelineOptions(do_ocr=True, do_table_structure=True)
        options.ocr_options = TesseractCliOcrOptions(force_full_page_ocr=False, lang=["eng"])
        converter = DocumentConverter(
            format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=options)}
        )
        result = converter.convert(path).document
        native = NativeParser().parse(path, document_id, filename)
        collected: dict[int, list[str]] = {p.number: [] for p in native.pages}
        for item, _level in result.iterate_items():
            text = getattr(item, "text", "")
            if not text and hasattr(item, "export_to_markdown"):
                text = item.export_to_markdown(doc=result)
            for number in dict.fromkeys(prov.page_no for prov in getattr(item, "prov", [])):
                if text and number in collected:
                    collected[number].append(text)
        native.pages = [
            page(p.number, "\n\n".join(collected[p.number]) or p.text, ocr=len(p.text.strip()) < 40)
            for p in native.pages
        ]
        native.parser = "docling+tesseract"
        native.route_reason = "explicit layout override or sparse native page"
        native.warnings.append("Geometry omitted: canonical block offsets refer to reconstructed page text")
        native.duration_seconds = time.perf_counter() - started
        return native


def parse(path: Path, document_id: str, filename: str, strategy: str = "auto") -> CanonicalDocument:
    native = NativeParser().parse(path, document_id, filename)
    sparse = [p.number for p in native.pages if len(p.text.strip()) < 40]
    if strategy == "docling" or (strategy == "auto" and sparse):
        return DoclingParser().parse(path, document_id, filename)
    if sparse:
        native.warnings.append(f"Sparse pages {sparse}; explicit native override bypassed OCR")
    native.route_reason = "native override" if strategy == "pypdf" else "all pages contain native text"
    return native
