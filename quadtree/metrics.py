"""Quality and compression statistics."""
from __future__ import annotations
import numpy as np
from .node import QuadNode
from .codec import encode


def mse(a: np.ndarray, b: np.ndarray) -> float:
    return float(np.mean((a.astype(np.float64) - b.astype(np.float64)) ** 2))


def psnr(a: np.ndarray, b: np.ndarray) -> float:
    m = mse(a, b)
    return float("inf") if m == 0 else float(10 * np.log10(255.0 ** 2 / m))


def stats(original: np.ndarray, root: QuadNode, reconstructed: np.ndarray) -> dict:
    h, w = original.shape[:2]
    raw_bytes = w * h * 3
    enc_bytes = len(encode(root))
    return {
        "width": w,
        "height": h,
        "nodes": root.count_nodes(),
        "leaves": root.count_leaves(),
        "max_depth": root.max_depth(),
        "pixels_per_leaf": round(w * h / root.count_leaves(), 2),
        "raw_bytes": raw_bytes,
        "encoded_bytes": enc_bytes,
        "compression_ratio": round(raw_bytes / enc_bytes, 2),
        "mse": round(mse(original, reconstructed), 2),
        "psnr_db": round(psnr(original, reconstructed), 2),
    }
