import pytest
import logging
from datetime import datetime, timezone
from src.analyzer.parser import LogParser
from src.analyzer.models import LogEntry

def test_parse_valid_line_with_response_time():
    line = '192.168.1.45 - - [06/Jun/2026:14:23:01 +0000] "GET /api/users HTTP/1.1" 200 1452 "-" "Mozilla/5.0" 143'
    entry = LogParser.parse_line(line)
    
    assert entry is not None
    assert entry.ip == "192.168.1.45"
    assert entry.timestamp == datetime(2026, 6, 6, 14, 23, 1, tzinfo=timezone.utc)
    assert entry.method == "GET"
    assert entry.path == "/api/users"
    assert entry.status == 200
    assert entry.bytes_sent == 1452
    assert entry.referrer is None
    assert entry.user_agent == "Mozilla/5.0"
    assert entry.response_time_ms == 143.0
    assert entry.is_error is False
    assert entry.is_server_error is False
    assert entry.endpoint == "/api/users"

def test_parse_valid_line_without_response_time():
    line = '192.168.1.49 - - [06/Jun/2026:14:24:01 +0000] "GET /index.html HTTP/1.1" 200 4120 "http://referrer.com" "Mozilla/5.0"'
    entry = LogParser.parse_line(line)
    
    assert entry is not None
    assert entry.ip == "192.168.1.49"
    assert entry.method == "GET"
    assert entry.path == "/index.html"
    assert entry.status == 200
    assert entry.bytes_sent == 4120
    assert entry.referrer == "http://referrer.com"
    assert entry.user_agent == "Mozilla/5.0"
    assert entry.response_time_ms is None

def test_parse_malformed_line_returns_none():
    assert LogParser.parse_line("invalid log line data here") is None
    assert LogParser.parse_line('192.168.1.45 - - [bad-date] "GET /api/users HTTP/1.1" 200 1452 "-" "Mozilla/5.0"') is None
    assert LogParser.parse_line('192.168.1.45 - - [06/Jun/2026:14:23:01 +0000] "GET /api/users HTTP/1.1" OK 1452 "-" "Mozilla/5.0"') is None

@pytest.mark.parametrize("log_line,expected_ip,expected_status,expected_rt", [
    (
        '10.0.0.1 - - [01/Jan/2026:00:00:00 +0000] "GET /test HTTP/1.1" 200 50 "-" "-"',
        "10.0.0.1", 200, None
    ),
    (
        '10.0.0.2 - - [01/Jan/2026:00:00:00 +0000] "POST /submit HTTP/1.0" 201 100 "-" "-" 42',
        "10.0.0.2", 201, 42.0
    ),
    (
        '10.0.0.3 - - [01/Jan/2026:00:00:00 +0000] "DELETE /delete HTTP/1.1" 404 0 "-" "-" 10.5',
        "10.0.0.3", 404, 10.5
    ),
    (
        '172.16.254.1 - - [01/Jan/2026:00:00:00 +0000] "PUT /update HTTP/2.0" 500 - "-" "-" 999',
        "172.16.254.1", 500, 999.0
    ),
    (
        '8.8.8.8 - - [01/Jan/2026:00:00:00 +0000] "GET /path?query=1 HTTP/1.1" 200 1234 "http://google.com" "Safari" 1',
        "8.8.8.8", 200, 1.0
    )
])
def test_parametrized_formats(log_line, expected_ip, expected_status, expected_rt):
    entry = LogParser.parse_line(log_line)
    assert entry is not None
    assert entry.ip == expected_ip
    assert entry.status == expected_status
    assert entry.response_time_ms == expected_rt
    if expected_status == 500:
        assert entry.bytes_sent == 0
        assert entry.is_server_error is True

def test_parse_file_chunk_warning_on_high_error_rate(caplog):
    lines = [
        "valid_but_not_really_1",
        "valid_but_not_really_2",
        '192.168.1.45 - - [06/Jun/2026:14:23:01 +0000] "GET /api/users HTTP/1.1" 200 1452 "-" "Mozilla/5.0" 143'
    ]
    with caplog.at_level(logging.WARNING):
        entries = LogParser.parse_file_chunk(lines)
    
    assert len(entries) == 1
    assert any("malformed lines" in record.message for record in caplog.records)
