"""Optional local ONNX MiniLM retrieval. No network calls at inference time."""

from pathlib import Path

from .retrieval import Chunk, retrieve


class SemanticIndex:
    def __init__(self, chunks: list[Chunk], model_dir: Path = Path(".cache/embedding")):
        import numpy as np
        import onnxruntime as ort
        from tokenizers import Tokenizer

        self.np = np
        options = ort.SessionOptions()
        options.intra_op_num_threads = 2
        options.inter_op_num_threads = 1
        self.session = ort.InferenceSession(
            str(model_dir / "model_quint8_avx2.onnx"),
            sess_options=options,
            providers=["CPUExecutionProvider"],
        )
        self.tokenizer = Tokenizer.from_file(str(model_dir / "tokenizer.json"))
        self.tokenizer.enable_truncation(max_length=256)
        self.tokenizer.enable_padding(pad_id=0, pad_token="[PAD]")
        self.chunks = chunks
        self.vectors = self.embed([c.text for c in chunks])

    def embed(self, texts: list[str]):
        np = self.np
        outputs = []
        for start in range(0, len(texts), 8):
            encoded = self.tokenizer.encode_batch(texts[start : start + 8])
            values = {
                "input_ids": np.array([e.ids for e in encoded], dtype=np.int64),
                "attention_mask": np.array([e.attention_mask for e in encoded], dtype=np.int64),
                "token_type_ids": np.array([e.type_ids for e in encoded], dtype=np.int64),
            }
            vectors = self.session.run(None, {i.name: values[i.name] for i in self.session.get_inputs()})[0]
            if vectors.ndim == 3:
                mask = values["attention_mask"][:, :, None]
                vectors = (vectors * mask).sum(axis=1) / np.maximum(mask.sum(axis=1), 1)
            vectors = vectors / np.maximum(np.linalg.norm(vectors, axis=1, keepdims=True), 1e-12)
            outputs.append(vectors)
        return np.concatenate(outputs) if outputs else np.zeros((0, 384))

    def search(self, query: str, k: int = 3, hybrid: bool = False) -> list[Chunk]:
        if not self.chunks:
            return []
        similarity = self.vectors @ self.embed([query])[0]
        order = list(self.np.argsort(-similarity))
        if hybrid:
            keyword = retrieve(self.chunks, query, k=len(self.chunks))
            indices = {id(c): i for i, c in enumerate(self.chunks)}
            scores = {int(i): 1 / (60 + rank + 1) for rank, i in enumerate(order)}
            for rank, c in enumerate(keyword):
                scores[indices[id(c)]] += 1 / (60 + rank + 1)
            order = sorted(scores, key=lambda i: scores[i], reverse=True)
        return [self.chunks[int(i)] for i in order[:k]]
