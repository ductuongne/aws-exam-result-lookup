import json


def build_response(
    status_code: int,
    body: dict,
    *,
    cache_status: str | None = None,
    extra_headers: dict[str, str] | None = None,
) -> dict:
    """Tạo HTTP response chuẩn API Gateway kèm header CORS và trạng thái cache."""
    headers = {
        "Content-Type": "application/json; charset=utf-8",
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Allow-Methods": "GET,OPTIONS",
        "Access-Control-Allow-Headers": "Content-Type,X-Amz-Date,Authorization,X-Api-Key,X-Amz-Security-Token",
        "Access-Control-Expose-Headers": "X-Cache-Status, Retry-After",
    }
    if cache_status:
        headers["X-Cache-Status"] = cache_status
    if extra_headers:
        headers.update(extra_headers)

    return {
        "statusCode": status_code,
        "headers": headers,
        "body": json.dumps(body, ensure_ascii=False),
    }


def ok_response(
    data: dict,
    *,
    source: str,
    cache_status: str,
    cache_ttl: int,
    stale: bool = False,
) -> dict:
    """Trả về 200 OK kèm dữ liệu điểm thi."""
    extra_headers = (
        {"Cache-Control": "no-store", "Warning": '110 - "Response is Stale"'}
        if stale
        else {"Cache-Control": f"public, max-age={cache_ttl}"}
    )
    return build_response(
        200,
        {
            "mssv": data["mssv"],
            "scores": data["scores"],
            "source": source,
            "stale": stale,
        },
        cache_status=cache_status,
        extra_headers=extra_headers,
    )


def bad_request_response(message: str) -> dict:
    """Trả về 400 Bad Request khi thiếu hoặc sai định dạng MSSV."""
    return build_response(
        400,
        {"error": "INVALID_MSSV", "message": message},
    )


def not_found_response(mssv: str, *, cache_status: str) -> dict:
    """Trả về 404 Not Found khi không tìm thấy MSSV."""
    return build_response(
        404,
        {"error": "NOT_FOUND", "mssv": mssv, "message": "Exam result not found"},
        cache_status=cache_status,
    )


def service_unavailable_response(
    message: str = "Service temporarily unavailable, please retry later",
) -> dict:
    """Trả về 503 Service Unavailable khi DynamoDB lỗi và không còn dữ liệu stale."""
    return build_response(
        503,
        {"error": "SERVICE_UNAVAILABLE", "message": message},
        cache_status="ERROR",
        extra_headers={"Retry-After": "5"},
    )
