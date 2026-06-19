from datetime import datetime
import numpy as np
from typing import Iterator
from collections import Counter, defaultdict
from src.analyzer.processor import ChunkResult
from pathlib import Path


def split_file_into_chunks(path: Path, num_chunks: int) -> list[list[str]]:
    try:
        with path.open("r", encoding="utf-8", errors="ignore") as file:
            lines = file.readlines()
    except FileNotFoundError:
        return []

    if not lines:
        return []

    chunk_size = max(1, (len(lines) + num_chunks - 1) // num_chunks)
    return [lines[i:i + chunk_size] for i in range(0, len(lines), chunk_size)]

def split_file_into_chunks_generator(path: Path, chunk_size: int = 50_000):
    with path.open("r", encoding="utf-8", errors="ignore") as file:
        chunk = []

        for line in file:
            chunk.append(line)

            if len(chunk) >= chunk_size:
                yield chunk
                chunk = []

        if chunk:
            yield chunk

def merge_results(results: list[ChunkResult]) -> ChunkResult:
    total_requests = 0
    error_count = 0
    status_counts: Counter[int] = Counter()
    ip_counts: Counter[str] = Counter()
    endpoint_counts: Counter[str] = Counter()
    bytes_total = 0
    response_times: list[float] = []
    error_endpoint_counts: Counter[str] = Counter()
    endpoint_response_times = defaultdict(list)
    hourly_counts: Counter[datetime] = Counter()

    for res in results:
        total_requests += res.total_requests
        error_count += res.error_count
        bytes_total += res.bytes_total
        
        status_counts.update(res.status_counts)
        ip_counts.update(res.ip_counts)
        endpoint_counts.update(res.endpoint_counts)
        
        response_times.extend(res.response_times)

        error_endpoint_counts.update(res.error_endpoint_counts)
        hourly_counts.update(res.hourly_counts)

        for endpoint, times in res.endpoint_response_times.items():
            endpoint_response_times[endpoint].extend(times)

    return ChunkResult(
        total_requests=total_requests,
        error_count=error_count,
        status_counts=status_counts,
        ip_counts=ip_counts,
        endpoint_counts=endpoint_counts,
        bytes_total=bytes_total,
        response_times=response_times,
        error_endpoint_counts=error_endpoint_counts,
        endpoint_response_times=dict(endpoint_response_times),
        hourly_counts=hourly_counts
    )
        

def compute_percentiles(values: list[float], percentiles: list[int] = [50, 95, 99]) -> dict:
    if not values:
        result = {
            f"p{p}": None
            for p in percentiles
        }

        result["note"] = ("Response time not available in this log format" )
        return result

    return {
        f"p{p}": round(float(np.percentile(values, p)),2)
        for p in percentiles
    }