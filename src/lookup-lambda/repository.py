from decimal import Decimal
import logging

import boto3
from botocore.config import Config

from config import Settings

logger = logging.getLogger(__name__)

SUBJECT_FIELDS = (
    "toan",
    "ngu_van",
    "ngoai_ngu",
    "vat_ly",
    "hoa_hoc",
    "sinh_hoc",
    "lich_su",
    "dia_ly",
    "gdcd",
)


class RepositoryError(Exception):
    """Ngoại lệ khi DynamoDB gặp lỗi hoặc bị throttle."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code


def _convert_number(value):
    if isinstance(value, Decimal):
        return int(value) if value == value.to_integral_value() else float(value)
    return value


def normalize_student_item(item: dict) -> dict:
    """Chuyển bản ghi DynamoDB (Decimal) sang dict thuần tương thích JSON."""
    scores = {
        subject: _convert_number(val)
        for subject, val in item.items()
        if subject != "mssv" and val is not None
    }
    return {
        "mssv": str(item["mssv"]),
        "scores": scores,
    }


class DynamoRepository:
    """Repository DynamoDB với timeout ngắn để fail-fast khi Chaos Test / Stale Fallback."""

    def __init__(self, settings: Settings, table=None) -> None:
        self._settings = settings
        self._table = table

    def _get_table(self):
        if self._table is not None:
            return self._table

        # Giới hạn max_attempts=1 để fail-fast khi DynamoDB bị throttle ở bài test 2 RCU
        config = Config(
            connect_timeout=self._settings.dynamo_connect_timeout,
            read_timeout=self._settings.dynamo_read_timeout,
            retries={"max_attempts": 1, "mode": "standard"},
        )
        self._table = boto3.resource("dynamodb", config=config).Table(
            self._settings.table_name
        )
        return self._table

    def get_exam_result(self, mssv: str) -> dict | None:
        """Truy vấn điểm thi theo MSSV; ném RepositoryError nếu DynamoDB lỗi."""
        try:
            response = self._get_table().get_item(Key={"mssv": mssv})
        except Exception as exc:
            error_code = "DynamoDBError"
            resp = getattr(exc, "response", None)
            if isinstance(resp, dict):
                error_code = resp.get("Error", {}).get("Code", error_code)
            logger.error("DynamoDB get_item failed for mssv=%s (%s): %s", mssv, error_code, exc)
            raise RepositoryError(code=error_code, message=str(exc)) from exc

        item = response.get("Item")
        if not item:
            return None
        return normalize_student_item(item)
