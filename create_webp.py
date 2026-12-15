#!/usr/bin/env python3

import argparse
from pathlib import Path
from PIL import Image, ImageOps

parser = argparse.ArgumentParser(
    description="Convert a crew photo to WebP."
)

parser.add_argument("image", type=Path,
                    help="Path to the original image")

parser.add_argument("name", nargs="?",
                    help="Optional output filename")

args = parser.parse_args()

# Input image
input_file = args.image.expanduser()

# Set output folder relative to the script
output_dir = Path(__file__).resolve().parent / "images" / "crew"
output_dir.mkdir(parents=True, exist_ok=True)

# Determine output filename
name = Path(args.name).stem if args.name else input_file.stem
output_file = output_dir / f"{name}.webp"

# Check that input exists
if not input_file.is_file():
    parser.error(f"Image not found: {input_file}")

# Protect the original image
if input_file.resolve() == output_file.resolve():
    parser.error("Input and output are the same file.")

# Check before overwriting
if output_file.exists():
    answer = input(f"{output_file.name} already exists. Overwrite? [y/N]: ")

    if answer.strip().lower() not in ("y", "yes"):
        raise SystemExit("Conversion cancelled.")

# Convert image to WebP
with Image.open(input_file) as image:
    image = ImageOps.exif_transpose(image)
    image.save(output_file, "WEBP", quality=90)

print(f"Saved: {output_file}")