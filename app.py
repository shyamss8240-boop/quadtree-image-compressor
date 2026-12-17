"""Streamlit UI:  streamlit run app.py"""
import io
import numpy as np
import streamlit as st
from PIL import Image
from quadtree import build, render, render_array, encode, stats

st.set_page_config(page_title="Quadtree Image Compressor", layout="wide")
st.title("Quadtree Image Compressor & Visualizer")
st.caption("Recursively split an image into quadrants until each block is uniform enough.")

with st.sidebar:
    file = st.file_uploader("Upload an image", type=["png", "jpg", "jpeg", "bmp"])
    threshold = st.slider("Error threshold (higher = smaller file)", 1, 80, 20)
    min_size = st.slider("Smallest block (px)", 1, 32, 4)
    metric = st.selectbox("Error metric", ["std", "range"])
    grid = st.checkbox("Show quadtree grid", value=True)
    max_side = st.slider("Resize longest side to (px)", 128, 1024, 512, step=64)

if file is None:
    st.info("Upload an image to begin, or use samples/sample.png from the repo.")
    st.stop()

pil = Image.open(file).convert("RGB")
pil.thumbnail((max_side, max_side))
img = np.array(pil)

root = build(img, threshold, min_size, metric)
recon = render_array(root)
s = stats(img, root, recon)

depth = st.slider("Tree depth shown (watch the tree grow)", 0, root.max_depth(), root.max_depth())
shown = render(root, grid=grid, max_depth=depth)

c1, c2 = st.columns(2)
c1.subheader("Original"); c1.image(pil, use_container_width=True)
c2.subheader("Quadtree"); c2.image(shown, use_container_width=True)

m = st.columns(5)
m[0].metric("Leaves", f"{s['leaves']:,}")
m[1].metric("Max depth", s["max_depth"])
m[2].metric("Compression", f"{s['compression_ratio']}x")
m[3].metric("MSE", s["mse"])
m[4].metric("PSNR (dB)", s["psnr_db"])

buf = io.BytesIO(); render(root, grid=False).save(buf, format="PNG")
st.download_button("Download compressed PNG", buf.getvalue(), "quadtree.png", "image/png")
st.download_button("Download .qtc (compact tree file)", encode(root), "image.qtc")
