import os
import sys


def _read():
    # Grading runs read /input/<id>.in; local checks pipe stdin instead.
    in_dir = '/input'
    try:
        files = sorted(f for f in os.listdir(in_dir) if f.endswith('.in'))
    except OSError:
        files = []
    if files:
        name = files[0]
        stem = name[:-3]
        with open(os.path.join(in_dir, name), 'rb') as fh:
            payload = fh.read()
        return payload, stem
    return sys.stdin.buffer.read(), None


def _write(data, stem):
    # Mirror the input mode: file out under /output, else stdout.
    if stem is None:
        sys.stdout.buffer.write(data)
        return
    out_dir = '/output'
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, stem + '.out')
    with open(path, 'wb') as fh:
        fh.write(data)


# Bitmask tables: row, column and box index for each of the 81 cells.
ROWS = [i // 9 for i in range(81)]
COLS = [i % 9 for i in range(81)]
BOXS = [(i // 27) * 3 + (i % 9) // 3 for i in range(81)]


def solve(puzzle):
    # Puzzle arrives as bytes: '.' is 46, digits '1'..'9' are 49..57.
    grid = [0] * 81
    used_row = [0] * 9
    used_col = [0] * 9
    used_box = [0] * 9
    blanks = []
    for idx, byte in enumerate(puzzle):
        if byte == 46:
            blanks.append(idx)
            continue
        digit = byte - 48
        grid[idx] = digit
        mask_bit = 1 << (digit - 1)
        used_row[ROWS[idx]] |= mask_bit
        used_col[COLS[idx]] |= mask_bit
        used_box[BOXS[idx]] |= mask_bit

    def search(depth):
        # Depth-first search; always branch on the blank cell with the
        # fewest remaining candidates (minimum remaining values).
        if depth == len(blanks):
            return True
        chosen = depth
        chosen_options = 0
        fewest = 10
        for pos in range(depth, len(blanks)):
            cell = blanks[pos]
            taken = used_row[ROWS[cell]] | used_col[COLS[cell]] | used_box[BOXS[cell]]
            options = (~taken) & 0x1FF
            count = options.bit_count()
            if count == 0:
                return False
            if count < fewest:
                fewest = count
                chosen = pos
                chosen_options = options
                if count == 1:
                    break
        blanks[depth], blanks[chosen] = blanks[chosen], blanks[depth]
        cell = blanks[depth]
        r = ROWS[cell]
        c = COLS[cell]
        b = BOXS[cell]
        options = chosen_options
        while options:
            bit = options & -options
            options ^= bit
            digit = bit.bit_length()
            grid[cell] = digit
            used_row[r] |= bit
            used_col[c] |= bit
            used_box[b] |= bit
            if search(depth + 1):
                return True
            used_row[r] ^= bit
            used_col[c] ^= bit
            used_box[b] ^= bit
            grid[cell] = 0
        blanks[depth], blanks[chosen] = blanks[chosen], blanks[depth]
        return False

    search(0)
    return bytes(48 + d for d in grid)


def main():
    payload, stem = _read()
    tokens = payload.split()
    if not tokens:
        _write(b'', stem)
        return
    total = int(tokens[0])
    answers = []
    for puzzle in tokens[1:1 + total]:
        answers.append(solve(puzzle))
    body = b'\n'.join(answers)
    if answers:
        body += b'\n'
    _write(body, stem)


if __name__ == '__main__':
    main()
