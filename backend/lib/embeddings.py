"""
BGE-M3 dual-vector encoder — produces dense (1024-d) + sparse vectors in one pass.
Singleton pattern avoids reloading the ~2 GB model.
"""

from __future__ import annotations
import threading
from typing import Any

from qdrant_client.models import SparseVector

from backend.lib.settings import get_settings

_lock = threading.Lock()
_model: Any = None


def _get_model():
    global _model
    if _model is None:
        with _lock:
            if _model is None:
                from FlagEmbedding import BGEM3FlagModel
                cfg = get_settings()
                _model = BGEM3FlagModel(
                    cfg.embed_model,
                    use_fp16=(cfg.embed_device != "cpu"),
                    device=cfg.embed_device,
                )
    return _model


def encode(texts: list[str]) -> list[dict]:
    """
    Encode a batch of texts and return a list of dicts:
        { "dense": list[float], "sparse": SparseVector }
    """
    model = _get_model()
    output = model.encode(
        texts,
        return_dense=True,
        return_sparse=True,
        return_colbert_vecs=False,
    )

    results = []
    for i in range(len(texts)):
        dense_vec = output["dense_vecs"][i].tolist()

        # Convert lexical_weights dict → SparseVector
        lw = output["lexical_weights"][i]
        if isinstance(lw, dict):
            indices = [int(k) for k in lw.keys()]
            values = [float(v) for v in lw.values()]
        else:
            # numpy-backed sparse representation
            indices = list(lw.keys()) if hasattr(lw, "keys") else []
            values = list(lw.values()) if hasattr(lw, "values") else []

        sparse_vec = SparseVector(indices=indices, values=values)
        results.append({"dense": dense_vec, "sparse": sparse_vec})

    return results


def encode_query(text: str) -> dict:
    """Convenience: encode a single query string."""
    return encode([text])[0]
