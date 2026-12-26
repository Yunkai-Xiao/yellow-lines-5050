"""Check the exact Yellow Lines delivery offline with Python 3.12.

No Git, Blender, video codecs or network access are needed for this check.
The inventory is deterministic. It covers the original bytes in the checkout,
including LF line endings. Use assemble.py separately for a full video decode.
"""
import argparse
import csv
import hashlib
import io
import json
import math
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = 'manifest.json'
INDEX = 'rights/files.csv'
BLEND = '01_project/YellowLines.blend'
MOVIE = '07_output/YellowLines.mp4'
WINDOWS = [(1, 84), (85, 191), (192, 319), (320, 432)]
CATEGORIES = {
    '01_project': 'A', '02_assets': 'B', '03_cache': 'B', '04_render': 'C',
    '05_edit': 'D', '06_audio': 'D', 'shotlist.csv': 'D', '07_output': 'E',
    '08_preview': 'F', 'tools': 'G', '.gitignore': 'G', 'README.md': 'G',
    '.gitattributes': 'G', 'rights': 'H',
}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def table(rel):
    with (ROOT / rel).open(encoding='utf8', newline='') as stream:
        return list(csv.DictReader(stream))


def report(rel):
    return json.loads((ROOT / rel).read_text(encoding='utf8'))


def inventory():
    result = {}
    for folder in CATEGORIES:
        top = ROOT / folder
        check(top.exists() and not top.is_symlink(), folder)
        for item in ([top] if top.is_file() else sorted(top.rglob('*'))):
            if '__pycache__' in item.parts or item.name in {'.DS_Store', 'Thumbs.db'}:
                continue
            check(not item.is_symlink(), item.name)
            if item.is_dir():
                continue
            path = item.relative_to(ROOT).as_posix()
            if path == INDEX or path.startswith('04_render/Review/'):
                continue
            check(item.is_file() and item.stat().st_size > 0, path)
            check(item.name in ('.gitattributes', '.gitignore') or item.suffix in {
                '.py', '.blend', '.md', '.csv', '.json', '.png', '.svg', '.mp4', '.html'
            }, 'Unexpected entry ' + path)
            result[path] = (CATEGORIES[folder], item.stat().st_size, digest(item))
    return dict(sorted(result.items()))


def frame_name(code, frame):
    return f'04_render/{code}/YL_{frame:04}.png'


def clock(frame):
    sec, sub = divmod(frame - 1, 24)
    return f'00:00:{sec:02}:{sub:02}'


def verify_frame(rel):
    with (ROOT / rel).open('rb') as stream:
        head = stream.read(26)
        stream.seek(-12, 2)
        tail = stream.read(12)
    check(head[:16] == b'\x89PNG\r\n\x1a\n\0\0\0\rIHDR', rel)
    check(struct.unpack('>IIBB', head[16:]) == (1280, 720, 16, 2), rel)
    check(tail == b'\0\0\0\0IEND\xaeB\x60\x82', rel)


def verify_clip(rel, count, size, files):
    check(rel in files, rel)
    info = report('08_preview/reports/' + Path(rel).stem + '.json')
    check(info['file'] == Path(rel).name and info['frames'] == count, rel)
    check(info['dimensions'] == size and info['fps'] == 24, rel)
    check(info['audio_streams'] == 0 and info['continuous_pts'], rel)
    check(info['h264'] == 'yuv420p' and info['seconds'] == round(count / 24, 6), rel)
    check(info['bits_per_second'] == round(8 * files[rel][1] * 24 / count), rel)


