from dataclasses import dataclass
import os


def _parse_int(value: str | None, default: int) -> int:
    try:
        return int(value) if value is not None else default
    except (TypeError, ValueError):
        return default


def _parse_float(value: str | None, default: float) -> float:
    try:
        return float(value) if value is not None else default
    except (TypeError, ValueError):
        return default


@dataclass(frozen=True)
class Settings:
    """Cấu hình runtime được nạp từ biến môi trường của AWS Lambda."""

    table_name: str = "ExamResults"
    redis_host: str = ""
    redis_port: int = 6379
    redis_timeout_ms: int = 100
    cache_ttl: int = 300
    stale_ttl: int = 3600
    negative_ttl: int = 30
    dynamo_connect_timeout: float = 1.0
    dynamo_read_timeout: float = 2.0

    @property
    def redis_timeout_seconds(self) -> float:
        return max(self.redis_timeout_ms, 10) / 1000.0


def load_settings() -> Settings:
    """Đọc cấu hình từ os.environ với giá trị mặc định an toàn."""
    return Settings(
        table_name=os.environ.get("TABLE_NAME", "ExamResults").strip() or "ExamResults",
        redis_host=os.environ.get("REDIS_HOST", "").strip(),
        redis_port=_parse_int(os.environ.get("REDIS_PORT"), 6379),
        redis_timeout_ms=_parse_int(os.environ.get("REDIS_TIMEOUT_MS"), 100),
        cache_ttl=_parse_int(os.environ.get("CACHE_TTL"), 300),
        stale_ttl=_parse_int(os.environ.get("STALE_TTL"), 3600),
        negative_ttl=_parse_int(os.environ.get("NEGATIVE_TTL"), 30),
        dynamo_connect_timeout=_parse_float(os.environ.get("DYNAMO_CONNECT_TIMEOUT"), 1.0),
        dynamo_read_timeout=_parse_float(os.environ.get("DYNAMO_READ_TIMEOUT"), 2.0),
    )
