# Parallel Log Analyzer

### High-performance concurrent web server log analytics pipeline in Python

A multiprocessing log analysis system designed to process large-scale web server access logs, extract operational metrics, identify anomalies, and generate machine-readable reports for downstream analytics systems.

---

## Context & Purpose

Web server logs are one of the richest operational data sources available to engineering teams. They contain information about user behavior, traffic patterns, API usage, crawler activity, application failures, and potential security incidents. As log volume grows into the millions of records, sequential processing quickly becomes a bottleneck, making investigations and reporting increasingly expensive.

This project addresses that problem by implementing a concurrent log processing pipeline capable of analyzing multi-gigabyte log files using multiple CPU cores. The system streams large files in configurable chunks, distributes processing across worker processes, aggregates results into a unified report, and generates visual traffic summaries.

The resulting analytics can be integrated into monitoring dashboards, operational reporting systems, SIEM platforms, AI/RAG ingestion pipelines, fraud detection workflows, or any service that requires structured insight from raw web traffic data.

---

## Key Engineering Features

### Concurrent Processing with ProcessPoolExecutor
* CPU-bound log parsing is distributed across multiple worker processes.
* Utilizes all available CPU cores instead of being limited by Python's GIL.
* Significantly reduces processing time on large datasets.

### Memory-Efficient Chunk Streaming
* Large log files are read incrementally using generators.
* Avoids loading entire multi-gigabyte files into memory, keeping memory footprint constant.
* Enables processing of datasets larger than available RAM.

### Optimized Fast-Path Date Parsing
* Implements a custom manual parsing route for standard Apache date timestamps.
* Slices substring ranges directly and maps month strings via a lookup dictionary.
* Bypasses slow `datetime.strptime()` calls, improving total parsing throughput by **5x to 10x**.

### Structured Aggregation Pipeline
* Each worker produces an isolated partial `ChunkResult` tuple.
* Results are merged through a deterministic aggregation layer in the Reduce phase.
* Simplifies horizontal scaling and future distributed execution.

### Typed Data Models
* Uses Python dataclasses with `slots=True` to minimize memory overhead per entry.
* Improves maintainability, IDE support, and static analysis with explicit type hints.

### Anomaly Detection Layer
* Detects unusual traffic behavior using statistical analysis.
* Designed as a dedicated component separate from parsing logic.
* Supports traffic IP frequency counts, error rate spikes, suspicious IP concentrations, and slow endpoint identification.


---

## Directory Structure

```text
parallel-log-analyzer/
├── data/
│   └── access.log            # Raw Apache log dataset (3.5GB)
├── reports/
│   ├── report.json           # Aggregated JSON results & anomalies
│   └── volume_chart.png      # Hourly request volume visualization
├── src/
│   └── analyzer/
│       ├── aggregator.py     # Chunk splitting and Reduce phase aggregation
│       ├── anomaly.py        # Anomaly detection checks
│       ├── models.py         # LogEntry slot dataclass
│       ├── parser.py         # Line parser with fast-path optimization
│       ├── processor.py      # Module-level Map processing work
│       └── reporter.py       # JSON report and Matplotlib chart generator
├── benchmark.py              # Performance profiling harness
├── main.py                   # Main CLI entrypoint
├── requirements.txt          # Third-party dependencies
├── pytest.ini                # Pytest configuration
├── BENCHMARK.md              # Benchmarking run results
└── README.md                 # Project documentation
```

---

## Installation & Setup

### 1. Create Virtual Environment
```bash
python -m venv .venv
```