def verify_shot(number, row, files):
    code = f'S{number:02}'
    start, end = WINDOWS[number - 1]
    total = end - start + 1
    check(row['id'] == code and row['marker'].startswith(code + ' | '), code)
    check(row['take_folder'] == '04_render/' + code, code)
    check((int(row['first_frame']), int(row['last_frame'])) == (start, end), code)
    check(int(row['frame_count']) == total and int(row['fps']) == 24, code)
    check(row['start_timecode'] == clock(start), code)
    check(row['end_timecode_inclusive'] == clock(end), code)
    for f in range(start, end + 1):
        name = frame_name(code, f)
        check(name in files, 'Missing ' + name)
        verify_frame(name)
    video = f'08_preview/previews/{code}.mp4'
    verify_clip(video, total, [640, 360], files)
    contact = f'08_preview/contacts/{code}.png'
    pair = f'08_preview/proof/{code}'
    check(contact in files and pair + '.png' in files, code)
    samples = [start, (start + end) // 2, end]
    frames = sorted(samples + [n for n in (122, 246, 368) if start < n < end])
    proof = table(pair + '.csv')
    check([int(r['frame']) for r in proof] == frames, pair)
    for test, frame in zip(proof, frames):
        name = frame_name(code, frame)
        check(test['shot'] == code and test['file'] == Path(name).name, name)
        check(test['master_sha256'] == test['rerender_sha256'] == files[name][2], name)
        check(test['identical_file'] == '1', name)
    return dict(id=code, marker_and_camera=row['marker'], start=start, end=end,
                frame_count=total, folder=row['take_folder'], preview=video,
                contact_sheet=contact, contact_frames=samples, proof=pair + '.csv',
                comparison_frames=frames)


def verify_motion(files):
    base = '08_preview/reports/'
    rig = report(base + 'rig.json')
    edit = report(base + 'edit.json')
    check(edit['master_sha256'] == files[BLEND][2] and edit['source_unchanged'], BLEND)
    check(rig['markers'] == [[a, f'S{i:02}'] for i, (a, _) in enumerate(WINDOWS, 1)], 'Markers')
    check((rig['frames'], rig['fps'], rig['bones'], rig['armatures']) == (432, 24, 75, 3), 'Rig')
    check(rig['external_dependencies'] == rig['check_alerts'] == 0, 'Rig checks')
    poses = table(base + 'contact.csv')
    expected = {(f, who, side) for f in range(1, 433)
                for who in ('Kit', 'Rowan', 'Bo') for side in ('R', 'L')}
    check(len(poses) == len(expected) == rig['hands'], 'Hand count')
    check({(int(p['frame']), p['actor'], p['side']) for p in poses} == expected, 'Hand keys')
    check(sum(int(p['alert']) for p in poses) == 0, 'Contact alerts')
    check(sum(p['contact'] != 'free' for p in poses) == rig['contact_samples'], 'Contacts')
    arms = table(base + 'arms.csv')
    key = lambda r: (int(r['frame']), r['actor'], r['side'])
    lookup = {key(r): r for r in poses}
    check(len(arms) == len(expected) and {key(r) for r in arms} == expected, 'Arm keys')
    for arm in arms:
        pose = lookup[key(arm)]
        check(arm['shot'] == pose['shot'] and
              all(arm['target_' + a] == pose['target_' + a] for a in 'xyz'), 'Arm target')
        mesh = [float(arm['palm_mesh_' + a]) for a in 'xyz']
        goal = [float(arm['target_' + a]) for a in 'xyz']
        err = float(arm['palm_mesh_to_target_mm'])
        check(0 <= err < .002 and abs(1000 * math.dist(mesh, goal) - err) < .0003, 'Glove')
    tracks = table(base + 'tracks.csv')
    check([int(r['frame']) for r in tracks] == list(range(1, 433)), 'Tracks')
    gaps = [float(r['chest_gap']) for r in tracks[248:335]]
    check(gaps == sorted(gaps) and gaps[-1] - gaps[0] > 1.8, 'Separation')
    rays = table(base + 'visibility.csv')
    check(sum(int(r['first_hits']) for r in rays) == rig['rays'] == 250, 'Rays')
    surfaces = report(base + 'surfaces.json')
    check(surfaces['off_grip_samples'] == 0 and surfaces['frames'] == 432, 'Surfaces')
    for n in (123, 165, 246):
        check(f'08_preview/stills/side-{n}.png' in files, 'Inspection view')
    edits = table(base + 'cuts.csv')
    check('08_preview/cuts.png' in files and 'tools/cuts.py' in files, 'Cut references')
    check([(int(r['out_frame']), int(r['in_frame']), int(r['held_contacts'])) for r in edits]
          == [(84, 85, 0), (191, 192, 4), (319, 320, 0)], 'Cut timing')


def package(files, index_bytes):
    needed = [BLEND, MOVIE, 'rights/ORIGIN.md', 'rights/BOM.md', 'rights/ATTACHMENT.md',
              '05_edit/assemble.py', '05_edit/README.md', '01_project/README.md',
              '02_assets/README.md', '03_cache/README.md', '06_audio/README.md',
              '01_project/source/make.py', 'tools/render.py', '08_preview/paths.svg',
              '08_preview/view.html']
    for name in needed:
        check(name in files, name)
    check([name for name in files if name.endswith('.blend')] == [BLEND], 'Blender files')
    renders = [row[2] for key, row in files.items() if key.startswith('04_render/')]
    check(len(renders) == len(set(renders)) == 432, 'Render count or repeated image')
    rows = table('shotlist.csv')
    check(len(rows) == 4, 'Shot count')
    shots = [verify_shot(i, row, files) for i, row in enumerate(rows, 1)]
    check(report('08_preview/proof/summary.json') == {
        'checked': 15, 'identical_files': 15, 'differences': []
    }, 'Frame comparison')
    verify_clip(MOVIE, 432, [1280, 720], files)
    verify_motion(files)
    return {
        'title': '黄线两侧 / Yellow Lines', 'description': '物流仓库内两人扭打，第三人上前分开',
        'project': {'path': BLEND, 'sha256': files[BLEND][2], 'software': 'Blender 4.5.18 LTS',
                    'build': '4b433dc91dcc', 'scene': 'Yellow Lines | Bay 06',
                    'units': 'METRIC', 'scale': 1.0, 'rigs': 3, 'bones': 75, 'arm_ik': 6},
        'timeline': {'first': 1, 'last': 432, 'fps': 24, 'seconds': 18,
                     'shotlist': 'shotlist.csv', 'shots': shots},
        'render': {'size': [1280, 720], 'format': 'PNG RGB 16-bit per channel',
                   'engine': 'Cycles CPU', 'samples': 24, 'denoise': True,
                   'view': 'AgX', 'look': 'AgX - Medium High Contrast', 'exposure': -0.44,
                   'review_output': '//../04_render/Review/PL_', 'sequence': '04_render/Sxx/YL_NNNN.png'},
        'resources': {'external_assets': [], 'linked_libraries': [], 'simulation_caches': [],
                      'required_addons': [], 'notes': ['02_assets/README.md', '03_cache/README.md']},
        'edit': {'entry': '05_edit/assemble.py', 'software': ['CPython 3.12.10', 'PyAV 18.0.0',
                 'Pillow 10.4.0', 'FFmpeg libx264'], 'audio': [], 'method': 'cuts only'},
        'movie': {'path': MOVIE, 'sha256': files[MOVIE][2], 'format': 'H.264 BT.709 yuv420p'},
        'validation': {'reports': '08_preview/reports', 'motion': '08_preview/paths.svg',
                       'alternate_angles': '08_preview/stills', 'proof': '08_preview/proof/summary.json',
                       'cuts': '08_preview/cuts.png', 'cut_table': '08_preview/reports/cuts.csv',
                       'hand_geometry': '08_preview/reports/arms.csv'},
        'rights': {'original_ai_assisted': True, 'third_party_creative_assets': [],
                   'grant': 'rights/ORIGIN.md', 'tools': 'rights/BOM.md',
                   'attachment': 'rights/ATTACHMENT.md', 'signed': False,
                   'scope': '委托方和指定客户依约检查、修改、渲染、训练、评测及改编，具体以授权说明为准'},
        'inventory': {'path': INDEX, 'sha256': hashlib.sha256(index_bytes).hexdigest(),
                      'files': len(files), 'bytes': sum(row[1] for row in files.values()),
                      'excludes': [MANIFEST, INDEX]},
    }


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('--create', action='store_true', help='Build the two indexes only if absent')
    options = args.parse_args()
    index, manifest = ROOT / INDEX, ROOT / MANIFEST
    if options.create:
        check(not index.exists() and not manifest.exists(), 'Indexes already exist')
    files = inventory()
    buf = io.StringIO(newline='')
    writer = csv.writer(buf, lineterminator='\n')
    writer.writerow(('path', 'group', 'bytes', 'sha256'))
    writer.writerows((name, *fields) for name, fields in files.items())
    packed = buf.getvalue().encode('utf8')
    if not options.create:
        if index.read_bytes() != packed:
            known = {r['path']: (r['group'], int(r['bytes']), r['sha256']) for r in table(INDEX)}
            diff = [k for k in sorted(known.keys() | files.keys()) if known.get(k) != files.get(k)]
            raise ValueError(f'Inventory mismatch. Check encoding and files {diff[:10]}')
    info = package(files, packed)
    encoded = (json.dumps(info, indent=2, ensure_ascii=False) + '\n').encode('utf8')
    if options.create:
        with index.open('xb') as stream:
            stream.write(packed)
        with manifest.open('xb') as stream:
            stream.write(encoded)
    check(manifest.read_bytes() == encoded and index.read_bytes() == packed, 'Index digest')
    print('OK', len(files), 'payload files, 432 distinct RGB16 frames, 4 shots,',
          '15 re-render matches, 5 video records. Manifest SHA256', digest(manifest))


if __name__ == '__main__':
    main()
