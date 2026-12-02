# License and attribution strategy

Original project code and synthetic fixtures are MIT licensed. The included screenshot is a user-supplied design reference only, not a product asset or a claim of ownership over Docling branding.

CUAD category definitions and annotations are attributed to The Atticus Project under CC BY 4.0. The [official dataset datasheet](https://huggingface.co/datasets/theatticusproject/cuad/blob/main/CUAD_v1/CUAD%20v1%20ReadMe%20_%20Datasheet/CUAD_v1_README.txt) explicitly separates dataset licensing from the underlying contracts and gives no warranty of those documents' rights. Full documents and raw prediction quotations are not redistributed. The registry strips CSV metadata prefixes, converts IDs to snake case and adds project-specific instructions; original definitions remain attributed.

The official repository now resolves under [The-Atticus-Project/cuad](https://github.com/The-Atticus-Project/cuad). `data/manifests/cuad.json` records the exact upstream commit, URLs and SHA-256 hashes. The acquisition script does not import upstream training source code.

The [Ollama Qwen2.5 registry](https://ollama.com/library/qwen2.5) identifies 1.5B weights as Apache-2.0; 3B and 72B have different licenses. The chosen tag must be re-verified and its actual digest recorded before any model benchmark or redistribution. No weights are committed.

IBM Plex Sans and Mono are self-hosted under SIL OFL. Their original licenses are in `apps/web/public/fonts`. No external font request is required at runtime.

Core installed Python dependency license inventory: `reports/dependency-licenses.json`. pypdf, FastAPI, SQLAlchemy, Alembic and the web stack use permissive licenses. psycopg uses LGPL; dynamic unmodified dependency use carries its own notices and obligations and does not relicense project source. Pillow/PDFium include additional third-party notices. Consult the installed distributions before packaging binaries.

Docling is optional and not installed. A dependency-resolution dry-run succeeded, but that is not a complete transitive license or model-weight audit. The layout route must remain experimental until that review and genuine OCR tests pass. No default AGPL component was knowingly selected.

FUNSD: not downloaded, not used, not redistributed. The current official landing page does not expose enough license text to clear commercial use. Treat it as restricted research-only pending explicit current terms; use synthetic commercial examples instead. See `datasets/adapters/cuad.py` for the deliberately disabled scaffold.


PDF.js 6.5.438 is Apache-2.0. Its matching worker and standard font assets are included locally, with LICENSE in public/pdfjs and per-font license files in standard_fonts. The renderer draws page pixels without installing an annotation/action scripting layer.

The executed 0.5B Q4_K_M model license was retrieved from local Ollama and recorded in reports/local-model-metadata.json, with the exact digest in reports/local-model-smoke.json.


The active fonts are now Ubuntu and Ubuntu Mono under the Ubuntu Font Licence, with original UFL files beside the self-hosted assets. The earlier IBM Plex assets remain historical files under SIL OFL and are not referenced by the frontend. Repository: https://github.com/dansonofbass/dockument.ai
