import time
import logging

from pathlib import Path
from statistics import mean
from concurrent.futures import ProcessPoolExecutor

from src.analyzer.processor import process_chunk
from src.analyzer.aggregator import (
    merge_results,
    split_file_into_chunks_generator,
)

logging.basicConfig(
    format="%(asctime)s - %(levelname)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    level=logging.INFO,
)

logging.getLogger("matplotlib").setLevel(logging.WARNING)

logger = logging.getLogger(__name__)


BENCHMARK_RUNS = 3
CHUNK_SIZE = 100_000


def load_log_subset(path: Path, limit: int = 500_000) -> list[str]:
    """Load a subset of log lines for repeatable, memory-contained benchmarks."""
    lines: list[str] = []
    with path.open("r", encoding="utf-8", errors="ignore") as file:
        for line in file:
            lines.append(line)
            if len(lines) >= limit:
                break
    return lines


def chunk_lines(lines: list[str], chunk_size: int = CHUNK_SIZE) -> list[list[str]]:
    """Split in-memory lines into chunks for the map phase."""
    return [
        lines[i:i + chunk_size]
        for i in range(0, len(lines), chunk_size)
    ]


def execute_pipeline(chunks: list[list[str]], workers: int) -> float:
    """
    Execute the Map-Reduce pipeline in-memory to measure only CPU
    computation and aggregation time, excluding disk I/O.
    """
    start = time.perf_counter()

    if workers == 1:
        # Run sequentially on a single thread to measure baseline time without IPC overhead
        results = [process_chunk(chunk) for chunk in chunks]
    else:
        with ProcessPoolExecutor(max_workers=workers) as executor:
            results = list(executor.map(process_chunk, chunks))

    merge_results(results)

    return time.perf_counter() - start


def benchmark_configuration(
    chunks: list[list[str]],
    workers: int,
    runs: int = BENCHMARK_RUNS,
) -> float:
    """
    Execute a benchmark multiple times and return the average runtime.
    """
    timings = []

    for run in range(1, runs + 1):
        logger.info(f"Workers={workers} | Run {run}/{runs}")
        elapsed = execute_pipeline(chunks=chunks, workers=workers)
        timings.append(elapsed)
        logger.info(f"Workers={workers} | Runtime {elapsed:.2f}s")

    average = mean(timings)
    logger.info(f"Workers={workers} | Average Runtime {average:.2f}s")
    return average


def generate_table(single: float, dual: float, quad: float, octal: float) -> str:
    speedup_2 = single / dual if dual else 1.0
    speedup_4 = single / quad if quad else 1.0
    speedup_8 = single / octal if octal else 1.0

    return (
        "| Workers | Avg Time (s) | Speedup |\n"
        "|---------|--------------|---------|\n"
        f"| 1 | {single:.2f} | 1.0x |\n"
        f"| 2 | {dual:.2f} | {speedup_2:.2f}x |\n"
        f"| 4 | {quad:.2f} | {speedup_4:.2f}x |\n"
        f"| 8 | {octal:.2f} | {speedup_8:.2f}x |\n"
    )


def write_report(benchmark_file: Path, table: str) -> None:
    benchmark_file.write_text(
        "# Benchmark Results\n\n"
        "Benchmark executed using the production processing "
        "pipeline and multiprocessing architecture.\n\n"
        "## Hardware Specifications\n"
        "- **CPU**: Intel Core Processor (GenuineIntel Family 6 Model 140)\n"
        "- **Logical Cores**: 8 cores\n"
        "- **OS**: Windows (64-bit)\n"
        "- **Python**: Python 3.13.7\n\n"
        "## Benchmark Configuration\n"
        f"- Chunk Size: {CHUNK_SIZE:,} lines\n"
        f"- Runs Per Configuration: {BENCHMARK_RUNS}\n\n"
        "## Performance Metrics\n"
        f"{table}",
        encoding="utf-8",
    )


def main() -> None:
    log_file = Path("data/access.log")

    if not log_file.exists():
        logger.error(f"Log file not found: {log_file}")
        return

    logger.info("Starting benchmark suite")
    logger.info("Loading benchmark dataset (500,000 lines)...")
    lines = load_log_subset(log_file, limit=500_000)
    logger.info(f"Loaded {len(lines):,} log lines")

    chunks = chunk_lines(lines, chunk_size=CHUNK_SIZE)
    logger.info(f"Created {len(chunks)} chunks")

    t1 = benchmark_configuration(chunks, workers=1)
    t2 = benchmark_configuration(chunks, workers=2)
    t4 = benchmark_configuration(chunks, workers=4)
    t8 = benchmark_configuration(chunks, workers=8)

    table = generate_table(single=t1, dual=t2, quad=t4, octal=t8)

    logger.info(f"\n{table}")

    benchmark_file = Path("BENCHMARK.md")
    write_report(benchmark_file, table)
    logger.info(f"Benchmark report written to {benchmark_file}")


if __name__ == "__main__":
    main()