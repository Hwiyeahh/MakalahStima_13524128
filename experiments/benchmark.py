"""
Benchmark: jalankan semua puzzle, bandingkan Naive dan MRV
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from solver.naive_solver import solve_naive
from solver.mrv_solver import solve_mrv


def get_puzzle_files(base_dir="input"):
    puzzles = []
    if not os.path.exists(base_dir):
        print(f"Folder '{base_dir}' tidak ditemukan.")
        return puzzles

    for size in ["5x5", "10x10", "15x15"]:
        path_dir = os.path.join(base_dir, size)
        if not os.path.exists(path_dir):
            continue
        for fname in sorted(os.listdir(path_dir)):
            if fname.endswith(".txt"):
                filepath = os.path.join(path_dir, fname)
                puzzles.append((filepath, size))
    return puzzles


def run_benchmark(puzzles, output_file="experiments/results.txt"):
    os.makedirs(os.path.dirname(output_file), exist_ok=True)

    results = []
    total = len(puzzles)

    print("=" * 60)
    print("BENCHMARK SHIKAKU")
    print("=" * 60)

    for idx, (filepath, size) in enumerate(puzzles, 1):
        puz = os.path.basename(filepath)
        print(f"\n[{idx}/{total}] Proses {puz} ({size})...")

        # default values
        n_ok = m_ok = False
        n_time = m_time = -1.0
        n_nodes = m_nodes = -1
        n_bt = m_bt = -1

        try:
            m_n, _ = solve_naive(filepath)
            if m_n.solved:
                n_ok = True
                n_time = round(m_n.time_ms, 2)
                n_nodes = m_n.nodes
                n_bt = m_n.backtracks

            m_m, _ = solve_mrv(filepath)
            if m_m.solved:
                m_ok = True
                m_time = round(m_m.time_ms, 2)
                m_nodes = m_m.nodes
                m_bt = m_m.backtracks

        except Exception as e:
            print(f"  Error: {e}")

        results.append({
            "puzzle": puz,
            "size": size,
            "naive_ok": n_ok,
            "naive_time": n_time,
            "naive_nodes": n_nodes,
            "naive_bt": n_bt,
            "mrv_ok": m_ok,
            "mrv_time": m_time,
            "mrv_nodes": m_nodes,
            "mrv_bt": m_bt,
        })

        n_status = "OK" if n_ok else "FAIL"
        m_status = "OK" if m_ok else "FAIL"
        print(f"  Naive: {n_status} (time={n_time}ms, nodes={n_nodes}, bt={n_bt})")
        print(f"  MRV:   {m_status} (time={m_time}ms, nodes={m_nodes}, bt={m_bt})")

    # ---- Tulis hasil ke file ----
    with open(output_file, 'w') as f:
        f.write("=" * 130 + "\n")
        f.write("SHIKAKU BENCHMARK RESULTS\n")
        f.write("=" * 130 + "\n\n")

        # Header tabel (ditambah kolom Backtrack)
        header = (f"{'Puzzle':<15} {'Size':<6} "
                  f"{'Naive_OK':<8} {'Naive_ms':<10} {'Naive_Nodes':<12} {'Naive_BT':<12} "
                  f"{'MRV_OK':<8} {'MRV_ms':<10} {'MRV_Nodes':<12} {'MRV_BT':<12} "
                  f"{'Reduction %':<12}")
        f.write(header + "\n")
        f.write("-" * 130 + "\n")

        for r in results:
            # Reduksi node
            if r["naive_ok"] and r["mrv_ok"] and r["naive_nodes"] > 0:
                reduction = (1 - r["mrv_nodes"] / r["naive_nodes"]) * 100
                red_str = f"{reduction:.1f}%"
            else:
                red_str = "N/A"

            line = (f"{r['puzzle']:<15} {r['size']:<6} "
                    f"{'Y' if r['naive_ok'] else 'N':<8} "
                    f"{r['naive_time']:<10.2f} {r['naive_nodes']:<12} {r['naive_bt']:<12} "
                    f"{'Y' if r['mrv_ok'] else 'N':<8} "
                    f"{r['mrv_time']:<10.2f} {r['mrv_nodes']:<12} {r['mrv_bt']:<12} "
                    f"{red_str:<12}")
            f.write(line + "\n")

        # ---- Ringkasan per ukuran ----
        f.write("\n" + "=" * 130 + "\n")
        f.write("SUMMARY BY SIZE\n")
        f.write("=" * 130 + "\n")

        for size in ["5x5", "10x10", "15x15"]:
            filtered = [r for r in results if r["size"] == size]
            if not filtered:
                continue

            total_puz = len(filtered)
            n_ok = [r for r in filtered if r["naive_ok"]]
            m_ok = [r for r in filtered if r["mrv_ok"]]

            # Rata-rata Naive
            if n_ok:
                avg_n_time = sum(r["naive_time"] for r in n_ok) / len(n_ok)
                avg_n_nodes = sum(r["naive_nodes"] for r in n_ok) / len(n_ok)
                avg_n_bt = sum(r["naive_bt"] for r in n_ok) / len(n_ok)
            else:
                avg_n_time = avg_n_nodes = avg_n_bt = 0

            # Rata-rata MRV
            if m_ok:
                avg_m_time = sum(r["mrv_time"] for r in m_ok) / len(m_ok)
                avg_m_nodes = sum(r["mrv_nodes"] for r in m_ok) / len(m_ok)
                avg_m_bt = sum(r["mrv_bt"] for r in m_ok) / len(m_ok)
            else:
                avg_m_time = avg_m_nodes = avg_m_bt = 0

            # Reduksi rata-rata (hanya dari puzzle yang keduanya solved)
            paired = [(r["naive_nodes"], r["mrv_nodes"]) for r in filtered
                      if r["naive_ok"] and r["mrv_ok"] and r["naive_nodes"] > 0]
            avg_red = sum((1 - m/n) * 100 for n, m in paired) / len(paired) if paired else 0

            f.write(f"\n--- {size} ({total_puz} puzzles) ---\n")
            if n_ok:
                f.write(f"  Naive: solved={len(n_ok)}/{total_puz}, "
                        f"avg time={avg_n_time:.2f}ms, avg nodes={avg_n_nodes:.1f}, avg bt={avg_n_bt:.1f}\n")
            else:
                f.write(f"  Naive: solved=0/{total_puz}\n")

            if m_ok:
                f.write(f"  MRV:   solved={len(m_ok)}/{total_puz}, "
                        f"avg time={avg_m_time:.2f}ms, avg nodes={avg_m_nodes:.1f}, avg bt={avg_m_bt:.1f}")
                if paired:
                    f.write(f", avg reduction={avg_red:.1f}%\n")
                else:
                    f.write("\n")
            else:
                f.write(f"  MRV:   solved=0/{total_puz}\n")

    print(f"\nHasil benchmark tersimpan di: {output_file}")
    return results


if __name__ == "__main__":
    puzzles = get_puzzle_files()

    if not puzzles:
        print("Tidak ada file puzzle ditemukan.")
        print("Pastikan struktur foldernya:")
        print("  input/5x5/xxx.txt")
        print("  input/10x10/xxx.txt")
        print("  input/15x15/xxx.txt")
    else:
        print(f"Ditemukan {len(puzzles)} file puzzle.")
        run_benchmark(puzzles)