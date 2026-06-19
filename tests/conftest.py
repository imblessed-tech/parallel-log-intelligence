import pytest

@pytest.fixture
def sample_log_lines():
    return [
        # 1. Valid, with response time, status 200 (GET)
        '192.168.1.45 - - [06/Jun/2026:14:23:01 +0000] "GET /api/users HTTP/1.1" 200 1452 "-" "Mozilla/5.0" 143',
        # 2. Valid, with response time, status 200 (POST)
        '192.168.1.46 - - [06/Jun/2026:14:23:02 +0000] "POST /api/users HTTP/1.1" 200 512 "-" "Mozilla/5.0" 250',
        # 3. Valid, with response time, status 404 (GET, is_error)
        '192.168.1.47 - - [06/Jun/2026:14:23:03 +0000] "GET /api/invalid HTTP/1.1" 404 231 "-" "Mozilla/5.0" 45',
        # 4. Valid, with response time, status 500 (POST, is_server_error, is_error)
        '192.168.1.45 - - [06/Jun/2026:14:23:04 +0000] "POST /api/checkout HTTP/1.1" 500 98 "-" "Mozilla/5.0" 1200',
        # 5. Valid, with response time, status 200 (GET, slow response)
        '192.168.1.48 - - [06/Jun/2026:14:23:05 +0000] "GET /api/reports HTTP/1.1" 200 54123 "-" "Mozilla/5.0" 1850',
        # 6. Valid, without response time, status 200 (GET, standard format)
        '192.168.1.49 - - [06/Jun/2026:14:24:01 +0000] "GET /index.html HTTP/1.1" 200 4120 "http://referrer.com" "Mozilla/5.0"',
        # 7. Valid, without response time, status 304 (GET)
        '192.168.1.50 - - [06/Jun/2026:14:24:02 +0000] "GET /static/css/main.css HTTP/1.1" 304 0 "-" "Mozilla/5.0"',
        # 8. Valid, without response time, status 403 (GET, is_error)
        '192.168.1.45 - - [06/Jun/2026:14:24:03 +0000] "GET /admin HTTP/1.1" 403 400 "-" "Mozilla/5.0"',
        # 9. Malformed line (completely invalid format)
        'invalid log line data here',
        # 10. Malformed line (bad date format)
        '192.168.1.45 - - [bad-date] "GET /api/users HTTP/1.1" 200 1452 "-" "Mozilla/5.0" 143',
        # 11. Malformed line (bad status)
        '192.168.1.45 - - [06/Jun/2026:14:23:01 +0000] "GET /api/users HTTP/1.1" OK 1452 "-" "Mozilla/5.0" 143',
        # 12. Valid, with float response time, status 200 (GET)
        '192.168.1.51 - - [06/Jun/2026:15:23:01 +0000] "GET /api/v2/items HTTP/1.1" 200 1024 "-" "Mozilla/5.0" 50.5',
        # 13. Valid, with response time, status 404 (GET)
        '192.168.1.45 - - [06/Jun/2026:15:23:02 +0000] "GET /api/missing HTTP/1.1" 404 120 "-" "Mozilla/5.0" 10',
        # 14. Valid, with response time, status 200 (POST)
        '192.168.1.45 - - [06/Jun/2026:15:23:03 +0000] "POST /api/users HTTP/1.1" 200 450 "-" "Mozilla/5.0" 12',
        # 15. Valid, with response time, status 200 (GET)
        '192.168.1.45 - - [06/Jun/2026:15:23:04 +0000] "GET /api/users HTTP/1.1" 200 1450 "-" "Mozilla/5.0" 15',
        # 16. Valid, without response time, status 200 (GET)
        '192.168.1.52 - - [06/Jun/2026:16:23:01 +0000] "GET /blog HTTP/1.1" 200 2048 "-" "Mozilla/5.0"',
        # 17. Valid, without response time, status 200 (GET)
        '192.168.1.53 - - [06/Jun/2026:16:23:02 +0000] "GET /about HTTP/1.1" 200 1024 "-" "Mozilla/5.0"',
        # 18. Valid, without response time, status 200 (GET)
        '192.168.1.54 - - [06/Jun/2026:16:23:03 +0000] "GET /contact HTTP/1.1" 200 512 "-" "Mozilla/5.0"',
        # 19. Valid, with response time, status 503 (GET, is_server_error, is_error)
        '192.168.1.45 - - [06/Jun/2026:16:23:04 +0000] "GET /api/db HTTP/1.1" 503 0 "-" "Mozilla/5.0" 5000',
        # 20. Valid, with response time, status 200 (GET)
        '192.168.1.55 - - [06/Jun/2026:16:23:05 +0000] "GET /api/users?name=test HTTP/1.1" 200 120 "-" "Mozilla/5.0" 80'
    ]
