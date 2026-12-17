"""Command-line interface.

Examples
  python cli.py samples/sample.png -t 15 --grid -o out.png
  python cli.py samples/sample.png -t 25 --save-bin out.qtc --gif growth.gif
"""
import argparse
import json
import numpy as np
from PIL import Image
from quadtree import build, render, render_array, depth_frames, encode, decode, stats


def main():
    p = argparse.ArgumentParser(description="Quadtree image compressor")
    p.add_argument("input", help="input image")
    p.add_argument("-o", "--output", default="compressed.png")
    p.add_argument("-t", "--threshold", type=float, default=20.0,
                   help="error threshold; higher = more compression")
    p.add_argument("--min-size", type=int, default=4, help="smallest block side in pixels")
    p.add_argument("--metric", choices=["std", "range"], default="std")
    p.add_argument("--grid", action="store_true", help="draw quadtree block borders")
    p.add_argument("--save-bin", metavar="FILE", help="write the compact .qtc file")
    p.add_argument("--load-bin", metavar="FILE", help="decode a .qtc file instead of an image")
    p.add_argument("--gif", metavar="FILE", help="save a level-by-level growth animation")
    a = p.parse_args()

    if a.load_bin:
        root = decode(open(a.load_bin, "rb").read())
        render(root, grid=a.grid).save(a.output)
        print(f"decoded {a.load_bin} -> {a.output}")
        return

    img = np.array(Image.open(a.input).convert("RGB"))
    root = build(img, a.threshold, a.min_size, a.metric)
    recon = render_array(root)
    Image.fromarray(render_array(root, grid=a.grid)).save(a.output)
    print(json.dumps(stats(img, root, recon), indent=2))

    if a.save_bin:
        open(a.save_bin, "wb").write(encode(root))
        print(f"saved {a.save_bin}")
    if a.gif:
        frames = list(depth_frames(root))
        frames[0].save(a.gif, save_all=True, append_images=frames[1:] + [frames[-1]] * 3,
                       duration=500, loop=0)
        print(f"saved {a.gif} ({len(frames)} frames)")


if __name__ == "__main__":
    main()
