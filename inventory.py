"""Read-only, offline inventory. Writes a CSV to stdout, never exports device data."""
import argparse
import csv
from hashlib import sha256
from pathlib import Path
import re
import sys

DEFAULT = Path('/System/Library/DriverExtensions/com.apple.DriverKit-AppleBCMWLAN.dext/Firmware')
KEYS = (b'enable_ppkt_rxiq', b'ppkt_rxiq_bw', b'sample_collect_buf_sz', b'phy_rxiqest_sweep')
HEADER = ['rev', 'file', 'bytes', 'sha256', 'ucode_tag'] + [name.decode() for name in KEYS]


def resolved(folder, suffix):
    """Count each resolved path once, and keep file reads inside the revision folder."""
    found = set()
    for alias in folder.glob('*' + suffix):
        path = alias.resolve(strict=True)
        if not path.is_relative_to(folder.resolve()) or not path.is_file():
            raise ValueError(f'Unexpected file or external link in {folder.name}')
        found.add(path)
    return sorted(found)


def summarize(configs):
    distinct = set()
    matches = 0
    for data in configs:
        distinct.add(sha256(data).digest())
        lines = data.splitlines()
        matches += (b'enable_ppkt_rxiq=1' in lines and b'ppkt_rxiq_bw=12' in lines)
    return distinct, matches


def row(rev, path):
    blob = path.read_bytes()
    tag = re.search(rb'<UCODE-TAG>[^\0]{1,120}?OlympicAXUcode_(\d+_\d+@\d+)', blob)
    return [rev, path.name, len(blob), sha256(blob).hexdigest(),
            tag[1].decode() if tag else 'unknown', *(blob.count(k) for k in KEYS)]


def inventory(root):
    rows, counts, distinct = [], [], set()
    for folder in sorted(root.glob('C-4388__s-*')):
        if not folder.is_dir() or not folder.resolve().is_relative_to(root.resolve()):
            raise ValueError('Unexpected revision directory')
        rev = folder.name.split('__s-')[-1]
        paths = resolved(folder, '.txt')
        ids, matches = summarize(p.read_bytes() for p in paths)
        distinct.update(ids)
        counts.append([rev, len(paths), len(ids), matches])
        rows.extend(row(rev, p) for p in resolved(folder, '.trx'))
    if not rows:
        raise ValueError('No BCM4388 TRX images. Pass the Firmware parent folder to --root.')
    counts.append(['ALL', sum(c[1] for c in counts), len(distinct), sum(c[3] for c in counts)])
    return rows, counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=DEFAULT)
    parser.add_argument('--configs', action='store_true', help='Show configuration counts instead')
    args = parser.parse_args()
    try:
        rows, counts = inventory(args.root)
    except (OSError, ValueError, RuntimeError) as err:
        parser.error(str(err))
    writer = csv.writer(sys.stdout, lineterminator='\n')
    if args.configs:
        writer.writerow(['rev','resolved_paths','unique_sha256','paths_with_both_1_and_12'])
        writer.writerows(counts)
    else:
        writer.writerow(HEADER)
        writer.writerows(rows)


if __name__ == '__main__':
    main()
