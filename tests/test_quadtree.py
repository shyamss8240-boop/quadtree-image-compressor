import numpy as np
from quadtree import build, render_array, encode, decode, psnr


def test_uniform_image_is_single_leaf():
    img = np.full((64, 64, 3), 120, dtype=np.uint8)
    root = build(img, threshold=5, min_size=1)
    assert root.is_leaf() and root.count_leaves() == 1


def test_zero_threshold_is_lossless_on_pow2_image():
    rng = np.random.default_rng(0)
    img = rng.integers(0, 256, (32, 32, 3), dtype=np.uint8)
    root = build(img, threshold=0, min_size=1)
    assert np.array_equal(render_array(root), img)


def test_higher_threshold_gives_fewer_leaves():
    rng = np.random.default_rng(1)
    img = rng.integers(0, 256, (64, 64, 3), dtype=np.uint8)
    lo = build(img, threshold=10, min_size=2).count_leaves()
    hi = build(img, threshold=80, min_size=2).count_leaves()
    assert hi < lo


def test_encode_decode_roundtrip_non_square():
    rng = np.random.default_rng(2)
    img = rng.integers(0, 256, (45, 70, 3), dtype=np.uint8)
    root = build(img, threshold=40, min_size=3)
    back = decode(encode(root))
    assert np.array_equal(render_array(root), render_array(back))


def test_psnr_identical_is_inf():
    a = np.zeros((4, 4, 3), dtype=np.uint8)
    assert psnr(a, a) == float("inf")
