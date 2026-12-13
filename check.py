"""Compare one local BCM4388 TRX to published observations. No device I/O."""
import argparse
import csv
from hashlib import sha256
from pathlib import Path
from struct import unpack_from
from inventory import DEFAULT, KEYS

DATA = Path(__file__).resolve().parent / 'data'
BASE = 0x200000
# File offsets determined on the reference images. Never look up offsets by name alone.
SITES = {
    ('B0','miyake.trx'): (421870,595406),
    ('B0','tokara.trx'): (422470,596006),
    ('C0','mahoganya.trx'): (326428,481858),
    ('C0','miyake.trx'): (409026,568594),
    ('C0','tokara.trx'): (409274,568842),
    ('C2','guam.trx'): (369040,None),
    ('C2','paradise.trx'): (368760,None),
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def branch(blob, i):
    """Decode a known Thumb-2 BL or B.W, including the signed displacement."""
    a,b = unpack_from('<HH',blob,i)
    require(a & 0xf800 == 0xf000 and b & 0x9000 == 0x9000, 'Unexpected branch')
    s = (a >> 10) & 1
    i1 = 1 ^ ((b >> 13) & 1) ^ s
    i2 = 1 ^ ((b >> 11) & 1) ^ s
    delta = i1 << 23 | i2 << 22 | (a & 1023) << 12 | (b & 2047) << 1
    return BASE + i + 4 + delta - (s << 24)


def tables(blob):
    # Five consecutive literal pointers in the guam build, in instruction order.
    pointers = unpack_from('<5I',blob,0x5e100)
    require(all(a-b == 8 for a,b in zip(pointers,pointers[1:])), 'Table stride')
    values = []
    for p in pointers:
        require(BASE <= p <= BASE + len(blob)-8, 'Table outside image')
        row = unpack_from('<4H',blob,p-BASE)
        a,b,c,d = row
        require(a == b != c == d, 'Unexpected grouping')
        values.append(row)
    return values


def inspect(blob):
    digest = sha256(blob).hexdigest()
    with (DATA/'images.csv').open() as f:
        matches = [r for r in csv.DictReader(f) if r['sha256'] == digest]
    require(len(matches)==1, 'Unknown SHA-256. Stop here. Use inventory.py for other builds.')
    row = matches[0]
    key = row['rev'],row['file']
    for name in KEYS:
        require(blob.count(name) == int(row[name.decode()]), 'Marker count changed')
    mask, shift = SITES[key]
    signature = blob[mask:mask+16]
    require(sha256(signature).hexdigest() ==
            'db9c6a422cc6242799f83184cf039a9123922decbd7d16e5f9a2be891ae45c1c'
            and blob.count(signature)==1, 'Bit selection pattern')
    index = branch(blob,mask-8)
    report = [' '.join(key), digest, 'One matching bit selection sequence']
    if shift is not None:
        require(sha256(blob[shift:shift+8]).hexdigest() ==
                '7349293571972b50f785148adfaed01b4ef9aef06b1eb30137e38cd84a8e8c5c',
                'Arithmetic sequence')
        require(index == branch(blob,shift-4), 'Different index functions')
        report.append('Same branch target before bit selection and width arithmetic')
    else:
        report.append('No mapped arithmetic site for C2. Width labels remain a hypothesis.')
    if key == ('C2','guam.trx'):
        require(branch(blob,0x5e0a4) == index, 'Index function differs at table reader')
        report.extend(' '.join(map(str, r)) for r in tables(blob))
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('image',nargs='?',type=Path,default=DEFAULT/'C-4388__s-C2/guam.trx')
    args = parser.parse_args()
    try:
        print(*inspect(args.image.read_bytes()),sep='\n')
    except (ValueError,OSError) as exc:
        parser.error(str(exc))
