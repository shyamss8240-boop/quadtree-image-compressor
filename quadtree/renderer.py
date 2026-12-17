"""Turn a quadtree back into an image."""
from __future__ import annotations
import numpy as np
from PIL import Image
from .node import QuadNode


def _paint(node: QuadNode, out: np.ndarray, grid: bool, max_depth):
    stop = node.is_leaf() or (max_depth is not None and node.depth >= max_depth)
    if stop:
        out[node.y:node.y + node.h, node.x:node.x + node.w] = node.color
        if grid:
            out[node.y, node.x:node.x + node.w] = (0, 0, 0)
            out[node.y:node.y + node.h, node.x] = (0, 0, 0)
        return
    for c in node.children:
        _paint(c, out, grid, max_depth)


def render_array(root: QuadNode, grid: bool = False, max_depth: int | None = None) -> np.ndarray:
    out = np.zeros((root.h, root.w, 3), dtype=np.uint8)
    _paint(root, out, grid, max_depth)
    return out


def render(root: QuadNode, grid: bool = False, max_depth: int | None = None) -> Image.Image:
    """Render the tree. `max_depth` renders only the first N levels, which is
    how the 'tree being built level by level' animation works."""
    return Image.fromarray(render_array(root, grid, max_depth))


def depth_frames(root: QuadNode, grid: bool = True):
    """Yield one image per tree level (0 .. max depth)."""
    for d in range(root.max_depth() + 1):
        yield render(root, grid=grid, max_depth=d)
