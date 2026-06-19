from dataclasses import dataclass
from datetime import datetime

@dataclass(slots=True)
class LogEntry:
    ip: str
    timestamp: datetime
    method: str
    path: str
    status: int
    bytes_sent: int
    referrer: str | None
    user_agent: str | None
    response_time_ms: float | None = None

    @property
    def is_error(self) -> bool:
        return self.status >= 400

    @property
    def is_server_error(self) -> bool:
        return self.status >= 500

    @property
    def endpoint(self) -> str:
        return self.path.split("?", maxsplit=1)[0]