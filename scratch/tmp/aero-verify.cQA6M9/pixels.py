from pathlib import Path
from statistics import median
from PIL import Image, ImageChops, ImageStat
import sys

directory = Path(sys.argv[1])
wallpaper = Image.open('assets/aero-bg.png').convert('RGB')
full_reference = Image.open('references/reference.png').convert('RGB')
pill_reference = Image.open('references/e7-glass-pill-search-bar.png').convert('RGB')
actual = Image.open(directory / 'wallpaper.png').convert('RGB')
pill = Image.open(directory / 'wallpaper-pill.png').convert('RGB')
checkerboard = Image.open(directory / 'checkerboard.png').convert('RGB')
combined = Image.open(directory.parent / 'combined.png').convert('RGB')

def error(reference, capture, box):
    bands = ImageStat.Stat(ImageChops.difference(reference.crop(box), capture.crop(box)))
    return [round(stat, 1) for stat in bands.mean]

regions = {
    'pill': (1046, 41, 1396, 85),
    'navigation': (33, 33, 356, 829),
    'composer': (402, 101, 1091, 257),
    'feed': (402, 280, 1091, 994),
    'aside': (1115, 106, 1461, 827),
}
for name, box in regions.items():
    print(name, error(full_reference, actual, box))
print('pill crop', error(pill_reference, pill, (30, 20, 995, 138)))
print('pill center y=63', [(x, full_reference.getpixel((x, 63)), actual.getpixel((x, 63))) for x in (1120, 1200, 1280, 1350)])
for x in range(1372, 1391):
    # Largest reverse checker transition near y=72, within the right cap.
    # Ignore max edge search outside the cap to exclude its reflective stroke.
    result = []
    for variant in (checkerboard, combined):
        intensities = [sum(variant.getpixel((x, y))) / 3 for y in range(57, 79)]
        edges = [intensities[y] - intensities[y-1] for y in range(1, len(intensities))]
        largest = max(edges, key=abs)
        result.append((edges.index(largest) + 58, round(largest)))
    print('checkerboard cap', x, *result)

examples = [(1040, 37, 1403, 87), (375, 18, 473, 112), (24, 19, 109, 112)]
for i, bounds in enumerate(examples):
    cropped = checkerboard.crop(bounds)
    cropped.resize((cropped.width * 3, cropped.height * 3), Image.Resampling.NEAREST).save(directory / f'cap-detail-{i}.png')
