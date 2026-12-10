import csv
import os
import random

TOTAL_STUDENTS = 100000
SAMPLE_SIZE = 10

FULL_CSV = "data/raw/cleaned_100k.csv"
SAMPLE_CSV = "data/sample/sample_scores.csv"
MSSV_FILE = "data/raw/mssv_list.txt"

COLUMNS = ["mssv", "toan", "ngu_van", "ngoai_ngu", "vat_ly", "hoa_hoc",
           "sinh_hoc", "lich_su", "dia_ly", "gdcd"]

COMMON_SUBJECTS = ["toan", "ngu_van", "ngoai_ngu"]
KHTN_SUBJECTS = ["vat_ly", "hoa_hoc", "sinh_hoc"]
KHXH_SUBJECTS = ["lich_su", "dia_ly", "gdcd"]

FREE_STUDENT_BLOCKS = [
    ["toan", "vat_ly", "hoa_hoc"],
    ["toan", "vat_ly", "ngoai_ngu"],
    ["toan", "hoa_hoc", "sinh_hoc"],
    ["ngu_van", "lich_su", "dia_ly"],
    ["toan", "ngu_van", "ngoai_ngu"],
]

MEAN_AND_STD = {
    "toan": (6.6, 1.5),
    "ngu_van": (7.0, 1.2),
    "ngoai_ngu": (5.8, 1.8),
    "vat_ly": (6.7, 1.5),
    "hoa_hoc": (6.6, 1.5),
    "sinh_hoc": (6.3, 1.3),
    "lich_su": (6.5, 1.5),
    "dia_ly": (7.1, 1.2),
    "gdcd": (8.0, 1.0),
}
FREE_STUDENT_MEAN_AND_STD = (7.2, 1.3)

STEP_OF_SUBJECT = {"toan": 0.2, "ngoai_ngu": 0.2}
DEFAULT_STEP = 0.25


def random_score(mean, std, step):
    score = random.gauss(mean, std)
    while score < 0 or score > 10:
        score = random.gauss(mean, std)
    rounded = round(score / step) * step
    return f"{rounded:.2f}".rstrip("0").rstrip(".")


def pick_subjects(group):
    if group == "KHTN":
        return COMMON_SUBJECTS + KHTN_SUBJECTS
    if group == "KHXH":
        return COMMON_SUBJECTS + KHXH_SUBJECTS
    return random.choice(FREE_STUDENT_BLOCKS)


def make_student(index):
    student = dict.fromkeys(COLUMNS, "")
    student["mssv"] = f"01{index:06d}"

    group = random.choices(["KHXH", "KHTN", "FREE"], weights=[55, 35, 10])[0]

    for subject in pick_subjects(group):
        if group == "FREE":
            mean, std = FREE_STUDENT_MEAN_AND_STD
        else:
            mean, std = MEAN_AND_STD[subject]
        step = STEP_OF_SUBJECT.get(subject, DEFAULT_STEP)
        student[subject] = random_score(mean, std, step)

    return student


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
    random.seed(42)

    os.makedirs(os.path.dirname(FULL_CSV), exist_ok=True)
    os.makedirs(os.path.dirname(SAMPLE_CSV), exist_ok=True)

    students = [make_student(i) for i in range(1, TOTAL_STUDENTS + 1)]

    write_csv(FULL_CSV, students)
    write_csv(SAMPLE_CSV, students[:SAMPLE_SIZE])
    write_mssv_list(MSSV_FILE, students)

    print(f"Đã sinh {TOTAL_STUDENTS:,} bản ghi")


if __name__ == "__main__":
    main()