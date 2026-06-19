from datetime import datetime
import logging

from src.analyzer.aggregator import compute_percentiles
from src.analyzer.processor import ChunkResult
from src.analyzer.anomaly import AnomalyDetector
from pathlib import Path
import json
import matplotlib.pyplot as plt

logging.basicConfig(
    format='%(asctime)s - %(levelname)s: %(message)s',
    datefmt='%Y-%m-%d %H-%M-%S',
    level=logging.INFO
)
logging.getLogger("matplotlib").setLevel(logging.WARNING)
logger = logging.getLogger(__name__)

def compile_report(result: ChunkResult, detector: AnomalyDetector) -> dict:
    summary = {
        "total_requests": result.total_requests,
        "error_count": result.error_count,
        "error_rate": result.error_count / result.total_requests if result.total_requests > 0 else 0.0,
        "bytes_transferred": result.bytes_total,
    }
    status_codes = dict(result.status_counts)

    traffic = {
        "unique_ips": len(result.ip_counts),
        "unique_endpoints": len(result.endpoint_counts),
    }

    latency_percentiles = compute_percentiles(
        result.response_times,
        [50, 95, 99],
    )

    anomalies = {
        "error_rate_spike": detector.error_rate_spike(
            result.status_counts
        ),
        "high_frequency_ips": detector.high_frequency_ips(
            result.ip_counts
        ),
        "suspicious_ip_concentration": detector.suspicious_ip_concentration(
            result.ip_counts
        ),
        "slow_endpoints": detector.slow_endpoints(
            result.endpoint_response_times
        ),
    }

    top_lists = {
        "top_ips": result.ip_counts.most_common(5),
        "top_endpoints": result.endpoint_counts.most_common(5),
        "top_error_endpoints": detector.top_endpoints_by_errors(
            result.error_endpoint_counts
        ),
    }

    return {
        "summary": summary,
        "status_codes": status_codes,
        "traffic": traffic,
        "latency_percentiles": latency_percentiles,
        "anomalies": anomalies,
        "top_lists": top_lists
    }


def save_json_report(merged_result: ChunkResult, anomalies: AnomalyDetector, path: Path = Path("reports/log_report.json")) -> Path:
    report = compile_report(merged_result, anomalies)
    logger.info("Report compiled successfully")

    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w") as f:
        json.dump(report, f, indent=2)
    logger.info(f"Report saved to {path}")
    
    return path

def save_chart(hourly_counts: dict) -> None:
    # Aggregate counts by hour of the day (0-23)
    hourly_grouped = {hour: 0 for hour in range(24)}
    
    for dt, count in hourly_counts.items():
        hourly_grouped[dt.hour] += count

    sorted_hours = sorted(hourly_grouped.keys())
    request_counts = [hourly_grouped[h] for h in sorted_hours]
    hour_labels = [f"{h:02d}:00" for h in sorted_hours]

    plt.figure(figsize=(12, 6))
    plt.plot(hour_labels, request_counts, marker='o', linestyle='-', color='b')
    
    plt.title("Request Volume By Hour of Day")
    plt.xlabel("Hour of Day")
    plt.ylabel("Total Requests")
    plt.grid(True, linestyle='--', alpha=0.5)
    plt.xticks(rotation=45)
    plt.tight_layout()

    path = Path("reports/volume_chart.png")
    path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(path)
    plt.close()

    logger.info(f"Chart saved to {path}")
