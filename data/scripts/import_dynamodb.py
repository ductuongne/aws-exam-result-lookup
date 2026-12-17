import csv
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from decimal import Decimal
import boto3

CSV_FILE = "data/raw/cleaned_100k.csv"
TABLE_NAME = "ExamResults"
REGION = "us-east-1"
WORKERS = 8
CHUNK_SIZE = 5000


def parse_row(row):
    item = {"mssv": row["mssv"]}
    for subject, score in row.items():
        if subject != "mssv" and score:
            item[subject] = Decimal(score)
    return item


def write_chunk(items):
    table = boto3.resource("dynamodb", region_name=REGION).Table(TABLE_NAME)
    with table.batch_writer() as batch:
        for item in items:
            batch.put_item(Item=item)
    return len(items)


def main():
    start = time.time()
    with open(CSV_FILE, encoding="utf-8") as file:
        items = [parse_row(row) for row in csv.DictReader(file)]

    chunks = [items[i:i + CHUNK_SIZE] for i in range(0, len(items), CHUNK_SIZE)]
    total_written = 0

    with ThreadPoolExecutor(max_workers=WORKERS) as executor:
        futures = [executor.submit(write_chunk, chunk) for chunk in chunks]
        for future in as_completed(futures):
            total_written += future.result()
            if total_written % 20000 == 0 or total_written == len(items):
                print(f"Đã nạp {total_written:,}/{len(items):,} bản ghi...")

    elapsed = time.time() - start
    print(f"Hoàn tất nạp {total_written:,} bản ghi lên bảng {TABLE_NAME} trong {elapsed:.1f}s")


if __name__ == "__main__":
    main()