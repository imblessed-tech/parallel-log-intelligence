import pytest
from datetime import datetime
from collections import Counter
from src.analyzer.processor import process_chunk

def test_process_chunk(sample_log_lines):
    # Pass all 20 sample log lines to process_chunk
    result = process_chunk(sample_log_lines)

    # 17 out of 20 lines are valid
    assert result.total_requests == 17
    
    # 4 lines are errors (status >= 400: line 3 (404), line 4 (500), line 8 (403), line 13 (404), line 19 (503)) -> actually 5 errors
    assert result.error_count == 5
    
    # Verify status code counts
    assert result.status_counts[200] == 11
    assert result.status_counts[500] == 1
    assert result.status_counts[404] == 2
    assert result.status_counts[503] == 1
    
    # Verify total bytes
    assert result.bytes_total == 67684

    # Verify response times collection
    # valid lines with response times: 
    # line 1: 143, line 2: 250, line 3: 45, line 4: 1200, line 5: 1850, line 12: 50.5, line 13: 10, line 14: 12, line 15: 15, line 19: 5000, line 20: 80
    assert len(result.response_times) == 11
    assert 143.0 in result.response_times
    assert 50.5 in result.response_times
