import logging

from cache import RedisCache
from config import load_settings
from repository import DynamoRepository
from responses import service_unavailable_response
from service import ExamLookupService

logging.getLogger().setLevel(logging.INFO)
logger = logging.getLogger(__name__)

_service: ExamLookupService | None = None


def _get_service() -> ExamLookupService:
    global _service
    if _service is None:
        settings = load_settings()
        _service = ExamLookupService(
            settings=settings,
            cache=RedisCache(settings),
            repository=DynamoRepository(settings),
        )
    return _service


def lambda_handler(event: dict, context) -> dict:
    """Điểm vào AWS Lambda cho endpoint GET /results?mssv=..."""
    try:
        params = (event or {}).get("queryStringParameters") or {}
        raw_mssv = params.get("mssv")
        return _get_service().lookup(raw_mssv)
    except Exception:
        logger.exception("Unhandled exception in ExamLookupFunction")
        return service_unavailable_response()
