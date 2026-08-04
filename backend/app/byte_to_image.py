from io import BytesIO

from PIL import Image

# (max file size in KB, row width in pixels) - from the original paper's table.
_WIDTH_BUCKETS = [
    (10, 32),
    (30, 64),
    (60, 128),
    (100, 256),
    (200, 384),
    (500, 512),
    (1000, 768),
    (float("inf"), 1024),
]


def _width_for_size(num_bytes: int) -> int:
    size_kb = num_bytes / 1024
    for max_kb, width in _WIDTH_BUCKETS:
        if size_kb <= max_kb:
            return width
    return _WIDTH_BUCKETS[-1][1]


def bytes_to_grayscale_image(data: bytes) -> Image.Image:
   
    if not data:
        raise ValueError("Cannot convert an empty file to an image.")

    width = _width_for_size(len(data))
    height = len(data) // width
    if height == 0:
    
        data = data.ljust(width, b"\x00")
        height = 1

    usable = data[: width * height]
    image = Image.frombytes("L", (width, height), usable)
    return image


def image_to_png_bytes(image: Image.Image) -> bytes:
    buf = BytesIO()
    image.save(buf, format="PNG")
    return buf.getvalue()
