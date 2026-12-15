# Deny Everything: a golden retriever, proudly innocent, in exploded fluff.
# Self-review vs brief: editorial-cartoon line work, dog centre-frame sitting
# in the wrecked cushion with fluff drifting everywhere, chin raised and eyes
# averted in calm denial, torn sofa behind. Gag reads alone, no caption;
# kept after visual review (smug expression carries the denial).
# The artwork lives beside this script as artwork.jpg (JPEG, 1024x1024);
# this generator validates it and copies it to the output entry file.
import os
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ASSET = HERE / "artwork.jpg"
MAX_BYTES = 1024 * 1024
EXPECTED_SIZE = (1024, 1024)


def jpeg_dimensions(data: bytes) -> tuple[int, int]:
    """Read (width, height) from the JPEG start-of-frame segment."""
    if len(data) < 4 or data[:2] != b"\xff\xd8" or data[-2:] != b"\xff\xd9":
        raise ValueError("artwork.jpg is not a complete JPEG file")
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError(f"corrupt JPEG marker at offset {pos}")
        marker = data[pos + 1]
        if marker in (0xC0, 0xC1, 0xC2):  # SOF0/SOF1/SOF2 carry dimensions
            height, width = struct.unpack(">HH", data[pos + 5 : pos + 9])
            return width, height
        if marker == 0xDA:  # start of scan: no SOF found before image data
            break
        segment_len = struct.unpack(">H", data[pos + 2 : pos + 4])[0]
        if segment_len < 2:
            raise ValueError("corrupt JPEG segment length")
        pos += 2 + segment_len
    raise ValueError("no JPEG start-of-frame segment found")


def main() -> int:
    data = ASSET.read_bytes()
    if not data:
        raise ValueError("artwork.jpg is empty")
    if len(data) > MAX_BYTES:
        raise ValueError(f"artwork.jpg is {len(data)} bytes, over the 1 MiB limit")
    size = jpeg_dimensions(data)
    if size != EXPECTED_SIZE:
        raise ValueError(f"artwork.jpg is {size[0]}x{size[1]}, expected 1024x1024")
    # Preserve the original output contract (/output/entry.png), while
    # honouring MAKEFUN_OUTPUT_DIR when the runner provides one.
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    output_dir.mkdir(parents=True, exist_ok=True)
    target = output_dir / "entry.png"
    target.write_bytes(data)
    if target.read_bytes() != data:
        raise IOError(f"output verification failed: {target} differs from artwork.jpg")
    print(f"wrote {target} ({len(data)} bytes, JPEG {size[0]}x{size[1]})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
