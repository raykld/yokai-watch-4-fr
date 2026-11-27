"""Modifie une zone d'une texture G4TX (NXTCH, BC7, rangement « block-linear » de la Switch).

Kuriimu2 sait lire ces textures mais plante à l'enregistrement : ce script réécrit directement
les blocs BC7 d'une zone rectangulaire à partir d'un PNG de même taille.

Usage :
  python -X utf8 travail/g4tx_bc7.py verifier <texture.g4tx> <reference.png>
  python -X utf8 travail/g4tx_bc7.py ecrire <texture.g4tx> <image.png> <x0> <y0> <x1> <y1> <sortie.g4tx>
"""
import struct, sys
from PIL import Image

W4 = [0, 4, 9, 13, 17, 21, 26, 30, 34, 38, 43, 47, 51, 55, 60, 64]


def info(data):
    i = data.index(b'NXTCH000')
    size = struct.unpack_from('<I', data, i + 8)[0]
    w, h = struct.unpack_from('<II', data, i + 0x14)
    fmt = struct.unpack_from('<I', data, i + 0x24)[0]
    start = len(data) - 480 if False else None
    return i, size, w, h, fmt


def data_offset(data, nx, size):
    # Les données suivent l'en-tête NXTCH (0x100 octets) : vérifié sur title00_03 (0xE0 + 0x100 = 0x1E0).
    return nx + 0x100


def block_addr(x, y, wblocks, bh=16, bpp=16):
    gobs_x = (wblocks * bpp + 63) // 64
    xb = x * bpp
    gob_x, gob_y = xb // 64, y // 8
    off = ((gob_y // bh) * gobs_x * bh + gob_x * bh + gob_y % bh) * 512
    xi, yi = xb % 64, y % 8
    off += (xi // 32) * 256 + (yi // 2) * 64 + ((xi % 32) // 16) * 32 + (yi % 2) * 16 + (xi % 16)
    return off


def bits_get(v, pos, n):
    return (v >> pos) & ((1 << n) - 1)


def decode_mode6(blk):
    v = int.from_bytes(blk, 'little')
    if v & 0x7F != 0x40:
        return None
    pos = 7
    comp = []
    for _ in range(8):
        comp.append(bits_get(v, pos, 7)); pos += 7
    p0, p1 = bits_get(v, pos, 1), bits_get(v, pos + 1, 1); pos += 2
    e0 = [(comp[0] << 1) | p0, (comp[2] << 1) | p0, (comp[4] << 1) | p0, (comp[6] << 1) | p0]
    e1 = [(comp[1] << 1) | p1, (comp[3] << 1) | p1, (comp[5] << 1) | p1, (comp[7] << 1) | p1]
    px = []
    for i in range(16):
        n = 3 if i == 0 else 4
        idx = bits_get(v, pos, n); pos += n
        w = W4[idx]
        px.append(tuple(((64 - w) * a + w * b + 32) >> 6 for a, b in zip(e0, e1)))
    return px


def encode_mode6(px):
    """px : 16 tuples RGBA (ligne par ligne). Encodeur simple : extrémités = min/max par canal."""
    best = None
    lo = [min(p[c] for p in px) for c in range(4)]
    hi = [max(p[c] for p in px) for c in range(4)]
    for p0 in (0, 1):
        for p1 in (0, 1):
            c0 = [max(0, min(127, (lo[c] - p0 + 1) // 2)) for c in range(4)]
            c1 = [max(0, min(127, (hi[c] - p1 + 1) // 2)) for c in range(4)]
            e0 = [(c << 1) | p0 for c in c0]; e1 = [(c << 1) | p1 for c in c1]
            pal = [tuple(((64 - w) * a + w * b + 32) >> 6 for a, b in zip(e0, e1)) for w in W4]
            idx, err = [], 0
            for p in px:
                d = [sum((p[c] - q[c]) ** 2 for c in range(4)) for q in pal]
                k = min(range(16), key=d.__getitem__); idx.append(k); err += d[k]
            if best is None or err < best[0]:
                best = (err, c0, c1, p0, p1, idx)
    _, c0, c1, p0, p1, idx = best
    if idx[0] >= 8:  # l'indice d'ancrage doit tenir sur 3 bits : on échange les extrémités
        c0, c1, p0, p1 = c1, c0, p1, p0
        idx = [15 - k for k in idx]
    v, pos = 0x40, 7
    for c in range(4):
        v |= c0[c] << pos; pos += 7
        v |= c1[c] << pos; pos += 7
    v |= p0 << pos; v |= p1 << (pos + 1); pos += 2
    for i, k in enumerate(idx):
        n = 3 if i == 0 else 4
        v |= k << pos; pos += n
    return v.to_bytes(16, 'little')


def main():
    cmd, tex = sys.argv[1], sys.argv[2]
    data = bytearray(open(tex, 'rb').read())
    nx, size, w, h, fmt = info(data)
    base = data_offset(data, nx, size)
    wb = (w + 3) // 4
    img = Image.open(sys.argv[3]).convert('RGBA')
    assert img.size == (w, h), (img.size, w, h)
    pix = img.load()
    if cmd == 'verifier':
        err = n = 0
        for by in range(0, (h + 3) // 4, 17):
            for bx in range(0, wb, 23):
                px = decode_mode6(data[base + block_addr(bx, by, wb): base + block_addr(bx, by, wb) + 16])
                if px is None:
                    continue
                for i, q in enumerate(px):
                    x, y = bx * 4 + i % 4, by * 4 + i // 4
                    if x < w and y < h:
                        err += sum(abs(a - b) for a, b in zip(q, pix[x, y])); n += 1
        print(f'format 0x{fmt:x}, {w}x{h}, écart moyen par pixel : {err / max(n, 1):.2f} sur {n} pixels')
        return
    x0, y0, x1, y1 = map(int, sys.argv[4:8])
    count = 0
    for by in range(y0 // 4, (y1 + 3) // 4):
        for bx in range(x0 // 4, (x1 + 3) // 4):
            px = [pix[min(bx * 4 + i % 4, w - 1), min(by * 4 + i // 4, h - 1)] for i in range(16)]
            a = base + block_addr(bx, by, wb)
            data[a:a + 16] = encode_mode6(px); count += 1
    open(sys.argv[8], 'wb').write(data)
    print(f'{count} blocs réécrits')


if __name__ == '__main__':
    main()
