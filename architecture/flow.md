Luồng xử lý

[1] Client (GET /results?mssv=...)
    |
    v
[2] API Gateway (REST API)
    |-- Tra nhiều quá vượt Rate limit ------------> Trả về 429 Too Many Requests (Dừng)
    |-- Kiểm tra Stage Cache (0.5GB, TTL 300s):
            |-- Cache HIT ------------> Trả về 200 OK (Dừng)
            |-- Cache MISS -----------> Gọi xuống Lambda
                |
                v
[3] AWS Lambda (Trong VPC, với tối đa 10 luồng đồng thời)
    |-- Hết 10 slot ----------------> Lambda từ chối -> Trả về 503 Service Unavailable (Dừng)
    |-- Còn slot -> Chạy code trong lamda:
            |-- Sai định dạng mssv ---> Trả về 400 Bad Request (Dừng)
            |-- mssv hợp lệ ----------> Gọi xuống truy vấn Redis 
                |
                v
[4] ElastiCache Redis (TCP 6379, timeout 50-100ms)
    |-- Có dữ liệu điểm ------------> Trả về 200 OK + Lưu vào Stage Cache (Dừng)
    |-- Có cache MSSV không tồn tại -> Trả về 404 Not Found (Dừng)
    |-- Không tìm thấy hoặc Lỗi Redis -> Gọi xuống truy vấn DynamoDB
            |
            v
[5] Amazon DynamoDB (Qua Gateway VPC Endpoint)
    |-- Tìm thấy bản ghi -----------> Lưu Redis (TTL 300s + Stale TTL 3600s) -> Trả về 200 OK
    |-- Không có bản ghi -----------> Lưu Redis MSSV không tồn tại (TTL 30s) -> Trả về 404 Not Found
    |-- Xảy ra lỗi -----------------> Quay lại đọc bản stale trong Redis:
            |-- Còn bản stale --------> Trả về 200 OK
            |-- Không còn ------------> Trả về 503 Service Unavailable

-------
[Giám sát song song 2 -> 5]
CloudWatch (Metrics & Logs) -> 4 Alarms (Status 4XX, 5XX, Lambda, DynamoDB) -> Gửi cảnh báo