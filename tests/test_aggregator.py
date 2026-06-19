import pytest
from pathlib import Path
from collections import Counter
from datetime import datetime
from src.analyzer.processor import ChunkResult
from src.analyzer.aggregator import (
    merge_results, 
    compute_percentiles, 
    split_file_into_chunks, 
    split_file_into_chunks_generator
)

def test_merge_results_correctness():
    dt1 = datetime(2026, 6, 6, 14, 0, 0)
    dt2 = datetime(2026, 6, 6, 15, 0, 0)

    res1 = ChunkResult(
        total_requests=10,
        error_count=2,
        status_counts=Counter({200: 8, 500: 2}),
        ip_counts=Counter({"10.0.0.1": 7, "10.0.0.2": 3}),
        endpoint_counts=Counter({"/index": 6, "/api": 4}),
        bytes_total=1000,
        response_times=[10.0, 20.0],
        error_endpoint_counts=Counter({"/api": 2}),
        endpoint_response_times={"/index": [10.0], "/api": [20.0]},
        hourly_counts=Counter({dt1: 10})
    )

    res2 = ChunkResult(
        total_requests=5,
        error_count=1,
        status_counts=Counter({200: 4, 404: 1}),
        ip_counts=Counter({"10.0.0.1": 3, "10.0.0.3": 2}),
        endpoint_counts=Counter({"/index": 2, "/blog": 3}),
        bytes_total=500,
        response_times=[15.0, 30.0],
        error_endpoint_counts=Counter({"/index": 1}),
        endpoint_response_times={"/index": [15.0], "/blog": [30.0]},
        hourly_counts=Counter({dt2: 5})
    )

    merged = merge_results([res1, res2])

    assert merged.total_requests == 15
    assert merged.error_count == 3
    assert merged.bytes_total == 1500
    assert merged.status_counts == Counter({200: 12, 500: 2, 404: 1})
    assert merged.ip_counts == Counter({"10.0.0.1": 10, "10.0.0.2": 3, "10.0.0.3": 2})
    assert merged.endpoint_counts == Counter({"/index": 8, "/api": 4, "/blog": 3})
    assert sorted(merged.response_times) == [10.0, 15.0, 20.0, 30.0]
    assert merged.error_endpoint_counts == Counter({"/api": 2, "/index": 1})
    assert merged.endpoint_response_times == {
        "/index": [10.0, 15.0],
        "/api": [20.0],
        "/blog": [30.0]
    }
    assert merged.hourly_counts == Counter({dt1: 10, dt2: 5})

def test_compute_percentiles():
    values = [10.0, 20.0, 30.0, 40.0, 50.0]
    percentiles = compute_percentiles(values, [50, 90, 95])
    
    assert percentiles["p50"] == 30.0
    assert percentiles["p90"] == 46.0
    assert percentiles["p95"] == 48.0

def test_compute_percentiles_empty_input():
    percentiles = compute_percentiles([], [50, 95, 99])
    
    assert percentiles["p50"] is None
    assert percentiles["p95"] is None
    assert percentiles["p99"] is None
    assert "note" in percentiles
    assert "Response time not available" in percentiles["note"]

def test_split_file_into_chunks(tmp_path):
    temp_file = tmp_path / "test_access.log"
    temp_file.write_text("line1\nline2\nline3\nline4\nline5\n")

    chunks = split_file_into_chunks(temp_file, num_chunks=2)
    assert len(chunks) == 2
    assert chunks[0] == ["line1\n", "line2\n", "line3\n"]
    assert chunks[1] == ["line4\n", "line5\n"]

    # Test file not found handling
    assert split_file_into_chunks(Path("non_existent_file.log"), 4) == []

def test_split_file_into_chunks_generator(tmp_path):
    temp_file = tmp_path / "test_access.log"
    temp_file.write_text("line1\nline2\nline3\nline4\nline5\n")

    chunks = list(split_file_into_chunks_generator(temp_file, chunk_size=2))
    assert len(chunks) == 3
    assert chunks[0] == ["line1\n", "line2\n"]
    assert chunks[1] == ["line3\n", "line4\n"]
    assert chunks[2] == ["line5\n"]
