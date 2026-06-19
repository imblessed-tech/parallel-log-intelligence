#python main.py --file=data/access.log --workers=4 
import argparse
import logging

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from src.analyzer.aggregator import merge_results
from src.analyzer.aggregator import split_file_into_chunks_generator
from src.analyzer.anomaly import AnomalyDetector
from src.analyzer.processor import process_chunk
from src.analyzer.reporter import save_json_report, save_chart


logging.basicConfig(
    format='%(asctime)s - %(levelname)s: %(message)s',
    datefmt='%Y-%m-%d %H-%M-%S',
    level=logging.INFO
)
logging.getLogger("matplotlib").setLevel(logging.WARNING)

logger = logging.getLogger(__name__)


def main():
    parser = argparse.ArgumentParser(description="Log Analyzer and Intelligence")

    parser.add_argument(
        "--file", "--input",
        required=True,
        type=Path,
        dest="file",
        help="Path to the raw input log file to analyze"
    )

    parser.add_argument(
        "--output", 
        required=False, 
        default=Path("reports/report.json"), 
        type=Path, 
        help="Path to save the log analysis and anomaly report"
    )

    parser.add_argument(
        "--workers", 
        required=False, 
        default=4, 
        type=int, 
        help="Number of worker processes")

    args = parser.parse_args()

    chunks = split_file_into_chunks_generator(args.file, chunk_size=250_000)

    logger.info("Starting concurrent log analysis...")
    results = []

    with ProcessPoolExecutor(max_workers=args.workers) as executor:
        for i, res in enumerate(executor.map(process_chunk, chunks), 1):
            results.append(res)
            logger.info(f"Completed chunk {i} ({res.total_requests:,} requests)")

    result = merge_results(results)

    detector = AnomalyDetector()

    save_json_report(result, detector, args.output)
    save_chart(result.hourly_counts)

    logger.info("Analysis completed successfully")


if __name__ == "__main__":
    main()

