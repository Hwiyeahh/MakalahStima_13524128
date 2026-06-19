"""
Naive backtracking solver: proses clue sesuai urutan input
"""

from solver.parser import load_puzzle, print_state
from solver.candidate_generator import generate_candidates, Rectangle
from solver.metrics import Metrics
import time


class NaiveSolver:
    def __init__(self, grid, clues):
        self.grid = grid
        self.clues = clues
        self.n_rows = len(grid)
        self.n_cols = len(grid[0])
        self.clue_positions = set((r, c) for r, c, _ in self.clues)
        self.occupied = [[False] * self.n_cols for _ in range(self.n_rows)]
        self.solution = []
        self.metrics = Metrics()

    # cek apakah semua sel sudah tertutup
    def _is_full(self):
        return all(all(row) for row in self.occupied)

    def solve(self, idx=0, verbose=False):
        self.metrics.nodes += 1

        # base case: semua clue udah diproses
        if idx >= len(self.clues):
            return self._is_full()

        clue = self.clues[idx]
        candidates = generate_candidates(self.grid, clue, self.clue_positions, self.occupied)

        if verbose:
            print(f"\n[Naive] Step {idx+1}/{len(self.clues)}: clue {clue} "f"({len(candidates)} kandidat)")

        for rect in candidates:
            if verbose:
                print(f"Coba {rect}")

            # pasang
            self._place_rect(rect, True)
            self.solution.append(rect)

            if verbose:
                print("State setelah pemasangan:")
                print_state(self.solution, self.n_rows, self.n_cols)

            if self.solve(idx + 1, verbose):
                return True

            # gagal -> backtrack
            self.solution.pop()
            self._place_rect(rect, False)
            self.metrics.backtracks += 1

            if verbose:
                print(f"Backtrack dari {rect}")
                print("State setelah backtrack:")
                print_state(self.solution, self.n_rows, self.n_cols)

        return False

    def _place_rect(self, rect: Rectangle, occupied: bool):
        for r, c in rect.cells:
            self.occupied[r][c] = occupied

    def run(self, verbose=False):
        self.metrics = Metrics()
        start = time.perf_counter()
        self.metrics.solved = self.solve(verbose=verbose)
        self.metrics.time_ms = (time.perf_counter() - start) * 1000
        return self.metrics

    def get_solution(self):
        return self.solution


# buat dipanggil dari main/benchmark
def solve_naive(filepath, verbose=False):
    grid, clues = load_puzzle(filepath)
    solver = NaiveSolver(grid, clues)
    metrics = solver.run(verbose=verbose)
    return metrics, solver.get_solution()