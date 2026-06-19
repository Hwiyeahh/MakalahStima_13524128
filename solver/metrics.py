"""
Metrik buat mengukur performa solver
"""
import time

class Metrics:
    def __init__(self):
        self.nodes: int = 0         # jumlah simpul yang dicek
        self.backtracks: int = 0    # berapa kali backtrack terjadi
        self.time_ms: float = 0.0   # waktu eksekusi dalam ms
        self.solved: bool = False   # berhasil atau tidak
