# Nhật ký công việc cá nhân — Tuần 2
- **Thành viên:** Nguyễn Phước Thịnh — **MSSV:** `24110339` — **Git:** `thingdaguy`
- **Đề tài:** Exam results lookup system for sudden traffic spikes (Group: Domain Apps)
- **Phạm vi phụ trách Tuần 2:** Hạ tầng AWS dưới dạng mã (AWS SAM IaC), mạng VPC & Endpoint, ElastiCache Redis, API Gateway (Cache + Throttling) và bằng chứng hạ tầng.
- **Thời gian thực hiện:** `dd/mm/2026` – `dd/mm/2026` | **Tổng thời lượng:** `11.5 giờ` (Đạt chuẩn $\ge 8\text{h}$/tuần)

---

## 1. Bảng theo dõi công việc theo ngày (Daily Worklog)

| Ngày | Hạng mục công việc thực hiện | Nhánh / Commit | Sản phẩm / Bằng chứng | Thời lượng |
| :---: | :--- | :--- | :--- | :---: |
| **Ngày 1**<br>*(dd/mm)* | Tạo nhánh `feat/iac-core-infrastructure`; khởi tạo khung `iac/template.yaml` gồm VPC (`10.0.0.0/16`), 2 Subnets khác AZ, Gateway VPC Endpoint cho DynamoDB (`com.amazonaws.us-east-1.dynamodb`) và 2 Security Groups (`ExamLambdaSG`, `ExamRedisSG`). | `feat/iac-core-infrastructure`<br>`<commit-hash>` | `iac/template.yaml` | `2.0h` |
| **Ngày 2**<br>*(dd/mm)* | Khai báo ElastiCache Redis (`cache.t3.micro`, 0 replica), bảng DynamoDB `ExamResults` (`300 WCU` để nạp dữ liệu) và `iac/parameters/normal.json`; kiểm tra cú pháp bằng `sam validate` và `sam build`. | `feat/iac-core-infrastructure`<br>`<commit-hash>` | `iac/template.yaml`<br>`iac/parameters/normal.json` | `2.0h` |
| **Ngày 3**<br>*(dd/mm)* | Deploy stack lên AWS Learner Lab (`us-east-1`); phối hợp với Tường kiểm tra sau khi nạp xong 100.000 bản ghi và hạ công suất DynamoDB về `5 WCU / 5 RCU` để tối ưu chi phí. | `feat/iac-core-infrastructure`<br>`<commit-hash>` | `evidence/week-2/infra-dynamodb.png` | `1.5h` |
| **Ngày 4**<br>*(dd/mm)* | Cấu hình API Gateway (`GET /results?mssv=...`), bật Stage Cache (`0.5 GB`, TTL `300s`, cache key `mssv`), Method Throttling và đặt `LoggingLevel: OFF` để tương thích Learner Lab; mở PR merge vào `main`. | `feat/iac-core-infrastructure`<br>`PR #<số-PR>` | `ApiInvokeUrl` hoạt động ổn định | `2.0h` |
| **Ngày 5**<br>*(dd/mm)* | Phối hợp bật/tắt Stage Cache giữa các kịch bản đo độ trễ; kiểm tra các chỉ số `CacheHitCount`, `CacheMissCount` của API Gateway và `CurrItems` của Redis trên CloudWatch. | `docs/week-2-infra-evidence`<br>`<commit-hash>` | `evidence/week-2/infra-apigw-cache.png`<br>`evidence/week-2/infra-redis.png` | `1.5h` |
| **Ngày 6**<br>*(dd/mm)* | Chụp đầy đủ bằng chứng Console và CLI (kèm `aws sts get-caller-identity`, `date -u`, `region`), chuẩn hóa tên file và đẩy lên thư mục `evidence/week-2/`. | `docs/week-2-infra-evidence`<br>`<commit-hash>` | Bộ ảnh bằng chứng hạ tầng Tuần 2 | `1.5h` |
| **Ngày 7**<br>*(dd/mm)* | Xóa cụm ElastiCache Redis và tắt API Gateway Stage Cache cuối phiên kiểm thử để bảo toàn ngân sách Lab; hoàn thiện nhật ký cá nhân và mở PR merge vào `main`. | `docs/week-2-infra-evidence`<br>`PR #<số-PR>` | `docs/worklog/week-2/worklog-thinh.md` | `1.0h` |

---

## 2. Khó khăn gặp phải & Cách khắc phục
* **Lỗi `CloudWatchRoleArn` trên AWS Learner Lab:** Khi bật `LoggingLevel: ERROR` cho API Gateway Stage, `sam deploy` báo lỗi do Learner Lab không cho phép tạo IAM Role mới ở cấp tài khoản. **Cách xử lý:** Đổi `LoggingLevel` thành `OFF`, giữ `MetricsEnabled: true` nên vẫn thu thập đầy đủ các chỉ số `CacheHitCount`, `CacheMissCount`, `4XXError`, `5XXError` trên CloudWatch.
* **Rủi ro cạn ngân sách theo giờ:** ElastiCache `cache.t3.micro` và API Gateway Cache `0.5 GB` tính phí liên tục theo giờ. **Cách xử lý:** Tham số hóa `EnableApiCache` trong `template.yaml` và chủ động xóa cụm Redis ngay sau khi hoàn tất phiên đo số liệu.

---

## 3. Khai báo sử dụng công cụ AI cá nhân
* **Công cụ sử dụng:** ChatGPT / Cursor.
* **Nội dung hỗ trợ:** Gợi ý cấu trúc khai báo các tài nguyên VPC, ElastiCache và `AWS::Serverless::Api` trong `iac/template.yaml`.
* **Tự kiểm chứng:** Tự loại bỏ các tài nguyên IAM bị cấm trên Learner Lab, gắn sẵn `LabRole`, kiểm tra cú pháp qua `sam validate --lint` và triển khai kiểm chứng thực tế trên tài khoản AWS của nhóm.
