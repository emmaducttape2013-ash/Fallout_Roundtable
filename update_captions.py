#!/usr/bin/env python3

import csv
import argparse
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("event_dir")
args = parser.parse_args()

event_dir = Path(args.event_dir).expanduser()
image_dir = event_dir / "images"
caption_file = event_dir / "captions.csv"

extensions = {".webp", ".jpg", ".jpeg", ".png"}

# Check that the image folder exists
if not image_dir.is_dir():
    raise SystemExit(f"Image folder not found: {image_dir}")

# Load existing captions
captions = {}

if caption_file.exists():
    with caption_file.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            captions[row["filename"]] = row["caption"]

# Find all photographs
images = sorted(
    file for file in image_dir.iterdir()
    if file.is_file()
    and file.suffix.lower() in extensions
    and file.stem.lower() != "cover"
)

# Add new photographs without overwriting existing captions
added = 0

for image in images:
    if image.name not in captions:
        captions[image.name] = ""
        added += 1

# Write updated CSV
with caption_file.open("w", encoding="utf-8", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["filename", "caption"])

    for filename in sorted(captions):
        writer.writerow([filename, captions[filename]])

print(f"Photographs found: {len(images)}")
print(f"New entries added: {added}")
print(f"Captions saved to: {caption_file}")
