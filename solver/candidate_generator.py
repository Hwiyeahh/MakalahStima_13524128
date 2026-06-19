"""
Generator kandidat persegi panjang buat setiap clue
"""
from dataclasses import dataclass
from functools import cached_property


@dataclass(frozen=True)
class Rectangle:
    top: int
    left: int
    clue_row: int
    clue_col: int
    height: int
    width: int
    value: int
    
    @property
    def area(self):
        return self.height * self.width
    
    @cached_property
    def cells(self):
        return [(r, c) for r in range(self.top, self.top + self.height) for c in range(self.left, self.left + self.width)]
    
    def is_inside(self, max_row: int, max_col: int) -> bool:
        return (self.top + self.height <= max_row and self.left + self.width <= max_col)
    
    def __repr__(self):
        return f"Rect(top={self.top}, left={self.left}, size={self.height}x{self.width}, clue=({self.clue_row}, {self.clue_col}))"


def generate_candidates(grid: list[list[int]], clue: tuple, clue_positions: set[tuple[int, int]], occupied: list[list[bool]]) -> list:
    row, col, value = clue
    n_row, n_col = len(grid), len(grid[0])
    candidates = []
    
    for h in range(1, value + 1):
        if value % h != 0:
            continue
        w = value // h
        
        # loop semua kemungkinan posisi pojok kiri atas (r_start, c_start)
        for r_start in range(max(0, row - h + 1), min(row, n_row - h) + 1):
            for c_start in range(max(0, col - w + 1), min(col, n_col - w) + 1):
                rect = Rectangle(r_start, c_start, row, col, h, w, value)
                
                # cek batas grid
                if not rect.is_inside(n_row, n_col):
                    continue
                
                # cek apakah ada sel yang udah ditempati
                overlap = False
                for r, c in rect.cells:
                    if occupied[r][c]:
                        overlap = True
                        break
                if overlap:
                    continue
                
                # cek apakah ada clue lain yang terinjak
                ada_clue_lain = False
                for cr, cc in clue_positions:
                    if (cr, cc) != (row, col):
                        if (rect.top <= cr < rect.top + rect.height and rect.left <= cc < rect.left + rect.width):
                            ada_clue_lain = True
                            break
                
                if ada_clue_lain:
                    continue
                
                candidates.append(rect)
    
    return candidates