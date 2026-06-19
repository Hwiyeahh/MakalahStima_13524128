"""
MRV solver: pilih clue dengan kandidat paling sedikit duluan
"""

from solver.parser import load_puzzle, print_state
from solver.candidate_generator import generate_candidates, Rectangle
from solver.metrics import Metrics
import time


class MRVSolver:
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
        for row in self.occupied:
            for cell in row:
                if not cell:
                    return False
        return True

    # pilih clue dengan jumlah kandidat paling sedikit
    def _pick_best_clue(self, remaining: list):
        best_clue = None
        best_cands = None
        best_count = float('inf')

        for clue in remaining:
            candidates = generate_candidates(self.grid, clue, self.clue_positions, self.occupied)
            cnt = len(candidates)

            if cnt < best_count:
                best_count = cnt
                best_clue = clue
                best_cands = candidates

                if cnt == 0:
                    break

        return best_clue, best_cands

    def solve(self, remaining: list, verbose=False) -> bool:
        self.metrics.nodes += 1

        # base case: semua clue udah dipasang
        if not remaining:
            return self._is_full()

        clue, candidates = self._pick_best_clue(remaining)
        if clue is None:
            return False

        if verbose:
            print(f"\n[MRV] Sisa clue: {len(remaining)}, dipilih: {clue} "f"({len(candidates)} kandidat)")

        # sisa clue setelah yang ini
        next_remaining = [c for c in remaining if c != clue]

        for rect in candidates:
            if verbose:
                print(f"Coba {rect}")

            # pasang
            self._place_rect(rect, True)
            self.solution.append(rect)

            if verbose:
                print("State setelah pemasangan:")
                print_state(self.solution, self.n_rows, self.n_cols)

            if self.solve(next_remaining, verbose):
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
        self.metrics.solved = self.solve(self.clues.copy(), verbose)
        self.metrics.time_ms = (time.perf_counter() - start) * 1000
        return self.metrics

    def get_solution(self):
        return self.solution


# buat dipanggil dari main/benchmark
def solve_mrv(filepath, verbose=False):
    grid, clues = load_puzzle(filepath)
    solver = MRVSolver(grid, clues)
    metrics = solver.run(verbose=verbose)
    return metrics, solver.get_solution()