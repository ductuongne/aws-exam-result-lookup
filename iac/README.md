# Infrastructure as Code (AWS SAM)

Thư mục này chứa toàn bộ cấu hình Infrastructure as Code (IaC) bằng **AWS SAM** để triển khai hệ thống **Tra cứu kết quả thi chịu tải đột biến (10000 CCU)**.

## 1. Cấu trúc thư mục

```text
iac/
  template.yaml                  # Template AWS SAM chính (6 tầng tài nguyên)
  parameters/
    normal.json                  # Tham số chạy bình thường / Load Test (50 RCU)
    bottleneck-test.json         # Tham số Chaos Test nghẽn cổ chai (2 RCU)
  monitoring/                    # Thư mục lưu cấu hình/tài liệu giám sát bổ sung
  README.md                      # Tài liệu hướng dẫn triển khai IaC
```

## 2. Ràng buộc AWS Learner Lab

Template tuân thủ các ràng buộc cứng của AWS Learner Lab:
- **Region:** Chỉ triển khai trên `us-east-1` hoặc `us-west-2`.
- **IAM:** Không tạo `AWS::IAM::Role`, `AWS::IAM::Policy` hay `AWS::IAM::User`. Lambda sử dụng sẵn `arn:aws:iam::${AWS::AccountId}:role/LabRole`.
- **Chi phí mạng (No NAT Gateway):** Không tạo NAT Gateway. Lambda nằm trong 2 private subnet và truy cập DynamoDB qua **Gateway VPC Endpoint** miễn phí (`com.amazonaws.${AWS::Region}.dynamodb`).
- **Tagging:** Tất cả tài nguyên hỗ trợ gắn thẻ đều có `Project=ExamLookup` và `Owner=<OwnerTag>`.

## 3. Tham số cấu hình (`Parameters`)

| Tham số | Kiểu | Mặc định | Mô tả & Cách dùng |
| --- | --- | --- | --- |
| `EnableApiCache` | `String` | `"true"` | Bật (`"true"`) hoặc tắt (`"false"`) API Gateway Stage Cache (`0.5 GB`) để tiết kiệm ngân sách Lab. |
| `DynamoReadCapacity` | `Number` | `5` | RCU cho bảng `ExamResults` (`50` khi Load Test, `2` khi Chaos Test, `5` bình thường). |
| `DynamoWriteCapacity` | `Number` | `5` | WCU cho bảng `ExamResults` (`300` khi nạp 100.000 bản ghi, `5` bình thường). |
| `ApiThrottleRateLimit` | `Number` | `5000` | Giới hạn request ổn định mỗi giây trên API Gateway. |
| `ApiThrottleBurstLimit` | `Number` | `5000` | Giới hạn request đột biến (burst) trên API Gateway. |
| `AlertEmail` | `String` | `"your-email@example.com"` | Email nhận cảnh báo từ SNS `AlertTopic`. |
| `OwnerTag` | `String` | `"Thinh-Tuong"` | Giá trị thẻ `Owner` gắn cho tài nguyên AWS. |
| `CreateDynamoTable` | `String` | `"true"` | Đặt `"false"` nếu muốn tái sử dụng bảng `ExamResults` đã tạo thủ công từ Tuần 1. |
| `ApiLoggingLevel` | `String` | `"OFF"` | Mức log API Gateway (`OFF`, `ERROR`, `INFO`). Mặc định `OFF` để tránh lỗi thiếu `CloudWatchRoleArn` trên Learner Lab. |

## 4. Tài nguyên được khởi tạo & Outputs

1. **Mạng nội bộ:** `ExamVPC` (`10.0.0.0/16`), `SubnetA` (`10.0.1.0/24`), `SubnetB` (`10.0.2.0/24`), `PrivateRouteTable`, `DynamoDBEndpoint` (Gateway), `ExamLambdaSG`, `ExamRedisSG` (chỉ mở TCP `6379` từ `ExamLambdaSG`).
2. **Cache bộ nhớ:** `RedisSubnetGroup` và `ExamRedisCluster` (`cache.t3.micro`, 1 node).
3. **Lưu trữ:** `ExamResultsTable` (`ExamResults`, Partition Key `mssv`, `PROVISIONED`) — chỉ tạo khi `CreateDynamoTable="true"`.
4. **Tầng biên:** `ExamApi` (`ExamResultAPI`, stage `prod`, CORS `GET,OPTIONS`, Stage Cache `0.5 GB`, TTL `300s`, MethodSettings cho `/~1results`).
5. **Tầng xử lý:** `ExamLookupFunction` (`python3.12`, `256 MB`, timeout `5s`, `ReservedConcurrentExecutions: 10`, chạy trong VPC, bắt buộc query param `mssv` làm Cache Key).
6. **Giám sát & Cảnh báo:** `AlertTopic` (SNS email), 4 CloudWatch Alarms (`Api4XXSpikeAlarm`, `Api5XXSpikeAlarm`, `LambdaThrottleAlarm`, `DynamoDBThrottleAlarm`) và `ExamLookupDashboard`.

**Outputs sau khi deploy:** `ApiInvokeUrl`, `RedisEndpoint`, `DynamoTableName`, `LambdaFunctionName`.

## 5. Hướng dẫn triển khai

