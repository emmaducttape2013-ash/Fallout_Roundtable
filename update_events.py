from pathlib import Path
from urllib.parse import quote
import csv

ROOT = Path(__file__).resolve().parent
for event in sorted((ROOT / 'events').glob('*/index.qmd')):
    folder = event.parent
    images = folder / 'images'
    captions = {}
    if (folder / 'captions.csv').exists():
        with (folder / 'captions.csv').open(encoding='utf-8-sig', newline='') as f:
            captions = {r['filename']: r['caption'] for r in csv.DictReader(f)}
    photos = sorted(p for p in images.iterdir() if p.is_file() and p.suffix.lower() in {'.webp','.jpg','.jpeg','.png'} and p.stem.lower() != 'cover') if images.exists() else []
    lines = ['::: {.field-gallery}']
    for i, p in enumerate(photos, 1):
        caption = captions.get(p.name, f'IMG-{i:03d}').replace('\\','\\\\').replace('[','\\[').replace(']','\\]').replace('\n',' ')
        lines.extend([f'![{caption}](images/{quote(p.name)}){{group="event-photos"}}', ''])
    lines.append(':::')
    if not photos:
        lines = ['*Visual records awaiting upload.*']
    (folder / '_gallery.qmd').write_text('\n'.join(lines)+'\n', encoding='utf-8')
    print(f'{folder.name}: {len(photos)} photographs')
