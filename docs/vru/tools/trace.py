"""Decode the Zoinkity post-transaction log format. All offsets refer to wire order."""
import csv
from collections import Counter
from math import gcd
import struct


def require(condition, message):
    if not condition:
        raise ValueError(message)


def crc8(data):
    reg = 0
    for byte in data:
        reg ^= byte
        for _ in range(8):
            reg = ((reg << 1) ^ (0x85 if reg & 128 else 0)) & 255
    return reg


def address_check(value):
    require(0 <= value < 2048, 'expected 11-bit value')
    reg = 0
    for shift in range(10, -6, -1):
        bit = (value >> shift) & 1 if shift >= 0 else 0
        reg = ((reg << 1 | bit) ^ (0x15 if reg & 16 else 0)) & 31
    return reg


def packet(line):
    nt, nr, tx, rx = line.split()[0].split('.')
    tx, rx = bytes.fromhex(tx), bytes.fromhex(rx)
    require(len(tx) == int(nt, 16) and len(rx) == int(nr, 16), 'length fields')
    op = tx[0]
    sizes = {0: (1, 3), 255: (1, 3), 9: (3, 37), 10: (23, 1),
             11: (3, 3), 12: (7, 1), 13: (3, 1)}
    require(sizes.get(op) == (len(tx), len(rx)), 'unexpected command or size')
    if 9 <= op <= 13:
        addr = int.from_bytes(tx[1:3], 'big')
        require(address_check(addr >> 5) == (addr & 31), 'address CRC')
    if 9 <= op <= 12:
        require(crc8(rx[:-1] if op in (9, 11) else tx[3:]) == rx[-1], 'data CRC')
    return op, tx, rx


def result(rx):
    require(len(rx) == 37 and rx[-1] == crc8(rx[:-1]), 'result length or CRC')
    # Keep the constant prefix opaque. The last word is separate from the five pairs.
    words = struct.unpack_from('<16H', rx, 4)
    require(words[1] <= 5, 'candidate count')
    return [rx[:4].hex(), *words]


def frames(code):
    require(3 <= code <= 0x43B and code % 3 == 0, f'out-of-table unit {code:04X}')
    if code <= 6 or code >= 0x426:
        return 1
    return 2 if 0x369 <= code <= 0x3d8 else 3


def validate(record):
    require(len(record) >= 4 and len(record) == record[1]+3, 'record size')
    require(sum(record) % 65536 == 0, 'record checksum')
    require(sum(map(frames, record[2:-1])) == record[0], 'frame count')


def hx(words):
    return ' '.join(f'{v:04X}' for v in words)


def registration(data, region):
    require(len(data) in ((80,) if region == 'US' else (20, 40)), 'registration length')
    words = struct.unpack(f'<{len(data)//2}H', data)
    pos = next((i for i, w in enumerate(words) if w), len(words))
    require(words[pos:pos+2] == (3, 0) and words[-1] == 0, 'expected registration envelope')
    body = words[pos+2:-1]
    require(bool(body), 'missing entry')
    if region == 'US':
        validate(body)
        return hx(body)
    return b''.join(v.to_bytes(2, 'big') for v in body).decode('shift_jis')


def table(path, header, rows):
    with path.open('w', encoding='utf-8', newline='') as handle:
        writer = csv.writer(handle, lineterminator='\n')
        writer.writerow(header.split())
        writer.writerows(rows)


def decode(path, region, out):
    counts = Counter()
    reads, entries, events, gaps, runs = [], [], [], [], []
    buffer = bytearray()
    first_line = 0
    dictionary = -1
    def flush():
        if buffer:
            value = registration(buffer, region)
            entries.append((dictionary, first_line, len(buffer)//20, value))
            buffer.clear()
    lines = path.read_text(encoding='utf-8-sig').splitlines()
    for n, line in enumerate(lines, 1):
        if not line.strip():
            continue
        if line.strip() in ('Bad Packet', 'FD'):
            gaps.append((n, line.strip()))
            events.append((n, line.strip(), '', '', ''))
            continue
        try:
            op, tx, rx = packet(line)
            counts[f'{op:02X}'] += 1
            detail = ''
            if op != 10:
                flush()
            if op == 10:
                if not buffer:
                    first_line = n
                buffer.extend(tx[3:])
                detail = f'block {len(buffer)//20}'
            elif op == 12:
                cmd, arg = struct.unpack('<HH', tx[3:])
                detail = f'{cmd:04X} {arg:04X}'
                if cmd == 2:
                    dictionary += 1
                    runs.append(arg)
            elif op == 11:
                detail = f'{int.from_bytes(rx[:2], "little"):04X}'
            elif op == 13:
                detail = f'{int.from_bytes(tx[1:], "big") >> 5:03X}'
            elif op == 9:
                reads.append((n, *result(rx)))
            events.append((n, f'{op:02X}', tx.hex(), rx.hex(), detail))
        except (ValueError, IndexError) as exc:
            raise ValueError(f'{path.name} line {n}: {exc}') from exc
    flush()
    table(out/f'{region}-events.csv', 'line op tx rx decoded', events)
    table(out/f'{region}-registrations.csv', 'load first_line blocks record_or_kana', entries)
    pairs = ' '.join(f'slot{i} distance{i}' for i in range(5))
    table(out/f'{region}-results.csv',
          f'line prefix warning valid level relative ms {pairs} trailer', reads)
    return dict(counts=dict(sorted(counts.items())), markers=gaps,
                requested=runs, observed=[sum(row[0] == i for row in entries) for i in range(len(runs))],
                results=len(reads), duration_gcd_ms=gcd(*(row[6] for row in reads)),
                warnings=dict(Counter(f'{row[2]:04X}' for row in reads)),
                valid=dict(Counter(row[3] for row in reads))), entries
