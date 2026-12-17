import os
import sys


def _read():
    try:
        names = [n for n in os.listdir('/input') if n.endswith('.in')]
    except Exception:
        names = []
    if names:
        stem = os.path.splitext(names[0])[0]
        with open(os.path.join('/input', names[0]), 'rb') as fh:
            return fh.read(), stem
    return sys.stdin.buffer.read(), None


def _write(data, stem):
    if stem is not None:
        os.makedirs('/output', exist_ok=True)
        with open(os.path.join('/output', stem + '.out'), 'wb') as fh:
            fh.write(data)
    else:
        sys.stdout.buffer.write(data)


# Bitmask tables: row, column and box index for each of the 81 cells.
ROWS = [i // 9 for i in range(81)]
COLS = [i % 9 for i in range(81)]
BOXS = [(i // 27) * 3 + (i % 9) // 3 for i in range(81)]


def solve(puzzle):
    grid = [0] * 81
    row_mask = [0] * 9
    col_mask = [0] * 9
    box_mask = [0] * 9
    empties = []
    for i, ch in enumerate(puzzle):
        if ch == 46:  # '.'
            empties.append(i)
        else:
            d = ch - 48
            grid[i] = d
            bit = 1 << (d - 1)
            row_mask[ROWS[i]] |= bit
            col_mask[COLS[i]] |= bit
            box_mask[BOXS[i]] |= bit

    def search(k):
        if k == len(empties):
            return True
        # MRV: pick the remaining empty cell with fewest candidates.
        best_pos = k
        best_avail = 0
        best_cnt = 10
        for pos in range(k, len(empties)):
            cell = empties[pos]
            avail = (~(row_mask[ROWS[cell]] | col_mask[COLS[cell]] | box_mask[BOXS[cell]])) & 0x1FF
            cnt = avail.bit_count()
            if cnt == 0:
                return False
            if cnt < best_cnt:
                best_cnt = cnt
                best_pos = pos
                best_avail = avail
                if cnt == 1:
                    break
        empties[k], empties[best_pos] = empties[best_pos], empties[k]
        cell = empties[k]
        r, c, b = ROWS[cell], COLS[cell], BOXS[cell]
        avail = best_avail
        while avail:
            bit = avail & -avail
            avail ^= bit
            d = bit.bit_length()  # bit == 1 << (d-1), so bit_length == d
            grid[cell] = d
            row_mask[r] |= bit
            col_mask[c] |= bit
            box_mask[b] |= bit
            if search(k + 1):
                return True
            row_mask[r] ^= bit
            col_mask[c] ^= bit
            box_mask[b] ^= bit
            grid[cell] = 0
        empties[k], empties[best_pos] = empties[best_pos], empties[k]
        return False

    search(0)
    return bytes(48 + d for d in grid)


def main():
    data, stem = _read()
    parts = data.split()
    if not parts:
        _write(b'', stem)
        return
    t = int(parts[0])
    out = [solve(p) for p in parts[1:1 + t]]
    _write(b'\n'.join(out) + (b'\n' if out else b''), stem)


if __name__ == '__main__':
    main()
