#!/usr/bin/env python3

import argparse
from pathlib import Path
from PIL import Image, ImageOps
from pillow_heif import register_heif_opener

register_heif_opener()

parser = argparse.ArgumentParser()
parser.add_argument("input_dir")
parser.add_argument("output_dir")
args = parser.parse_args()

input_dir = Path(args.input_dir).expanduser()
output_dir = Path(args.output_dir).expanduser()

output_dir.mkdir(parents=True, exist_ok=True)

extensions = {".heic", ".heif", ".jpg", ".jpeg", ".png", ".webp"}

for file in sorted(input_dir.iterdir()):

    if not file.is_file() or file.suffix.lower() not in extensions:
        continue

    output = output_dir / f"{file.stem}.webp"

    if output.exists():
        print(f"Skipping: {output.name} already exists")
        continue

    try:
        with Image.open(file) as img:

            img = ImageOps.exif_transpose(img)
            img = img.convert("RGB")

            img.thumbnail((2400, 2400))

            img.save(output, "WEBP", quality=90)

        print(f"Converted: {file.name} -> {output.name}")

    except Exception as e:
        print(f"Failed: {file.name}: {e}")

print("Conversion complete!")
