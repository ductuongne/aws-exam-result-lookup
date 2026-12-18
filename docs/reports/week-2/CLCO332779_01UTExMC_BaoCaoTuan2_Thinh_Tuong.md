# Nhật ký công việc - Tuần 2: Nạp dữ liệu, Hạ tầng IaC & Dịch vụ Tra cứu Lambda

- **Thời gian:** Từ ngày `11/12/2026` đến ngày `18/12/2026`
- **Mục tiêu tuần:** Nạp đủ 100000 bản ghi thí sinh vào DynamoDB; triển khai hạ tầng mạng VPC, Gateway VPC Endpoint, ElastiCache Redis và API Gateway dưới dạng mã AWS SAM IaC; lập trình, triển khai và kiểm thử thực tế Lambda tra cứu điểm.
- **Trạng thái:** Hoàn thành

## 1. Phân công công việc

### Nguyễn Phước Thịnh (MSSV: 24110339)

| STT | Công việc đã thực hiện | Bằng chứng | Thời lượng |
| :---: | :--- | :--- | :---: |
| 1 | Tiếp nhận nhận xét GVHD Tuần 1; rà soát hạ tầng Cloud hiện có (DynamoDB, S3, Gateway VPC Endpoint) và lập kế hoạch triển khai hạ tầng Tuần 2 | Nhánh `feat/week2-iac-worklog` | `1 giờ` |
| 2 | Thiết kế kiến trúc mạng VPC (`10.0.0.0/16`), 2 Subnets khác AZ, Gateway VPC Endpoint cho DynamoDB (`com.amazonaws.us-east-1.dynamodb`) và 2 Security Groups (`ExamLambdaSG`, `ExamRedisSG`) | `evidence/week-2/sg-redis-inbound-6379.png`, `evidence/week-2/sg-lambda-outbound.png` | `1 giờ 30 phút` |
| 3 | Xác định bộ tham số vận hành cho ElastiCache Redis (`cache.t3.micro`, 0 replica), DynamoDB (`300 WCU` khi nạp, `5 WCU / 5 RCU` thường) và API Gateway Stage Cache (`0.5 GB`, TTL `300s`) | `evidence/week-2/dynamodb-table-capacity-50-50.png` | `1 giờ 30 phút` |
| 4 | Phối hợp kiểm tra luồng nạp 100000 bản ghi vào DynamoDB và cấu hình kết nối Lambda – Redis trong VPC dùng chung `LabRole` trên Learner Lab | `evidence/week-2/lambda-reserved-concurrency-10.png`, `evidence/week-2/lambda-permissions-labrole.png` | `1 giờ 30 phút` |
| 5 | Khởi tạo bộ mã nguồn AWS SAM IaC (`iac/template.yaml`, `iac/parameters/normal.json`, `bottleneck-test.json`, `iac/README.md`); kiểm tra cú pháp bằng `sam validate` và `sam build` | Commit `764382e`, `iac/template.yaml`, `iac/parameters/normal.json` | `2 giờ` |
| 6 | Hoàn thiện khai báo API Gateway (`GET /results?mssv=...`, `EnableApiCache`, `ApiLoggingLevel: OFF`, Method Throttling) trong `iac/template.yaml` và triển khai kiểm chứng trên AWS Learner Lab (`us-east-1`) | `evidence/week-2/apigw-resources-get-results.png`, `evidence/week-2/apigw-stage-prod-cache-throttling.png` | `2 giờ` |
| 7 | Phối hợp đo thời gian phản hồi Cache Hit / Cache Miss, kiểm tra chỉ số `CacheHitCount`, `CacheMissCount`, `CurrItems` trên CloudWatch; dọn tài nguyên tính phí theo giờ, hoàn thiện nhật ký cá nhân và mở PR merge vào `main` | `evidence/week-2/elasticache-redis-cluster-available.png`, `evidence/week-2/elasticache-redis-node-endpoint.png`, `docs/worklog/week-2/worklog-thinh.md` | `2 giờ` |

*Tổng thời lượng tuần 2: `11 giờ 30 phút`*

### Nông Đức Tường (MSSV: 24110376)

| STT | Công việc đã thực hiện | Bằng chứng | Thời lượng |
| :---: | :--- | :--- | :---: |
| 1 | Tạo nhánh `feat/lambda-lookup-core`, tối ưu và chạy `data/scripts/import_dynamodb.py` để nạp 100000 bản ghi vào bảng `ExamResults` và xác thực số lượng trên AWS Console | `evidence/week-2/script-nap-100k.png`, `evidence/week-2/aws-db-item.png` | `3 giờ` |
| 2 | Lập trình các module Lambda (`config.py`, `validators.py`, `responses.py`, `repository.py`, `cache.py`, `service.py`, `app.py`), deploy lên AWS, kiểm thử qua Lambda Console và trình duyệt qua URL API Gateway | `src/lookup-lambda/*.py`, `evidence/week-2/lambda-hit-miss.png.png`, `evidence/week-2/lambda.png` | `3 giờ 30 phút` |
| 3 | Tạo nhánh `docs/week-2-worklog`, hoàn thiện nhật ký cá nhân, kê khai công cụ AI và tổng hợp báo cáo Tuần 2 | `docs/worklog/week-2/worklog-tuong.md`, `docs/reports/week-2/CLCO332779_01UTExMC_BaoCaoTuan2_Thinh_Tuong.md` | `2 giờ` |

