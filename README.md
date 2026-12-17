# Quadtree Image Compressor & Visualizer

Lossy image compression built on a **quadtree**: split the image into four quadrants, keep splitting
only where the picture is detailed, and paint each uniform block with one colour.
Includes a command-line tool, a Streamlit web UI, a compact binary file format, and a
level-by-level animation of the tree growing.

![comparison](docs/comparison.png)
*Left to right: original, threshold 8, threshold 20, threshold 40.*

![growth](docs/growth.gif)

## How it works

1. Start with the whole image as the root node.
2. Compute the region's **mean colour** and an **error score** (mean per-channel standard deviation, or max colour range).
3. If the error is `<= threshold`, or the block is at most `min_size` pixels wide/tall, make it a **leaf** and store the mean colour.
4. Otherwise split it into 4 children (NW, NE, SW, SE) and repeat.
5. To reconstruct, paint every leaf as a flat block.

Flat areas (sky, walls) become big blocks. Edges and texture keep splitting into small ones.
Raising the threshold gives fewer leaves and a smaller file; lowering it keeps more detail.

### Complexity
- Build: each tree level touches every pixel at most once, so about **O(n log n)** for `n` pixels in the worst case
  (depth is at most log2 of the image side).
- Space: **O(L)** where `L` is the number of leaves.
- Render: **O(n)**.

### Binary format (`.qtc`)
Header (size + magic), then a pre-order bit stream (1 = split, 0 = leaf) and 3 bytes of RGB per leaf.
Child rectangles are derived from the parent's size, so coordinates are never stored.

## Install

```bash
git clone https://github.com/shyamss8240-boop/quadtree-image-compressor.git
cd quadtree-image-compressor
pip install -r requirements.txt
```

## Usage

Web UI:
```bash
streamlit run app.py
```

CLI:
```bash
python cli.py samples/sample.png -t 20 --grid -o out.png          # compress + show block borders
python cli.py samples/sample.png -t 20 --save-bin out.qtc         # write compact file
python cli.py samples/sample.png --load-bin out.qtc -o back.png   # decode it
python cli.py samples/sample.png -t 20 --gif growth.gif           # tree growth animation
```

Options: `-t/--threshold`, `--min-size`, `--metric {std,range}`, `--grid`.

Python API:
```python
from quadtree import build, render
import numpy as np
from PIL import Image

img = np.array(Image.open("photo.jpg").convert("RGB"))
root = build(img, threshold=20, min_size=4)
render(root, grid=True).save("out.png")
```

## Project layout

```
quadtree/   node.py  builder.py  renderer.py  codec.py  metrics.py
app.py      Streamlit UI
cli.py      command-line tool
tests/      pytest suite
```

## Tests
```bash
pytest
```

## Ideas for extension
- Octree colour quantisation (the 3D version of the same idea).
- Smarter splitting (e.g. split by the largest error first, to hit a target file size).
- Entropy-code the leaf colours for a better ratio.

## Notes
Compression ratios are measured against raw 24-bit pixels, and the sample image is a simple synthetic
scene, so its numbers look very high. Real photographs compress far less.

## License
MIT
