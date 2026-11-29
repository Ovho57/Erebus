"""Optional NEXORA core speed and memory benchmark.

Run from the repository root:
    python tests/benchmark_core.py
    python tests/benchmark_core.py --iterations 100000
"""
import argparse
import sys
import time
import tracemalloc
from pathlib import Path

# Make the repository root importable when this file is run directly.
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core.engine import CommandEngine
from core.parser import clear_parser_cache, parser_cache_info


def main() -> None:
    parser = argparse.ArgumentParser(description="Benchmark the NEXORA command engine.")
    parser.add_argument("--iterations", type=int, default=10_000)
    args = parser.parse_args()
    if args.iterations < 1:
        parser.error("--iterations must be at least 1")

    engine = CommandEngine(on_error=lambda message: None)
    calls = 0

    def noop_handler(command_args):
        nonlocal calls
        calls += 1
        return 0

    engine.register("noop", noop_handler)

    clear_parser_cache()
    tracemalloc.start()
    before_current, _ = tracemalloc.get_traced_memory()
    started = time.perf_counter()

    for _ in range(args.iterations):
        result = engine.execute("noop")

    elapsed = time.perf_counter() - started
    after_current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    if result != 0 or calls != args.iterations:
        raise SystemExit("Benchmark failed: command execution count mismatch.")

    rate = args.iterations / elapsed if elapsed else float("inf")
    print("NEXORA Core Benchmark")
    print(f"Iterations:       {args.iterations:,}")
    print(f"Elapsed:          {elapsed:.6f} seconds")
    print(f"Throughput:       {rate:,.0f} commands/second")
    print(f"Current memory Δ: {after_current - before_current:,} bytes")
    cache = parser_cache_info()
    print(f"Peak traced:      {peak:,} bytes")
    print(f"Parser cache:     {cache.hits:,} hits / {cache.misses:,} misses (max {cache.maxsize:,})")


if __name__ == "__main__":
    main()
