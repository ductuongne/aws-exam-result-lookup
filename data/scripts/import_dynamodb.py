import csv
from decimal import Decimal
import boto3

CSV_FILE = "data/raw/cleaned_100k.csv"
TABLE_NAME = "ExamResults"
REGION = "us-east-1"

table = boto3.resource("dynamodb", region_name=REGION).Table(TABLE_NAME)

with open(CSV_FILE, encoding="utf-8") as file, table.batch_writer() as batch:
    for count, row in enumerate(csv.DictReader(file), start=1):
        item = {"mssv": row["mssv"]}
        for subject, score in row.items():
            if subject != "mssv" and score:
                item[subject] = Decimal(score)
        batch.put_item(Item=item)

        if count % 10000 == 0:
            print(f"Đã nạp {count} bản ghi...")

print(f"Hoàn tất nạp lên bảng {TABLE_NAME}")