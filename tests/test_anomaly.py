import pytest
from collections import Counter
from src.analyzer.anomaly import AnomalyDetector

@pytest.fixture
def detector():
    return AnomalyDetector()

def test_high_frequency_ips(detector):
    ip_counts = Counter({
        "10.0.0.1": 1500,
        "10.0.0.2": 500,
        "10.0.0.3": 1001,
        "10.0.0.4": 999
    })
    
    anomalies = detector.high_frequency_ips(ip_counts, threshold=1000)
    assert sorted(anomalies) == ["10.0.0.1", "10.0.0.3"]

def test_suspicious_ip_concentration(detector):
    # Total = 100
    ip_counts = Counter({
        "10.0.0.1": 60,  # 60%
        "10.0.0.2": 30,  # 30%
        "10.0.0.3": 10   # 10%
    })
    
    # Threshold 50% (0.50)
    anomalies = detector.suspicious_ip_concentration(ip_counts, threshold=0.50)
    assert anomalies == ["10.0.0.1"]

    # Threshold 25% (0.25)
    anomalies_low = detector.suspicious_ip_concentration(ip_counts, threshold=0.25)
    assert sorted(anomalies_low) == ["10.0.0.1", "10.0.0.2"]

    # Empty counts handling
    assert detector.suspicious_ip_concentration(Counter(), threshold=0.5) == []

def test_error_rate_spike(detector):
    # Total = 100, Errors = 15 (15%) -> Spike is True (> 10%)
    status_counts_spike = Counter({
        200: 85,
        404: 10,
        500: 5
    })
    assert detector.error_rate_spike(status_counts_spike) is True

    # Total = 100, Errors = 5 (5%) -> Spike is False
    status_counts_normal = Counter({
        200: 95,
        404: 3,
        500: 2
    })
    assert detector.error_rate_spike(status_counts_normal) is False

    # Empty handling
    assert detector.error_rate_spike(Counter()) is False

def test_top_endpoints_by_errors(detector):
    error_endpoint_counts = Counter({
        "/api/users": 15,
        "/api/checkout": 42,
        "/index": 1,
        "/login": 20
    })
    
    top = detector.top_endpoints_by_errors(error_endpoint_counts, n=2)
    assert top == [("/api/checkout", 42), ("/login", 20)]

def test_slow_endpoints(detector):
    endpoint_response_times = {
        "/api/reports": [1200.0, 1500.0, 1800.0],  # Avg = 1500 (> 1000)
        "/api/users": [20.0, 30.0],                # Avg = 25
        "/api/checkout": [900.0, 1200.0],           # Avg = 1050 (> 1000)
        "/empty": []
    }
    
    slow = detector.slow_endpoints(endpoint_response_times, threshold_ms=1000)
    assert slow == ["/api/reports", "/api/checkout"]