Bạn có thể chọn **1 trong 2 cách**: chạy trên **AWS CloudShell** (nhanh nhất, không cần cài gì lên máy) hoặc chạy từ **máy Windows cá nhân**.

### Cách A: Chạy trên AWS CloudShell (Khuyên dùng)
CloudShell trong AWS Console đã cài sẵn `aws` CLI, `sam` CLI, `git`, `jq` và tự động nhận quyền phiên Learner Lab hiện tại:

1. Mở **AWS Learner Lab** → **AWS Console** → bấm biểu tượng **CloudShell (`>_`)** ở góc trên bên phải.
2. Clone repo và cập nhật `AlertEmail` trong `iac/parameters/normal.json` (và `bottleneck-test.json`):
   ```bash
   git clone https://github.com/ductuongne/aws-exam-result-lookup.git
   cd aws-exam-result-lookup
   ```
3. Build và deploy (`50 RCU`):
   ```bash
   sam validate -t iac/template.yaml
   sam build -t iac/template.yaml

   OVERRIDES=$(jq -r '.[] | "\(.ParameterKey)=\(.ParameterValue)"' iac/parameters/normal.json | tr '\n' ' ')
   sam deploy --stack-name exam-lookup --region us-east-1 --resolve-s3 --parameter-overrides $OVERRIDES
   ```

### Cách B: Chạy từ máy Windows cá nhân
1. Cài đặt **AWS CLI** và **AWS SAM CLI** (rồi mở lại terminal):
   ```powershell
   winget install Amazon.AWSCLI
   winget install Amazon.SAM-CLI
   ```
2. Nạp credentials phiên Learner Lab hiện tại (copy từ **AWS Details → Show**):
   ```powershell
   $env:AWS_ACCESS_KEY_ID="ASIA..."
   $env:AWS_SECRET_ACCESS_KEY="..."
   $env:AWS_SESSION_TOKEN="..."
   $env:AWS_DEFAULT_REGION="us-east-1"
   aws sts get-caller-identity
   ```
3. Cập nhật `AlertEmail` trong [parameters/normal.json](parameters/normal.json) và [parameters/bottleneck-test.json](parameters/bottleneck-test.json) thành email thật của bạn.

### Bước 1: Kiểm tra & Build (chạy từ thư mục gốc repo)

```powershell
sam validate -t iac/template.yaml
sam build -t iac/template.yaml
```
*(Nếu máy dùng Python khác `3.12` và `sam build` báo lỗi phiên bản, dùng `sam build -t iac/template.yaml --use-container` nếu có Docker hoặc cài Python 3.12.)*

### Bước 2: Deploy theo kịch bản

**PowerShell — Chế độ bình thường / Load Test (`50 RCU`):**
```powershell
$items = Get-Content iac/parameters/normal.json -Raw | ConvertFrom-Json
$overrides = @($items | ForEach-Object { "$($_.ParameterKey)=$($_.ParameterValue)" })
sam deploy --stack-name exam-lookup --region us-east-1 --resolve-s3 --parameter-overrides $overrides
```

**PowerShell — Chế độ Chaos Test (`2 RCU`):**
```powershell
$items = Get-Content iac/parameters/bottleneck-test.json -Raw | ConvertFrom-Json
$overrides = @($items | ForEach-Object { "$($_.ParameterKey)=$($_.ParameterValue)" })
sam deploy --stack-name exam-lookup --region us-east-1 --resolve-s3 --parameter-overrides $overrides
```

**Bash (tương đương):**
```bash
OVERRIDES=$(jq -r '.[] | "\(.ParameterKey)=\(.ParameterValue)"' iac/parameters/normal.json | tr '\n' ' ')
sam deploy --stack-name exam-lookup --region us-east-1 --resolve-s3 --parameter-overrides $OVERRIDES
```

**Tắt nhanh API Cache để tiết kiệm chi phí khi không test:**
```powershell
sam deploy --stack-name exam-lookup --region us-east-1 --resolve-s3 --parameter-overrides EnableApiCache=false DynamoReadCapacity=5 DynamoWriteCapacity=5
```

### Bước 3: Kiểm thử nhanh & Xác nhận cảnh báo
- Mở email để bấm **Confirm subscription** cho SNS `AlertTopic`.
- Gọi thử endpoint từ `ApiInvokeUrl` trong Outputs:
  ```powershell
  curl "<ApiInvokeUrl>?mssv=01000001"
  ```

### Bước 4: Dọn dẹp tài nguyên sau khi demo
```powershell
sam delete --stack-name exam-lookup --region us-east-1
```

## 6. Xử lý lỗi thường gặp trên Learner Lab

- **`ExamResults already exists`:** Đổi `CreateDynamoTable` thành `"false"` trong file tham số để dùng lại bảng đã tạo từ Tuần 1 (hoặc xóa bảng cũ trước khi deploy).
- **`CloudWatch Logs role ARN must be set in account settings`:** Giữ `ApiLoggingLevel="OFF"` (mặc định). Chỉ bật `"ERROR"` nếu tài khoản đã gắn `LabRole` vào API Gateway Account Settings.
- **`ExpiredTokenException`:** Phiên Learner Lab đã hết hạn; lấy lại credentials mới từ **AWS Details** và nạp lại trước khi chạy `sam deploy`.
