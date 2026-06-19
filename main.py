"""
Main program - interaktif, simpan output ke file
"""

import sys
import os
import io
from datetime import datetime

from solver.parser import load_puzzle, print_grid, print_state
from solver.naive_solver import solve_naive
from solver.mrv_solver import solve_mrv

output_lines = []

def log(msg):
    print(msg)
    output_lines.append(msg)


def capture_and_log(func, *args, **kwargs):
    old_stdout = sys.stdout
    sys.stdout = io.StringIO()
    try:
        func(*args, **kwargs)
        captured = sys.stdout.getvalue()
    finally:
        sys.stdout = old_stdout
    if captured:
        # Potong newline di akhir biar rapi
        log(captured.rstrip('\n'))


def print_solution_grid(grid, solution):
    if not solution:
        log("(Tidak ada solusi untuk divisualisasi)")
        return
    log("\nFinal Solution Layout:")
    capture_and_log(print_state, solution, len(grid), len(grid[0]))
    log("\nRectangle details:")
    for idx, rect in enumerate(solution, 1):
        log(f"  {idx}. Clue at ({rect.clue_row},{rect.clue_col}) -> "
            f"{rect.height}x{rect.width} (area={rect.area})")


def get_user_input():
    log("=" * 50)
    log("SHIKAKU SOLVER")
    log("=" * 50)

    path = input("Masukkan path file puzzle: ").strip()
    if not path:
        log("Path tidak boleh kosong.")
        sys.exit(1)

    mode = input("Mau pake solver apa? (naive/mrv/both): ").strip().lower()
    if mode not in ('naive', 'mrv', 'both'):
        mode = 'both'

    debug = input("Tampilkan langkah-langkah? (y/n): ").strip().lower()
    debug = debug in ('y', 'yes')

    return path, mode, debug


def save_output(filename):
    with open(filename, 'w', encoding='utf-8') as f:
        f.write('\n'.join(output_lines))


def main():
    global output_lines
    output_lines = []

    path, mode, debug = get_user_input()

    # load puzzle
    try:
        grid, clues = load_puzzle(path)
        log(f"\nPuzzle: {path}")
        log(f"Grid size: {len(grid)}x{len(grid[0])}")
        log(f"Jumlah clue: {len(clues)}")
        log("\nGrid:")
        capture_and_log(print_grid, grid)
    except Exception as e:
        log(f"Error loading puzzle: {e}")
        return

    os.makedirs("output", exist_ok=True)
    puz_name = os.path.splitext(os.path.basename(path))[0]
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_file = f"output/{puz_name}_{timestamp}.txt"

    # --- Naive ---
    if mode in ("naive", "both"):
        log("\n" + "=" * 50)
        log("NAIVE SOLVER")
        log("=" * 50)
        if debug:
            log("Trace langkah-langkah:")
            old_stdout = sys.stdout
            sys.stdout = io.StringIO()
            capture_trace = True
        else:
            capture_trace = False

        metrics_naive, sol_naive = solve_naive(path, verbose=debug)

        if capture_trace:
            trace_output = sys.stdout.getvalue()
            sys.stdout = old_stdout
            if trace_output:
                log(trace_output.rstrip('\n'))

        log("\n" + "-" * 50)
        log(f"Solved: {metrics_naive.solved}")
        if metrics_naive.solved:
            log(f"Nodes: {metrics_naive.nodes}")
            log(f"Backtracks: {metrics_naive.backtracks}")
            log(f"Time: {metrics_naive.time_ms:.2f} ms")
            print_solution_grid(grid, sol_naive)
        else:
            log("  (Tidak ketemu solusi)")

    # --- MRV ---
    if mode in ("mrv", "both"):
        log("\n" + "=" * 50)
        log("MRV SOLVER")
        log("=" * 50)
        if debug:
            log("Trace langkah-langkah:")
            old_stdout = sys.stdout
            sys.stdout = io.StringIO()
            capture_trace = True
        else:
            capture_trace = False

        metrics_mrv, sol_mrv = solve_mrv(path, verbose=debug)

        if capture_trace:
            trace_output = sys.stdout.getvalue()
            sys.stdout = old_stdout
            if trace_output:
                log(trace_output.rstrip('\n'))

        log("\n" + "-" * 50)
        log(f"Solved: {metrics_mrv.solved}")
        if metrics_mrv.solved:
            log(f"Nodes: {metrics_mrv.nodes}")
            log(f"Backtracks: {metrics_mrv.backtracks}")
            log(f"Time: {metrics_mrv.time_ms:.2f} ms")
            print_solution_grid(grid, sol_mrv)
        else:
            log("(Tidak ditemukan solusi)")

    # --- Comparison ---
    if mode == "both" and metrics_naive.solved and metrics_mrv.solved:
        log("\n" + "=" * 50)
        log("PERBANDINGAN")
        log("=" * 50)
        log(f"Nodes     -> Naive: {metrics_naive.nodes} | MRV: {metrics_mrv.nodes}")
        log(f"Backtrack -> Naive: {metrics_naive.backtracks} | MRV: {metrics_mrv.backtracks}")
        log(f"Waktu     -> Naive: {metrics_naive.time_ms:.2f} ms | MRV: {metrics_mrv.time_ms:.2f} ms")

    save_output(out_file)
    log(f"\nSelesai. Output lengkap tersimpan di {out_file}")


if __name__ == "__main__":
    main()