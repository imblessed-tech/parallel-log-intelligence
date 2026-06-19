from datetime import datetime
from collections import Counter, defaultdict
from dataclasses import dataclass
from src.analyzer.parser import LogParser



@dataclass
class ChunkResult:
    total_requests: int
    error_count: int
    status_counts: Counter[int]
    ip_counts: Counter[str]
    endpoint_counts: Counter[str]
    bytes_total: int
    response_times: list[float]
    error_endpoint_counts: Counter[str]
    endpoint_response_times: dict[str, list[float]]
    hourly_counts: Counter[datetime]


def process_chunk(lines: list[str]) -> ChunkResult:
    entries = LogParser.parse_file_chunk(lines)
    
    total_requests = len(entries)

    error_count = sum(1 for entry in entries if entry.is_error)

    status_counts = Counter(entry.status for entry in entries)

    ip_counts = Counter(entry.ip for entry in entries)
    
    endpoint_counts = Counter(entry.endpoint for entry in entries)

    error_endpoint_counts = Counter(entry.endpoint for entry in entries if entry.is_error)

    bytes_total = sum(entry.bytes_sent for entry in entries)

    response_times = [entry.response_time_ms
                        for entry in entries
                        if entry.response_time_ms is not None
                    ]

    endpoint_response_times = defaultdict(list)

    for entry in entries:
        if entry.response_time_ms is not None:
            endpoint_response_times[entry.endpoint].append(entry.response_time_ms)

    hourly_counts = Counter(
                        entry.timestamp.replace(minute=0, second=0, microsecond=0)
                        for entry in entries
                    )
    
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

