"""Print a CPU vs GPU speedup table from benchmarks/results_cpu.json and benchmarks/results_gpu.json.

    python -m benchmarks.compare            # needs both result files
    AML_BACKEND=gpu make bench              # on a GPU box, writes results_gpu.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
STAGES = [("cycles_scc_prune_plus_joins", "cycles"), ("structuring_groupby", "structuring"),
          ("pass_through_mules", "mules"), ("pagerank", "PageRank")]


def _load(name: str):
    path = HERE / f"results_{name}.json"
    if not path.exists():
        return None
    return {r["transactions"]: r for r in json.loads(path.read_text())["rows"]}


def _x(cpu: float, gpu: float) -> str:
    return f"{cpu / gpu:.1f}x" if gpu > 0 else "n/a"


def main() -> int:
    cpu, gpu = _load("cpu"), _load("gpu")
    if cpu is None or gpu is None:
        missing = "results_cpu.json" if cpu is None else "results_gpu.json"
        print(f"Missing benchmarks/{missing}. Run `make bench` on the CPU box and "
              f"`AML_BACKEND=gpu make bench` on the GPU box first.")
        return 1
    sizes = sorted(set(cpu) & set(gpu))
    head = ["transactions", "CPU wall (s)", "GPU wall (s)", "speedup"] + [f"{lab} speedup" for _, lab in STAGES]
    print("| " + " | ".join(head) + " |")
    print("|" + "---|" * len(head))
    for n in sizes:
        c, g = cpu[n], gpu[n]
        cells = [f"{n:,}", f"{c['wall_s']}", f"{g['wall_s']}", _x(c["wall_s"], g["wall_s"])]
        cells += [_x(c[k], g[k]) for k, _ in STAGES]
        print("| " + " | ".join(cells) + " |")
    return 0


if __name__ == "__main__":
    sys.exit(main())
