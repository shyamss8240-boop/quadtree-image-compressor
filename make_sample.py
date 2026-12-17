"""Generate samples/sample.png (a synthetic scene) so the repo works out of the box."""
import numpy as np
from PIL import Image, ImageDraw

W = H = 512
y = np.linspace(0, 1, H)[:, None]
sky = np.stack([40 + 120 * y, 90 + 110 * y, 200 - 40 * y], axis=-1) * np.ones((1, W, 1))
img = Image.fromarray(sky.astype(np.uint8))
d = ImageDraw.Draw(img)
d.ellipse((340, 60, 440, 160), fill=(255, 214, 90))          # sun
d.polygon([(0, 380), (140, 220), (300, 380)], fill=(70, 80, 110))   # mountain
d.polygon([(180, 380), (360, 190), (540, 380)], fill=(55, 65, 95))
d.rectangle((0, 380, W, H), fill=(60, 140, 70))               # ground
d.rectangle((90, 330, 190, 430), fill=(190, 90, 60))          # house
d.polygon([(80, 330), (140, 280), (200, 330)], fill=(120, 40, 30))
d.rectangle((125, 380, 155, 430), fill=(240, 220, 170))       # door
img.save("samples/sample.png")
