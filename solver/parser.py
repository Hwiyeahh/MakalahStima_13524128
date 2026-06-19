"""
Baca file puzzle dan cetak grid/state
Format input: angka dipisahkan spasi, '.' atau '0' untuk sel kosong
"""

def load_puzzle(filepath):
    grid = []
    clues = []

    with open(filepath, 'r') as f:
        for r, line in enumerate(f):
            line = line.strip()
            if not line:
                continue

            tokens = line.split()
            row = []
            for c, token in enumerate(tokens):
                if token in ('.', '0'):
                    row.append(0)
                else:
                    val = int(token)
                    row.append(val)
                    clues.append((r, c, val))
            grid.append(row)

    return grid, clues


def print_grid(grid):
    max_val = max(max(row) for row in grid) if grid else 9
    width = max(2, len(str(max_val)))
    for row in grid:
        print(' '.join(f'{str(x) if x > 0 else ".":>{width}}' for x in row))


def print_state(solution, n_rows, n_cols):
    display = [['.'] * n_cols for _ in range(n_rows)]

    for idx, rect in enumerate(solution, 1):
        for r, c in rect.cells:
            display[r][c] = str(idx)

    width = max(2, len(str(len(solution))))

    for row in display:
        print(' '.join(f'{cell:>{width}}' for cell in row))