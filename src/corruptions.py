"""CIFAR-10-C corruption formulas (Hendrycks & Dietterich, 2019) for illustration images.

The experiments use the cached predictions on the official CIFAR-10-C arrays. These
functions only create example pictures; notebook 08 checks that they reproduce the
cached accuracies on all 10,000 test images.
"""

import cv2
import numpy as np
from skimage.color import hsv2rgb, rgb2hsv

_to8 = lambda x: (np.clip(x, 0, 1) * 255).astype(np.uint8)


def gaussian_noise(img, severity, rng):
    sigma = (0.04, 0.06, 0.08, 0.09, 0.10)[severity - 1]
    return _to8(img / 255.0 + rng.normal(size=img.shape, scale=sigma))


def defocus_blur(img, severity):
    radius, alias = ((0.3, 0.4), (0.4, 0.5), (0.5, 0.6), (1, 0.2), (1.5, 0.1))[severity - 1]
    grid = np.arange(-8, 9)
    xx, yy = np.meshgrid(grid, grid)
    disk = ((xx ** 2 + yy ** 2) <= radius ** 2).astype(np.float32)
    kernel = cv2.GaussianBlur(disk / disk.sum(), ksize=(3, 3), sigmaX=alias)
    return _to8(cv2.filter2D((img / 255.0).astype(np.float32), -1, kernel))


def brightness(img, severity):
    hsv = rgb2hsv(img / 255.0)
    hsv[..., 2] = np.clip(hsv[..., 2] + (0.05, 0.10, 0.15, 0.20, 0.30)[severity - 1], 0, 1)
    return _to8(hsv2rgb(hsv))