*Tổng thời lượng tuần 2: `8 giờ 30 phút`*

## 2. Kết quả kỹ thuật đạt được
- Nạp thành công 100000 bản ghi thí sinh vào bảng `ExamResults` trên DynamoDB bằng cách nâng cấp `data/scripts/import_dynamodb.py` chạy song song 8 luồng và điều chỉnh tạm `WriteCapacityUnits` lên `300` trong lúc nạp rồi hạ về `5` sau khi hoàn tất.
- Hoàn thiện bộ mã nguồn hạ tầng dưới dạng mã (AWS SAM IaC) tại thư mục `iac/`, bao gồm VPC (`10.0.0.0/16`), 2 Subnets khác AZ, Gateway VPC Endpoint cho DynamoDB, 2 Security Groups (`ExamLambdaSG`, `ExamRedisSG`), cụm ElastiCache Redis (`cache.t3.micro`, 0 replica) và API Gateway (`GET /results?mssv=...`, Stage Cache `0.5 GB`, TTL `300s`, Method Throttling).
- Lập trình và triển khai hoàn chỉnh hàm Lambda tra cứu điểm tại `src/lookup-lambda/` theo mô hình Look-aside Cache, hỗ trợ Negative Cache và Stale Fallback khi DynamoDB lỗi hoặc bị throttle.
- Kiểm thử thực tế thành công qua Lambda Test Event và URL API Gateway trên trình duyệt với các kịch bản `HIT`, `MISS`, `400`, `404`; xác nhận các chỉ số `CacheHitCount`, `CacheMissCount`, `CurrItems` trên CloudWatch và dọn các tài nguyên tính phí theo giờ sau khi hoàn tất đo đạc.

## 3. Bằng chứng triển khai
- **Mã nguồn dự án:** Lưu trữ và quản lý phiên bản trên GitHub tại https://github.com/ductuongne/aws-exam-result-lookup (các nhánh `feat/lambda-lookup-core`, `feat/week2-iac-worklog`, `docs/week-2-worklog`).
- **Mã nguồn Lambda & IaC:** Các module Lambda tại `src/lookup-lambda/` và cấu hình AWS SAM IaC tại `iac/`.
- **Minh chứng thực thi:** Toàn bộ ảnh chụp xác nhận quá trình nạp 100000 bản ghi, cấu hình VPC, Security Groups, ElastiCache Redis, Lambda và API Gateway được lưu tại thư mục `evidence/week-2/`.
- **Nhật ký & Báo cáo chi tiết:** Nhật ký cá nhân tại `docs/worklog/week-2/worklog-thinh.md`, `docs/worklog/week-2/worklog-tuong.md` và báo cáo tổng hợp tuần 2 tại `docs/reports/week-2/CLCO332779_01UTExMC_BaoCaoTuan2_Thinh_Tuong.md`.

## 4. Khó khăn & Kế hoạch tuần 3
- **Khó khăn:**
  - *Throttle khi nạp dữ liệu vào DynamoDB:* Bảng `ExamResults` mặc định `5 WCU` nên gặp lỗi `ProvisionedThroughputExceededException` và chạy tuần tự 1 luồng quá chậm. Nhóm đã nâng tạm lên `300 WCU` khi nạp rồi hạ về `5 WCU` và tối ưu script chạy 8 luồng song song.
  - *Giới hạn IAM trên AWS Learner Lab:* Khi bật `LoggingLevel: ERROR` cho API Gateway Stage, `sam deploy` gặp lỗi `CloudWatchRoleArn` do không được phép tạo IAM Role mới ở cấp tài khoản. Nhóm chuyển `LoggingLevel` sang `OFF` và giữ `MetricsEnabled: true` để vẫn thu thập đầy đủ metrics trên CloudWatch.
  - *Chi phí theo giờ:* ElastiCache `cache.t3.micro` và API Gateway Cache `0.5 GB` tính phí liên tục theo giờ nên nhóm đã tham số hóa `EnableApiCache` trong `template.yaml` và chủ động xóa cụm Redis ngay sau khi hoàn tất phiên đo số liệu.
- **Kế hoạch tuần 3 dự kiến:** Thực hiện kiểm thử chịu tải (Load Test / Bottleneck Test) với các kịch bản có và không có cache, kiểm chứng cơ chế Stale Fallback khi DynamoDB bị throttle và hoàn thiện giao diện/báo cáo tổng kết dự án.

