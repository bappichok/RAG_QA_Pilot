"""
BGE-reranker-v2-m3 cross-encoder.
Singleton to avoid reloading weights.
"""

from __future__ import annotations
import threading
from typing import Any

from backend.lib.settings import get_settings

_lock = threading.Lock()
_reranker: Any = None


def _get_reranker():
    global _reranker
    if _reranker is None:
        with _lock:
            if _reranker is None:
                import torch
                from transformers import AutoModelForSequenceClassification, AutoTokenizer
                
                class NativeReranker:
                    def __init__(self, model_name, device):
                        self.device = device
                        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
                        self.model = AutoModelForSequenceClassification.from_pretrained(model_name).to(device)
                        if device != "cpu":
                            self.model = self.model.half()
                        self.model.eval()

                    def compute_score(self, sentence_pairs):
                        with torch.no_grad():
                            inputs = self.tokenizer(
                                sentence_pairs, 
                                padding=True, 
                                truncation=True, 
                                return_tensors='pt', 
                                max_length=512
                            ).to(self.device)
                            scores = self.model(**inputs, return_dict=True).logits.view(-1, ).float()
                            return scores.cpu().numpy().tolist()

                cfg = get_settings()
                _reranker = NativeReranker(cfg.rerank_model, cfg.embed_device)
    return _reranker


def rerank(
    query: str,
    docs: list[dict],
    top_k: int | None = None,
    text_key: str = "text",
) -> list[dict]:
    """
    Re-rank *docs* against *query*.

    Each doc must have doc[text_key] with the chunk text.
    Returns a sorted list (best first) with an added 'rerank_score' field.
    """
    cfg = get_settings()
    if top_k is None:
        top_k = cfg.rerank_top_k

    if not docs:
        return []

    reranker = _get_reranker()
    pairs = [(str(query), str(d.get(text_key, ""))) for d in docs]
    scores = reranker.compute_score(pairs)

    # compute_score may return a single float for 1 pair
    if isinstance(scores, (int, float)):
        scores = [scores]

    for doc, score in zip(docs, scores):
        doc["rerank_score"] = float(score)

    ranked = sorted(docs, key=lambda d: d["rerank_score"], reverse=True)
    return ranked[:top_k]
