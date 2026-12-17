# Nhật ký công việc cá nhân — Tuần 2
- **Thành viên:** Nguyễn Phước Thịnh — **MSSV:** `24110339` — **Git:** `thingdaguy`
- **Đề tài:** Exam results lookup system for sudden traffic spikes (Group: Domain Apps)
- **Phạm vi phụ trách Tuần 2:** Hạ tầng AWS dưới dạng mã (AWS SAM IaC), mạng VPC & Endpoint, ElastiCache Redis, API Gateway (Cache + Throttling) và bằng chứng hạ tầng.
- **Thời gian thực hiện:** `11/12/2026` – `17/12/2026` | **Tổng thời lượng:** `11.5 giờ` (Đạt chuẩn $\ge 8\text{h}$/tuần)

---

## 1. Bảng theo dõi công việc theo ngày (Daily Worklog)

| Ngày | Hạng mục công việc thực hiện | Nhánh / Commit | Sản phẩm / Bằng chứng | Thời lượng |
| :---: | :--- | :--- | :--- | :---: |
| **Ngày 1**<br>*(11/12)* | Tiếp nhận nhận xét GVHD Tuần 1; rà soát hạ tầng Cloud hiện có (DynamoDB, S3, Gateway VPC Endpoint) và lập kế hoạch triển khai hạ tầng Tuần 2. | `feat/week2-iac-worklog` | Kế hoạch hạ tầng Tuần 2 | `1.0h` |
| **Ngày 2**<br>*(12/12)* | Thiết kế kiến trúc mạng VPC (`10.0.0.0/16`), 2 Subnets khác AZ, Gateway VPC Endpoint cho DynamoDB (`com.amazonaws.us-east-1.dynamodb`) và 2 Security Groups (`ExamLambdaSG`, `ExamRedisSG`). | `feat/week2-iac-worklog` | `evidence/week-2/sg-redis-inbound-6379.png`<br>`evidence/week-2/sg-lambda-outbound.png` | `1.5h` |
| **Ngày 3**<br>*(13/12)* | Xác định bộ tham số vận hành cho ElastiCache Redis (`cache.t3.micro`, 0 replica), DynamoDB (`300 WCU` khi nạp, `5 WCU / 5 RCU` thường) và API Gateway Stage Cache (`0.5 GB`, TTL `300s`). | `feat/week2-iac-worklog` | `evidence/week-2/dynamodb-table-capacity-50-50.png` | `1.5h` |
| **Ngày 4**<br>*(14/12)* | Phối hợp với Tường kiểm tra luồng nạp 100.000 bản ghi vào DynamoDB và cấu hình kết nối Lambda – Redis trong VPC dùng chung `LabRole` trên Learner Lab. | `feat/week2-iac-worklog` | `evidence/week-2/lambda-reserved-concurrency-10.png`<br>`evidence/week-2/lambda-permissions-labrole.png` | `1.5h` |
| **Ngày 5**<br>*(15/12)* | Khởi tạo bộ mã nguồn AWS SAM IaC (`iac/template.yaml`, `iac/parameters/normal.json`, `bottleneck-test.json`, `iac/README.md`); kiểm tra cú pháp bằng `sam validate` và `sam build`. | `feat/week2-iac-worklog`<br>`764382e` | `iac/template.yaml`<br>`iac/parameters/normal.json` | `2.0h` |
| **Ngày 6**<br>*(16/12)* | Hoàn thiện khai báo API Gateway (`GET /results?mssv=...`, `EnableApiCache`, `ApiLoggingLevel: OFF`, Method Throttling) trong `iac/template.yaml` và triển khai kiểm chứng trên AWS Learner Lab (`us-east-1`). | `feat/week2-iac-worklog`<br>`764382e` | `evidence/week-2/apigw-resources-get-results.png`<br>`evidence/week-2/apigw-stage-prod-cache-throttling.png` | `2.0h` |
| **Ngày 7**<br>*(17/12)* | Phối hợp đo thời gian phản hồi Cache Hit / Cache Miss, kiểm tra chỉ số `CacheHitCount`, `CacheMissCount`, `CurrItems` trên CloudWatch; dọn tài nguyên tính phí theo giờ, hoàn thiện nhật ký cá nhân và mở PR merge vào `main`. | `feat/week2-iac-worklog` | `evidence/week-2/elasticache-redis-cluster-available.png`<br>`evidence/week-2/elasticache-redis-node-endpoint.png`<br>`docs/worklog/week-2/worklog-thinh.md` | `2.0h` |

---

## 2. Khó khăn gặp phải & Cách khắc phục
* **Lỗi `CloudWatchRoleArn` trên AWS Learner Lab:** Khi bật `LoggingLevel: ERROR` cho API Gateway Stage, `sam deploy` báo lỗi do Learner Lab không cho phép tạo IAM Role mới ở cấp tài khoản. **Cách xử lý:** Đổi `LoggingLevel` thành `OFF`, giữ `MetricsEnabled: true` nên vẫn thu thập đầy đủ các chỉ số `CacheHitCount`, `CacheMissCount`, `4XXError`, `5XXError` trên CloudWatch.
* **Rủi ro cạn ngân sách theo giờ:** ElastiCache `cache.t3.micro` và API Gateway Cache `0.5 GB` tính phí liên tục theo giờ. **Cách xử lý:** Tham số hóa `EnableApiCache` trong `template.yaml` và chủ động xóa cụm Redis ngay sau khi hoàn tất phiên đo số liệu.

---

## 3. Khai báo sử dụng công cụ AI cá nhân
* **Công cụ sử dụng:** ChatGPT / Cursor.
* **Nội dung hỗ trợ:** Gợi ý cấu trúc khai báo các tài nguyên VPC, ElastiCache và `AWS::Serverless::Api` trong `iac/template.yaml`.
* **Tự kiểm chứng:** Tự loại bỏ các tài nguyên IAM bị cấm trên Learner Lab, gắn sẵn `LabRole`, kiểm tra cú pháp qua `sam validate --lint` và triển khai kiểm chứng thực tế trên tài khoản AWS của nhóm.