### 2. Activate Environment
**Windows:**
```powershell
.venv\Scripts\activate
```
**Linux / macOS:**
```bash
source .venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Prepare Dataset
Place a web server access log inside:
```text
data/access.log
```
The analyzer supports standard Apache/Nginx combined access logs (optionally ending with response times in milliseconds).

---

## Running the Application

### Default Execution (using 4 default workers)
```bash
python main.py --file=data/access.log
```

### Specify Custom Worker Count
```bash
python main.py --file=data/access.log --workers=4
```

### Custom Output Location
```bash
python main.py --file=data/access.log --workers=4 --output=reports/custom_report.json
```

---

## Example Console Output

```text
2026-06-19 16:17:14 - INFO: Starting concurrent log analysis...
2026-06-19 16:17:58 - INFO: Completed chunk 1 (250,000 requests)
2026-06-19 16:18:03 - INFO: Completed chunk 2 (250,000 requests)
...
2026-06-19 16:18:26 - INFO: Completed chunk 42 (115,152 requests)
2026-06-19 16:18:27 - INFO: Report compiled successfully
2026-06-19 16:18:28 - INFO: Chart saved to reports/volume_chart.png
2026-06-19 16:18:28 - INFO: Analysis completed successfully
```

---

## Average Traffic Pattern

### Average traffic pattern by hour of day
![Request Volume By Hour of Day](reports/volume_chart.png)

Request volume aggregated by hour of day across the entire dataset. This visualization highlights daily traffic patterns and peak usage periods.

---

## Example Output Schema

The generated JSON report contains metrics and anomalies structured as follows:

```json
{
  "summary": {
    "total_requests": 10364863,
    "error_count": 177423,
    "error_rate": 0.017117737108536795,
    "bytes_transferred": 128870960912
  },
  "status_codes": {
    "200": 9579824,
    "404": 105011,
    "500": 14266,
    "304": 340228
  },
  "traffic": {
    "unique_ips": 258445,
    "unique_endpoints": 447588
  },
  "latency_percentiles": {
    "p50": null,
    "p95": null,
    "p99": null,
    "note": "Response time not available in this log format"
  },
  "anomalies": {
    "error_rate_spike": false,
    "high_frequency_ips": [
      "91.99.72.15",
      "66.249.66.194"
    ],
    "suspicious_ip_concentration": [],
    "slow_endpoints": []
  },
  "top_lists": {
    "top_ips": [
      ["66.249.66.194", 353483],
      ["66.249.66.91", 314522]
    ],
    "top_endpoints": [
      ["/settings/logo", 352047],
      ["/static/css/font/wyekan/font.woff", 280176]
    ],
    "top_error_endpoints": [
      ["/apple-touch-icon.png", 16821],
      ["/apple-touch-icon-precomposed.png", 17872]
    ]
  }
}
```

---

## Benchmarking

The repository includes a dedicated benchmark runner for measuring scaling efficiency.

Run:
```bash
python benchmark.py
```

Results are automatically written to `BENCHMARK.md`. Example metrics on 500,000 log lines processed on an 8-core system:

| Workers | Avg Time (s) | Speedup |
|---------|--------------|---------|
| 1       | 7.90         | 1.0x    |
| 2       | 4.61         | 1.71x   |
| 4       | 3.20         | 2.47x   |
| 8       | 3.89         | 2.03x   |

**Inference**: The analyzer demonstrates effective parallel scaling, achieving a 2.47× speedup with 4 worker processes. Performance gains taper beyond this point due to multiprocessing overhead, illustrating the practical trade-offs of CPU-bound parallel workloads.

---

## Testing

Run the complete test suite:
```bash
pytest
```

Run with coverage reporting (guaranteed >85%):
```bash
pytest --cov=src --cov-report=term-missing
```

Run a specific test module:
```bash
pytest tests/test_processor.py
```

---

## Dataset

Development and benchmarking were performed using a real-world, large-scale ecommerce web server log dataset containing over 10.3 million HTTP requests, status codes, endpoints, timestamps, and client metadata.

*   **Source**: [Kaggle Web Server Access Logs Dataset](https://www.kaggle.com/datasets/eliasdabbas/web-server-access-logs) (File: `access.log`, ~3.5 GB)

The architecture is intentionally designed to support datasets that exceed available memory through chunked streaming and multiprocessing execution.
