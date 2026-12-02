from pathlib import Path

from docling.utils.model_downloader import download_models

folder = Path(".cache/docling-models").resolve()
download_models(
    output_dir=folder,
    with_layout=True,
    with_tableformer=True,
    with_code_formula=False,
    with_picture_classifier=False,
    with_rapidocr=True,
    rapidocr_models=["onnxruntime:en"],
    progress=True,
)
print("Local parsing models acquired", flush=True)
