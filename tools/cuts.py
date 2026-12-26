"""Rebuild the six-frame edit check from the actual sequence and rig reports."""
import argparse
import csv
import math
from pathlib import Path
import sys

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '05_edit'))
from assemble import digits

def read(name):
    with (ROOT / name).open(encoding='utf8', newline='') as stream:
        return list(csv.DictReader(stream))


def delta(a, b, prefix):
    def point(row):
        return [float(row[prefix + '_' + axis]) for axis in 'XYZ']
    return round(1000 * math.dist(point(a), point(b)), 3)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dest', type=Path)
    parser.add_argument('--sequence', type=Path, default=ROOT / '04_render')
    args = parser.parse_args()
    args.dest.mkdir(parents=True, exist_ok=True)
    img = args.dest / 'cuts.png'
    spreadsheet = args.dest / 'cuts.csv'
    if img.exists() or spreadsheet.exists():
        raise FileExistsError('Use an empty destination')
    shots = read('shotlist.csv')
    by_frame = {int(t['frame']): t for t in read('08_preview/reports/tracks.csv')}
    hands = read('08_preview/reports/contact.csv')
    grip = {f: sorted((r['actor'], r['side'], r['contact']) for r in hands
                      if int(r['frame']) == f and r['contact'] != 'free')
            for f in (84, 85, 191, 192, 319, 320)}
    montage = Image.new('RGB', (1200, 1188), '#122431')
    pen = ImageDraw.Draw(montage)
    rows = []
    for i, (a, b) in enumerate(zip(shots, shots[1:])):
        out_f, in_f = int(a['last_frame']), int(b['first_frame'])
        if in_f != out_f + 1 or grip[out_f] != grip[in_f]:
            raise ValueError((out_f, in_f))
        out_t, in_t = by_frame[out_f], by_frame[in_f]
        for col, (shot, k) in enumerate(((a, out_f), (b, in_f))):
            x, y = 16 + col * 592, 16 + i * 390
            if by_frame[k]['shot'] != shot['id']:
                raise ValueError(k)
            with Image.open(args.sequence / shot['id'] / f'YL_{k:04}.png') as frame:
                if frame.size != (1280, 720):
                    raise ValueError(k)
                montage.paste(frame.resize((576, 324), Image.Resampling.LANCZOS), (x, y))
            digits(pen, x, y + 339, shot['id'][1:], 2)
            digits(pen, x + 61, y + 339, f'{k:04}', 2, '#eef5ff')
            pen.rectangle((x + 154, y + 351, x + 575, y + 352), fill='#315063')
        shifts = [delta(out_t, in_t, name) for name in ('Rowan', 'Bo', 'Kit', 'cart')]
        rows.append((a['id'], b['id'], out_f, in_f, len(grip[out_f]), *shifts, delta(out_t, in_t, 'camera')))
    with spreadsheet.open('x', newline='', encoding='utf8') as stream:
        out = csv.writer(stream, lineterminator='\n')
        out.writerow(['from', 'to', 'out_frame', 'in_frame', 'held_contacts',
                      'Rowan_mm', 'Bo_mm', 'Kit_mm', 'cart_mm', 'camera_mm'])
        out.writerows(rows)
    montage.save(img)
    print(*rows, sep='\n')


if __name__ == '__main__':
    main()
