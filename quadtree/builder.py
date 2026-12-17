"""Recursive quadtree construction."""
from __future__ import annotations
import numpy as np
from .node import QuadNode, split_region


def region_error(region: np.ndarray, metric: str = "std") -> float:
    """How 'non-uniform' a region is. Lower = more uniform.

    std : mean of per-channel standard deviations (smooth, perceptual-ish)
    range: largest (max - min) over the channels (strict, keeps sharp edges)
    """
    flat = region.reshape(-1, region.shape[-1]).astype(np.float64)
    if metric == "std":
        return float(flat.std(axis=0).mean())
    if metric == "range":
        return float((flat.max(axis=0) - flat.min(axis=0)).max())
    raise ValueError(f"unknown metric: {metric}")


def build(img: np.ndarray, threshold: float = 20.0, min_size: int = 4,
          metric: str = "std") -> QuadNode:
    """Build a quadtree for an RGB image array of shape (H, W, 3)."""
    if img.ndim != 3 or img.shape[2] != 3:
        raise ValueError("expected an RGB image of shape (H, W, 3)")
    if min_size < 1:
        raise ValueError("min_size must be >= 1")
    h, w = img.shape[:2]
    return _build(img, 0, 0, w, h, 0, threshold, min_size, metric)


def _build(img, x, y, w, h, depth, threshold, min_size, metric) -> QuadNode:
    node = QuadNode(x, y, w, h, depth)
    region = img[y:y + h, x:x + w]
    node.color = tuple(int(round(v)) for v in region.reshape(-1, 3).mean(axis=0))

    too_small = w <= min_size or h <= min_size
    if too_small or region_error(region, metric) <= threshold:
        return node  # leaf

    node.children = [
        _build(img, cx, cy, cw, ch, depth + 1, threshold, min_size, metric)
        for (cx, cy, cw, ch) in split_region(x, y, w, h)
    ]
    return node
