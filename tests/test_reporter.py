import pytest
from pathlib import Path
from collections import Counter
from datetime import datetime
from src.analyzer.processor import ChunkResult
from src.analyzer.anomaly import AnomalyDetector
from src.analyzer.reporter import compile_report, save_json_report, save_chart

def test_compile_report():
    dt = datetime(2026, 6, 6, 14, 0, 0)
    result = ChunkResult(
        total_requests=10,
        error_count=2,
        status_counts=Counter({200: 8, 500: 2}),
        ip_counts=Counter({"10.0.0.1": 8, "10.0.0.2": 2}),
        endpoint_counts=Counter({"/index": 8, "/api": 2}),
        bytes_total=1000,
        response_times=[10.0, 20.0, 30.0],
        error_endpoint_counts=Counter({"/api": 2}),
        endpoint_response_times={"/index": [10.0], "/api": [20.0, 30.0]},
        hourly_counts=Counter({dt: 10})
    )
    detector = AnomalyDetector()
    report = compile_report(result, detector)

    assert report["summary"]["total_requests"] == 10
    assert report["summary"]["error_rate"] == 0.2
    assert report["traffic"]["unique_ips"] == 2
    assert report["latency_percentiles"]["p50"] == 20.0
    assert report["anomalies"]["error_rate_spike"] is True  # 20% > 10%
    assert report["top_lists"]["top_ips"] == [("10.0.0.1", 8), ("10.0.0.2", 2)]

def test_save_json_report(tmp_path):
    dt = datetime(2026, 6, 6, 14, 0, 0)
    result = ChunkResult(
        total_requests=5,
        error_count=0,
        status_counts=Counter({200: 5}),
        ip_counts=Counter({"10.0.0.1": 5}),
        endpoint_counts=Counter({"/index": 5}),
        bytes_total=500,
        response_times=[],
        error_endpoint_counts=Counter(),
        endpoint_response_times={},
        hourly_counts=Counter({dt: 5})
    )
    detector = AnomalyDetector()
    report_file = tmp_path / "report.json"
    
    saved_path = save_json_report(result, detector, report_file)
    assert saved_path.exists()
    assert saved_path == report_file

def test_save_chart(tmp_path, monkeypatch):
    # We can patch plt.savefig to verify it is called, 
    # but since matplotlib Agg backend is configured, we can let it write to reports/volume_chart.png
    # directly or we can redirect the output.
    hourly_counts = {
        datetime(2026, 6, 6, 14, 0, 0): 10,
        datetime(2026, 6, 6, 15, 0, 0): 25,
        datetime(2026, 6, 6, 16, 0, 0): 5,
    }
    
    # Temporarily override Path("reports/volume_chart.png") check or let it write.
    # We can run save_chart and check if Path("reports/volume_chart.png") is created.
    target_path = Path("reports/volume_chart.png")
    if target_path.exists():
        target_path.unlink()
        
    save_chart(hourly_counts)
    
    assert target_path.exists()
