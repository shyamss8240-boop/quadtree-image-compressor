"""Quadtree node definition."""
from __future__ import annotations
from typing import List, Optional, Tuple


class QuadNode:
    """A rectangular image region.

    Every node stores the mean colour of its region (used for rendering a
    partially-built tree). Only leaves have no children.
    """

    __slots__ = ("x", "y", "w", "h", "color", "children", "depth")

    def __init__(self, x: int, y: int, w: int, h: int, depth: int = 0):
        self.x, self.y, self.w, self.h = x, y, w, h
        self.depth = depth
        self.color: Optional[Tuple[int, int, int]] = None
        self.children: List["QuadNode"] = []  # order: NW, NE, SW, SE

    def is_leaf(self) -> bool:
        return not self.children

    def count_nodes(self) -> int:
        return 1 + sum(c.count_nodes() for c in self.children)

    def count_leaves(self) -> int:
        return 1 if self.is_leaf() else sum(c.count_leaves() for c in self.children)

    def max_depth(self) -> int:
        return self.depth if self.is_leaf() else max(c.max_depth() for c in self.children)


def split_region(x: int, y: int, w: int, h: int):
    """Return the 4 child rectangles (NW, NE, SW, SE). Shared by build/decode."""
    hw, hh = w // 2, h // 2
    return [
        (x, y, hw, hh),
        (x + hw, y, w - hw, hh),
        (x, y + hh, hw, h - hh),
        (x + hw, y + hh, w - hw, h - hh),
    ]
