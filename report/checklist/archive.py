"""Read the pinned Housekeep release without evaluating its NumPy object pickle."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
import pickletools
import struct
from urllib.request import urlopen

BASE = Path(__file__).resolve().parent
CACHE = BASE / '_input'
REV = 'ff57c791412ef11f1b66cafb242426afaf74f0a3'
URL = f'https://raw.githubusercontent.com/yashkant/housekeep/{REV}/cos_eor/scripts/orm/amt_data/'
DIGESTS = {
    'data.npy': '40d083e88eaf4d2eee644c35525c48c44668626f409dd7e76bf99f64aba8f2ca',
    'splits.yaml': 'f165ec11c3ab30000c132ddbe57263f70184d7923d1e6396fcabbdd74e7c7872',
    'objects.txt': '281f16acada462a3cd14337c6747909fe8e2806c32ca4847e853e72bdb877d2f',
    'room_recep.txt': '0d02c90240a11b949d86ace4a3232d91d8e7fb9737f2c747c9df7fc69ce4bbe4',
}


def source(name, directory=CACHE):
    path = directory / name
    data = path.read_bytes() if path.exists() else urlopen(URL + name, timeout=45).read(4_000_000)
    if sha256(data).hexdigest() != DIGESTS[name]:
        raise ValueError(f'not the pinned Housekeep file: {name}')
    if not path.exists():
        directory.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return data


@dataclass(frozen=True)
class Response:
    obj: str
    room: str
    slot: int  # zero based; local to this object-room ONLY
    first: int
    ranks: tuple[int, ...]

    @property
    def context(self):
        return self.room, self.first

    @property
    def remaining(self):
        return tuple(j for j, v in enumerate(self.ranks) if v > 0 and j != self.first)


def coherent(ranks):
    for sign in (1, -1):
        values = sorted(sign * v for v in ranks if sign * v > 0)
        if values != list(range(1, 1 + len(values))):
            return False
    return True


def load(relaxed=False, directory=CACHE):
    # The digest locks this single layout: one little-endian C-order int64 buffer,
    # UTF-32-LE object strings and room|receptacle strings in source order.
    raw = source('data.npy', directory)
    ops = [(o.name, v) for o, v, _ in pickletools.genops(raw[128:])]
    (buffer,) = [v for op, v in ops if op == 'BINBYTES']
    objects = [v.decode('utf-32le') for op, v in ops if op == 'SHORT_BINBYTES' and len(v) > 1]
    locations = [v for op, v in ops if op == 'BINUNICODE' and '|' in v and len(v) > 1]
    assert objects == source('objects.txt', directory).decode().splitlines()
    assert locations == source('room_recep.txt', directory).decode().replace(' ', '_').splitlines()
    assert (len(set(objects)), len(set(locations)), len(buffer)) == (269, 128, 128 * 269 * 10 * 8)
    i = ops.index(('BININT2', 269))
    assert ops[i-1:i+3] == [('BININT1', 128), ('BININT2', 269), ('BININT1', 10), ('TUPLE3', None)]
    groups = source('splits.yaml', directory).decode().split('scenes:')[0].splitlines()
    split = {}
    for line in groups[1:]:
        if line.endswith(':'):
            part = line.strip()[:-1]
            assert part in {'train', 'val', 'test'}
        else:
            assert line.startswith('  - ') and line[4:] not in split
            split[line[4:]] = part
    assert set(objects) == set(split)
    indices, menus = defaultdict(list), defaultdict(list)
    for i, pair in enumerate(locations):
        room, loc = pair.split('|')
        indices[room].append(i)
        menus[room].append(loc)
    assert len(menus) == 17
    parts, audit = defaultdict(list), defaultdict(Counter)
    for j, obj in enumerate(objects):
        part = split[obj]
        counts = audit[part]
        counts['objects'] += 1
        for room, columns in indices.items():
            ranks = [struct.unpack_from('<10q', buffer, 80 * (i * len(objects) + j)) for i in columns]
            for k, row in enumerate(zip(*ranks, strict=True)):
                counts['raw'] += 1
                ok = coherent(row)
                counts['incoherent'] += int(not ok)
                if not relaxed and not ok:
                    counts['filtered_ranks'] += 1
                elif max(row) <= 0:
                    counts['no_positive'] += 1
                elif row.count(1) != 1:
                    counts['no_unique_first'] += 1
                else:
                    counts['kept'] += 1
                    parts[part].append(Response(obj, room, k, row.index(1), row))
    return dict(menus), dict(parts), dict(audit)


if __name__ == '__main__':
    print(load()[2])
