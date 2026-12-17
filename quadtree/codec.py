"""Compact binary format for a quadtree (.qtc).

Layout
  header : width (u16) | height (u16) | magic 'QT' (2 bytes)
  length : number of structure bits (u32)
  struct : pre-order traversal, 1 bit per node  (1 = split, 0 = leaf), packed
  colours: 3 bytes (R, G, B) per leaf, in pre-order

Child rectangles are derived from the parent's size, so positions are never stored.
"""
from __future__ import annotations
import struct
from .node import QuadNode, split_region

MAGIC = b"QT"


def encode(root: QuadNode) -> bytes:
    bits, colors = [], bytearray()

    def walk(n: QuadNode):
        if n.is_leaf():
            bits.append(0)
            colors.extend(n.color)
        else:
            bits.append(1)
            for c in n.children:
                walk(c)

    walk(root)
    packed = bytearray((len(bits) + 7) // 8)
    for i, b in enumerate(bits):
        if b:
            packed[i // 8] |= 1 << (7 - i % 8)
    header = MAGIC + struct.pack(">HHI", root.w, root.h, len(bits))
    return header + bytes(packed) + bytes(colors)


def decode(data: bytes) -> QuadNode:
    if data[:2] != MAGIC:
        raise ValueError("not a quadtree file")
    w, h, nbits = struct.unpack(">HHI", data[2:10])
    nbytes = (nbits + 7) // 8
    packed = data[10:10 + nbytes]
    colors = data[10 + nbytes:]
    state = {"bit": 0, "col": 0}

    def next_bit() -> int:
        i = state["bit"]
        state["bit"] += 1
        return (packed[i // 8] >> (7 - i % 8)) & 1

    def read(x, y, rw, rh, depth) -> QuadNode:
        node = QuadNode(x, y, rw, rh, depth)
        if next_bit():
            node.children = [read(cx, cy, cw, ch, depth + 1)
                             for (cx, cy, cw, ch) in split_region(x, y, rw, rh)]
        else:
            c = state["col"]
            node.color = tuple(colors[c:c + 3])
            state["col"] += 3
        return node

    return read(0, 0, w, h, 0)
