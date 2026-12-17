from dataclasses import dataclass
import json
import logging
from typing import Literal

import redis

from config import Settings

logger = logging.getLogger(__name__)


def fresh_key(mssv: str) -> str:
    return f"exam:{mssv}"


def stale_key(mssv: str) -> str:
    return f"exam:stale:{mssv}"


def negative_key(mssv: str) -> str:
    return f"exam:notfound:{mssv}"


@dataclass
class CacheLookupResult:
    status: Literal["HIT", "NEGATIVE_HIT", "MISS", "ERROR"]
    data: dict | None = None


class RedisCache:
    """Client ElastiCache Redis hỗ trợ Look-aside Cache, Stale Fallback và Negative Cache."""

    def __init__(self, settings: Settings, client=None) -> None:
        self._settings = settings
        self._client = client

    def _get_client(self):
        if self._client is not None:
            return self._client
        if not self._settings.redis_host:
            return None

        timeout = self._settings.redis_timeout_seconds
        self._client = redis.Redis(
            host=self._settings.redis_host,
            port=self._settings.redis_port,
            socket_connect_timeout=timeout,
            socket_timeout=timeout,
            decode_responses=True,
            retry_on_timeout=False,
        )
        return self._client

    def get_exam_result(self, mssv: str) -> CacheLookupResult:
        """Đọc đồng thời fresh cache và negative cache trong 1 lượt Redis MGET."""
        try:
            client = self._get_client()
            if client is None:
                return CacheLookupResult("MISS")

            fresh_raw, neg_raw = client.mget([fresh_key(mssv), negative_key(mssv)])
            if fresh_raw is not None:
                return CacheLookupResult("HIT", json.loads(fresh_raw))
            if neg_raw is not None:
                return CacheLookupResult("NEGATIVE_HIT")
            return CacheLookupResult("MISS")
        except Exception as exc:
            logger.warning("Redis lookup failed for mssv=%s: %s", mssv, exc)
            return CacheLookupResult("ERROR")

    def get_stale_result(self, mssv: str) -> dict | None:
        """Đọc dữ liệu stale dự phòng khi DynamoDB gặp lỗi hoặc bị throttle."""
        try:
            client = self._get_client()
            if client is None:
                return None

            raw = client.get(stale_key(mssv))
            return json.loads(raw) if raw is not None else None
        except Exception as exc:
            logger.warning("Redis stale lookup failed for mssv=%s: %s", mssv, exc)
            return None

    def set_exam_result(self, mssv: str, data: dict) -> None:
        """Ghi best-effort qua pipeline: fresh TTL, stale TTL và xóa negative key."""
        try:
            client = self._get_client()
            if client is None:
                return

            payload = json.dumps(data, ensure_ascii=False)
            pipe = client.pipeline()
            pipe.setex(fresh_key(mssv), self._settings.cache_ttl, payload)
            pipe.setex(stale_key(mssv), self._settings.stale_ttl, payload)
            pipe.delete(negative_key(mssv))
            pipe.execute()
        except Exception as exc:
            logger.warning("Redis write failed for mssv=%s: %s", mssv, exc)

    def set_negative_cache(self, mssv: str) -> None:
        """Ghi best-effort negative cache với TTL ngắn cho MSSV không tồn tại."""
        try:
            client = self._get_client()
            if client is None:
                return

            client.setex(negative_key(mssv), self._settings.negative_ttl, "1")
        except Exception as exc:
            logger.warning("Redis negative cache write failed for mssv=%s: %s", mssv, exc)
