# Rules: Backend Lambda & Data Scripts (`src/`, `data/`)

- **Modular Lambda Structure (`src/lookup-lambda/`):**
  - `app.py`: Parse `event["queryStringParameters"]["mssv"]`, validate non-empty string, orchestrate cache lookup, return API Gateway Proxy JSON (`200`, `400`, `404`, `503`).
  - `cache_client.py`: Initialize Redis client outside `lambda_handler` for connection reuse across warm invocations; catch `redis.RedisError` gracefully so cache outages fall back to DynamoDB instead of crashing.
  - `db_client.py`: Initialize `boto3.resource("dynamodb")` outside handler; convert `Decimal` values to `float`/`int` before `json.dumps()`; catch `ClientError` (`ProvisionedThroughputExceededException`) cleanly.
- **Data Import (`data/scripts/`):**
  - Convert numeric scores to `decimal.Decimal` (never Python `float`) for `boto3` DynamoDB `batch_writer()`.
  - Skip empty/absent exam subject columns so items stay compact (< 1 KB).
  - Output valid `mssv` keys to a local gitignored `mssv_list.txt` for load test scripts.