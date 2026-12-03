"""Local PDF parsers. No network fetches or remote OCR."""

import hashlib
import os
import re
import shutil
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
    except Exception as exc:
        raise ValueError(
            "Corrupt or unsupported PDF structure; export a valid unlocked PDF and retry"
        ) from exc
    if reader.is_encrypted:
        raise ValueError("Encrypted PDFs are unsupported; provide an authorized unlocked copy")
    if not 1 <= len(reader.pages) <= MAX_PAGES:
        raise ValueError(
            "PDF must have 1–100 pages; process an explicit bounded page group without discarding pages"
        )
    return reader


def page(number: int, text: str, ocr: bool = False) -> Page:
    blocks: list[Block] = []
    # Native PDF line offsets survive verbatim; split long lines only at real
    # character boundaries instead of assigning one source ID to an entire page.
    for match in re.finditer(r"[^\n]+", text):
        start = match.start()
        while start < match.end():
            end = min(start + 500, match.end())
            if end < match.end():
                boundary = text.rfind(" ", start + 250, end)
                if boundary > start:
                    end = boundary
            if text[start:end].strip():
                value = text[start:end]
                blocks.append(
                    Block(
                        id=f"p{number}-b{len(blocks)}",
                        text=value,
                        start=start,
                        end=end,
                        kind="heading" if len(value) < 100 and value.isupper() else "paragraph",
                    )
                )
            start = end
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
            from docling.datamodel.accelerator_options import AcceleratorOptions
            from docling.datamodel.base_models import InputFormat
            from docling.datamodel.object_detection_engine_options import (
                OnnxRuntimeObjectDetectionEngineOptions,
            )
            from docling.datamodel.pipeline_options import (
                PdfPipelineOptions,
                RapidOcrOptions,
                TesseractCliOcrOptions,
            )
            from docling.document_converter import DocumentConverter, PdfFormatOption
        except ImportError as exc:
            raise RuntimeError("Docling is not installed; install the layout extra with Python 3.12") from exc
        started = time.perf_counter()
        options = PdfPipelineOptions(
            do_ocr=True,
            do_table_structure=True,
            document_timeout=110,
            enable_remote_services=False,
            allow_external_plugins=False,
            accelerator_options=AcceleratorOptions(device="cpu", num_threads=2),
        )
        artifacts = Path(os.getenv("DOCLING_ARTIFACTS_PATH", ".cache/docling-models")).resolve()
        if not artifacts.exists():
            raise RuntimeError("Local Docling models are absent; run scripts/acquire_layout_models.py")
        options.artifacts_path = artifacts
        options.layout_options.engine_options = OnnxRuntimeObjectDetectionEngineOptions()  # type: ignore[attr-defined]
        options.ocr_options = RapidOcrOptions(
            backend="onnxruntime",
            lang=["iso:en"],
            scale=2.0,
            rapidocr_params={
                "EngineConfig.onnxruntime.intra_op_num_threads": 2,
                "EngineConfig.onnxruntime.inter_op_num_threads": 1,
            },
        )
        tesseract = os.getenv("TESSERACT_CMD") or shutil.which("tesseract")
        windows_tesseract = Path("C:/Program Files/Tesseract-OCR/tesseract.exe")
        if not tesseract and windows_tesseract.exists():
            tesseract = str(windows_tesseract)
        if tesseract:
            options.ocr_options = TesseractCliOcrOptions(lang=["eng"], tesseract_cmd=tesseract)
        converter = DocumentConverter(
            format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=options)}
        )
        result = converter.convert(path).document
        native = NativeParser().parse(path, document_id, filename)
        collected: dict[int, list[Block]] = {p.number: [] for p in native.pages}
        tables: dict[int, list[dict]] = {p.number: [] for p in native.pages}
        for item, _level in result.iterate_items():
            text = getattr(item, "text", "")
            if not text and hasattr(item, "export_to_markdown"):
                text = item.export_to_markdown(doc=result)
            for prov in getattr(item, "prov", []):
                number = prov.page_no
                if text and number in collected:
                    start = sum(len(b.text) + 2 for b in collected[number])
                    piece = text
                    if len(getattr(item, "prov", [])) > 1 and hasattr(item, "text"):
                        left, right = prov.charspan
                        piece = text[left:right]
                    if not piece:
                        continue
                    bbox = prov.bbox
                    collected[number].append(
                        Block(
                            id=f"p{number}-b{len(collected[number])}",
                            text=piece,
                            start=start,
                            end=start + len(piece),
                            kind=str(getattr(item, "label", "paragraph")),
                            bbox=[bbox.l, bbox.t, bbox.r, bbox.b],
                            bbox_origin=str(bbox.coord_origin.value),
                        )
                    )
                    if hasattr(item, "data") and "table" in str(getattr(item, "label", "")):
                        tables[number].append(item.data.model_dump(mode="json"))
        native.pages = []
        for p in NativeParser().parse(path, document_id, filename).pages:
            blocks = collected[p.number]
            parsed_page = result.pages.get(p.number)
            size = parsed_page.size if parsed_page else None
            native.pages.append(
                Page(
                    number=p.number,
                    text="\n\n".join(b.text for b in blocks) or p.text,
                    blocks=blocks or p.blocks,
                    ocr=len(p.text.strip()) < 40,
                    width=size.width if size else None,
                    height=size.height if size else None,
                    tables=tables[p.number],
                )
            )
        native.parser = "docling+tesseract" if tesseract else "docling+rapidocr-onnx"
        native.route_reason = "explicit layout override or sparse native page"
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
