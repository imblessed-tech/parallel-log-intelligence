from collections import Counter

class AnomalyDetector:

    # Traffic Anomalies
    def high_frequency_ips(self, ip_counts: Counter[str], threshold: int = 1000) -> list[str]:
        """
        Return list of IPs that appear more than threshold times.
        """
        return [ip for ip, count in ip_counts.items() if count > threshold]

    def suspicious_ip_concentration(self, ip_counts: Counter[str], threshold: float = 0.50) -> list[str]:
        """
        Return IPs responsible for more than threshold
        percentage of total traffic. Default threshold = 50%
        """
        total_requests = sum(ip_counts.values())

        if total_requests == 0:
            return []

        return [
            ip for ip, count in ip_counts.items()
            if (count / total_requests) > threshold
        ]

    # Error Anomalies
    def error_rate_spike(self, status_counts: Counter[int]) -> bool:
        """
        Return True if error rate is above 10%.
        """
        total_status_count = sum(status_counts.values())

        if total_status_count == 0:
            return False

        total_error_count = sum(count for status, count in status_counts.items() if status >= 400)
        return (total_error_count / total_status_count) > 0.1

    def top_endpoints_by_errors(self, error_endpoint_counts: Counter[str], n: int = 5) -> list[tuple[str, int]]:
        """
        Return list of top N endpoints with errors as tuples of (endpoint, error_count).
        """
        return error_endpoint_counts.most_common(n)

    # Performance Anomalies
    def slow_endpoints(self, endpoint_response_times: dict[str, list[float]], threshold_ms: float = 1000) -> list[str]:
        """
        Return endpoints whose average latency exceeds threshold_ms.
        """
        slow = []
        for endpoint, times in endpoint_response_times.items():
            if not times:
                continue

            avg_latency = sum(times) / len(times)

            if avg_latency > threshold_ms:
                slow.append((endpoint, avg_latency))

        # Sort slow endpoints by average latency descending
        slow.sort(key=lambda x: x[1], reverse=True)
        return [endpoint for endpoint, _ in slow]