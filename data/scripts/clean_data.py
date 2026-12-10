import csv
import os
import random
import re
import unicodedata

RAW_CSV = "data/raw/diem_thi_goc.csv"
CLEANED_CSV = "data/raw/cleaned_100k.csv"
SAMPLE_CSV = "data/sample/sample_scores.csv"
MSSV_FILE = "data/raw/mssv_list.txt"

MAX_RECORDS = 100000
SAMPLE_SIZE = 10
MSSV_LENGTH = 8

COLUMNS = ["mssv", "toan", "ngu_van", "ngoai_ngu", "vat_ly", "hoa_hoc",
           "sinh_hoc", "lich_su", "dia_ly", "gdcd"]

HEADER_ALIASES = {
    "mssv": "mssv",
    "sbd": "mssv",
    "so_bao_danh": "mssv",
    "toan": "toan",
    "ngu_van": "ngu_van",
    "van": "ngu_van",
    "ngoai_ngu": "ngoai_ngu",
    "tieng_anh": "ngoai_ngu",
    "vat_ly": "vat_ly",
    "vat_li": "vat_ly",
    "ly": "vat_ly",
    "hoa_hoc": "hoa_hoc",
    "hoa": "hoa_hoc",
    "sinh_hoc": "sinh_hoc",
    "sinh": "sinh_hoc",
    "lich_su": "lich_su",
    "su": "lich_su",
    "dia_ly": "dia_ly",
    "dia_li": "dia_ly",
    "dia": "dia_ly",
    "gdcd": "gdcd",
}

EMPTY_VALUES = {"", "nan", "null", "none", "na"}


def remove_accents(text):
    text = text.replace("đ", "d").replace("Đ", "D")
    decomposed = unicodedata.normalize("NFD", text)
    return "".join(c for c in decomposed if not unicodedata.combining(c))


def to_column_name(header):
    key = remove_accents(header).strip().lower().replace(" ", "_")
    return HEADER_ALIASES.get(key)


def clean_score(raw_value):
    text = str(raw_value or "").strip().replace(",", ".")
    if text.lower() in EMPTY_VALUES:
        return ""
    try:
        score = float(text)
    except ValueError:
        return ""
    if 0 <= score <= 10:
        return f"{score:g}"
    return ""


def clean_mssv(raw_value):
    mssv = str(raw_value or "").strip()
    if mssv.isdigit() and len(mssv) == MSSV_LENGTH - 1:
        mssv = mssv.zfill(MSSV_LENGTH)
    return mssv


def is_valid_mssv(mssv):
    return re.fullmatch(r"[A-Za-z0-9]{6,12}", mssv) is not None


def has_any_score(student):
    return any(student[column] for column in COLUMNS if column != "mssv")


def convert_row(row, column_map):
    student = dict.fromkeys(COLUMNS, "")
    for original_name, column in column_map.items():
        if column == "mssv":
            student["mssv"] = clean_mssv(row.get(original_name))
        elif not student[column]:
            student[column] = clean_score(row.get(original_name))
    return student


def read_valid_students(path):
    students = []
    seen_mssv = set()

    with open(path, encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        column_map = {name: to_column_name(name) for name in reader.fieldnames or []}
        column_map = {name: column for name, column in column_map.items() if column}

        for row in reader:
            student = convert_row(row, column_map)
            if not is_valid_mssv(student["mssv"]):
                continue
            if student["mssv"] in seen_mssv or not has_any_score(student):
                continue
            seen_mssv.add(student["mssv"])
            students.append(student)

    return students


def write_csv(path, students):
    with open(path, "w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(students)


def write_mssv_list(path, students):
    with open(path, "w", encoding="utf-8") as file:
        for student in students:
            file.write(student["mssv"] + "\n")


def main():
    if not os.path.exists(RAW_CSV):
        raise FileNotFoundError(f"Không tìm thấy file gốc: {RAW_CSV}")

    random.seed(42)
    os.makedirs(os.path.dirname(CLEANED_CSV), exist_ok=True)
    os.makedirs(os.path.dirname(SAMPLE_CSV), exist_ok=True)

    students = read_valid_students(RAW_CSV)
    if len(students) > MAX_RECORDS:
        students = random.sample(students, MAX_RECORDS)

    write_csv(CLEANED_CSV, students)
    write_csv(SAMPLE_CSV, students[:SAMPLE_SIZE])
    write_mssv_list(MSSV_FILE, students)

    print(f"Hoàn tất làm sạch: {len(students):,} bản ghi hợp lệ")


if __name__ == "__main__":
    main()