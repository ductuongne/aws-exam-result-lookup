import logging

from cache import RedisCache
from config import Settings
from repository import DynamoRepository, RepositoryError
from responses import (
    bad_request_response,
    not_found_response,
    ok_response,
    service_unavailable_response,
)
from validators import normalize_and_validate_mssv

logger = logging.getLogger(__name__)


class ExamLookupService:
    """Điều phối luồng: Validate -> Redis Look-aside -> DynamoDB -> Negative Cache / Stale Fallback."""

    def __init__(
        self,
        settings: Settings,
        cache: RedisCache,
        repository: DynamoRepository,
    ) -> None:
        self._settings = settings
        self._cache = cache
        self._repository = repository

    def lookup(self, raw_mssv: str | None) -> dict:
        mssv, error_msg = normalize_and_validate_mssv(raw_mssv)
        if error_msg or mssv is None:
            return bad_request_response(error_msg or "Invalid mssv")

        cache_result = self._cache.get_exam_result(mssv)
        if cache_result.status == "HIT" and cache_result.data is not None:
            return ok_response(
                cache_result.data,
                source="redis",
                cache_status="HIT",
                cache_ttl=self._settings.cache_ttl,
            )

        if cache_result.status == "NEGATIVE_HIT":
            return not_found_response(mssv, cache_status="NEGATIVE_HIT")

        miss_status = "BYPASS" if cache_result.status == "ERROR" else "MISS"

        try:
            data = self._repository.get_exam_result(mssv)
        except RepositoryError as exc:
            logger.warning(
                "Attempting stale fallback for mssv=%s after DynamoDB error (%s)",
                mssv,
                exc.code,
            )
            stale_data = self._cache.get_stale_result(mssv)
            if stale_data is not None:
                return ok_response(
                    stale_data,
                    source="redis-stale",
                    cache_status="STALE",
                    cache_ttl=self._settings.cache_ttl,
                    stale=True,
                )
            return service_unavailable_response()

        if data is None:
            self._cache.set_negative_cache(mssv)
            return not_found_response(mssv, cache_status=miss_status)

        self._cache.set_exam_result(mssv, data)
        return ok_response(
            data,
            source="dynamodb",
            cache_status=miss_status,
            cache_ttl=self._settings.cache_ttl,
        )
