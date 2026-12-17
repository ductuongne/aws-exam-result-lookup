import re

MSSV_PATTERN = re.compile(r"^[A-Za-z0-9]{6,12}$")


def normalize_and_validate_mssv(raw_mssv: str | None) -> tuple[str | None, str | None]:
    """Kiểm tra và chuẩn hóa MSSV theo đúng quy ước của clean_data.py."""
    mssv = (raw_mssv or "").strip()
    if not mssv:
        return None, "Missing required query parameter: mssv"
    if not MSSV_PATTERN.fullmatch(mssv):
        return None, "Invalid mssv format (expected 6-12 alphanumeric characters)"
    return mssv, None
