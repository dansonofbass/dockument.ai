from typing import Protocol

from ..schemas import CanonicalDocument, Extraction


class DocumentProcessor(Protocol):
    document_type: str

    def process(self, document: CanonicalDocument) -> list[Extraction]: ...


FEATURES = {"contracts": True, "forms": False, "invoices": False, "automation": False}
# Form key/value relations and invoice line items will use their own versioned result
# schemas, consuming the shared canonical pages, blocks, provenance and tables.
