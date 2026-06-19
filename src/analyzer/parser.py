import logging
import re
from datetime import datetime, timezone, timedelta

from src.analyzer.models import LogEntry


class LogParser:
    LOG_PATTERN = re.compile(
        r'(?P<ip>\S+)\s+-\s+-\s+'
        r'\[(?P<timestamp>[^\]]+)\]\s+'
        r'"(?P<method>\S+)\s+'
        r'(?P<path>\S+)\s+'
        r'HTTP/[\d.]+"\s+'
        r'(?P<status>\d{3})\s+'
        r'(?P<bytes>\S+)\s+'
        r'"(?P<referrer>[^"]*)"\s+'
        r'"(?P<user_agent>[^"]*)"'
        r'(?:\s+(?P<response_time>\d+(?:\.\d+)?))?'
    )

    @classmethod
    def parse_line(cls, line: str) -> LogEntry | None:
        match = cls.LOG_PATTERN.match(line.strip())

        if match is None:
            return None

        try:
            data = match.groupdict()

            bytes_sent = (
                0
                if data["bytes"] == "-" or data["bytes"] == ""
                else int(data["bytes"])
            )

            response_time = (
                float(data["response_time"])
                if data["response_time"] is not None
                else None
            )

            ts_str = data["timestamp"]
            timestamp = None
            try:
                # Fast manual parser for Apache date format (e.g. "06/Jun/2026:14:23:01 +0000")
                month_map = {
                    "Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4, "May": 5, "Jun": 6,
                    "Jul": 7, "Aug": 8, "Sep": 9, "Oct": 10, "Nov": 11, "Dec": 12
                }
                day = int(ts_str[0:2])
                month = month_map[ts_str[3:6]]
                year = int(ts_str[7:11])
                hour = int(ts_str[12:14])
                minute = int(ts_str[15:17])
                second = int(ts_str[18:20])
                if len(ts_str) >= 26 and (ts_str[21] == '+' or ts_str[21] == '-'):
                    tz_sign = 1 if ts_str[21] == '+' else -1
                    tz_hours = int(ts_str[22:24])
                    tz_minutes = int(ts_str[24:26])
                    tz = timezone(tz_sign * timedelta(hours=tz_hours, minutes=tz_minutes))
                    timestamp = datetime(year, month, day, hour, minute, second, tzinfo=tz)
                else:
                    timestamp = datetime(year, month, day, hour, minute, second)
            except Exception:
                try:
                    timestamp = datetime.strptime(
                        ts_str,
                        "%d/%b/%Y:%H:%M:%S %z",
                    )
                except ValueError:
                    timestamp = datetime.strptime(
                        ts_str,
                        "%d/%b/%Y:%H:%M:%S",
                    )

            referrer = data["referrer"]
            if referrer == "-" or referrer == "":
                referrer = None

            user_agent = data["user_agent"]
            if user_agent == "-" or user_agent == "":
                user_agent = None

            return LogEntry(
                ip=data["ip"],
                timestamp=timestamp,
                method=data["method"],
                path=data["path"],
                status=int(data["status"]),
                bytes_sent=bytes_sent,
                referrer=referrer,
                user_agent=user_agent,
                response_time_ms=response_time,
            )

        except (ValueError, TypeError):
            return None

    @classmethod
    def parse_file_chunk(cls, lines: list[str],) -> list[LogEntry]:
        entries: list[LogEntry] = []
        malformed_count = 0

        for line in lines:
            entry = cls.parse_line(line)

            if entry is None:
                malformed_count += 1
                continue

            entries.append(entry)

        if lines:
            error_rate = malformed_count / len(lines)

            if error_rate > 0.05:
                logging.warning(
                    f"Chunk contains {error_rate * 100:.2f}% malformed lines"
                )

        return entries