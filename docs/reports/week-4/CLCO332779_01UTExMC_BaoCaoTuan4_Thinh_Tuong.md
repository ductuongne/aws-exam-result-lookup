# Nhật ký công việc - Tuần 4: Giao diện S3 UI, Kiểm thử tải 10.000 CCU (`spike10k`), Tối ưu chi phí 24h & Tổng kết dự án

- **Thời gian:** Từ ngày `26/12/2026` đến ngày `01/01/2027`
- **Mục tiêu tuần:** Khôi phục và hoàn tất duyệt báo cáo Tuần 3; xây dựng giao diện tra cứu điểm thi trên S3 Static Website kèm CORS; thực hiện kiểm thử tải cực đại **10.000 CCU** (`spike10k`) từ EC2 Load Generator và đối chiếu trần chịu tải thực đo (**Measured Ceiling**) khớp định cỡ Tuần 3 trong `capacity-report.md`; cập nhật sơ đồ kiến trúc/luồng xử lý (`CACHE_TTL = 600s`); phân tích tối ưu chi phí 24 giờ sau công bố điểm & tổng hợp chi phí thực tế Learner Lab; quay video demo và dọn dẹp tài nguyên.
- **Video demo hệ thống:** [https://youtu.be/gNSlgotEmwY](https://youtu.be/gNSlgotEmwY)
- **Trạng thái:** Hoàn thành

---

## 1. Phân công công việc

### Nguyễn Phước Thịnh (MSSV: 24110339)

| STT | Công việc đã thực hiện | Bằng chứng | Thời lượng |
| :---: | :--- | :--- | :---: |
| 1 | Rà soát nhận xét GVHD Tuần 3, khôi phục mục `Kế hoạch Tuần 4` vào báo cáo Tuần 3 để hoàn tất duyệt Tuần 3 và ghi nhận 3 lưu ý chuyển tiếp sang Tuần 4 | Commit [`4b0d916e`](https://github.com/ductuongne/aws-exam-result-lookup/commit/4b0d916e) — [`CLCO332779_01UTExMC_BaoCaoTuan3_Thinh_Tuong.md`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/docs/reports/week-3/CLCO332779_01UTExMC_BaoCaoTuan3_Thinh_Tuong.md) | `30 phút` |
| 2 | Tạo & cấu hình EC2 Load Generator `t3.large` (`us-east-1`), tăng `ulimit -n 65535`, kết nối SSH và cài đặt `k6` chuẩn bị cho kịch bản tải cực đại `10.000 CCU` | Commit [`a872c671`](https://github.com/ductuongne/aws-exam-result-lookup/commit/a872c671) — [`ec2-loadgen-t3large.png`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/evidence/week-4/ec2-loadgen-t3large.png), [`ec2-ssh-connect.png`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/evidence/week-4/ec2-ssh-connect.png), [`ec2-install-k6.png`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/evidence/week-4/ec2-install-k6.png) | `1 giờ 30 phút` |
| 3 | Chạy kịch bản `SCENARIO=spike10k` (`1.000 → 2.500 → 5.000 → 10.000 CCU`, warm-up `20.000` Hot Keys), xuất `k6_report_spike10k.csv`, `k6_10k.log` và chụp minh chứng k6/CloudWatch/SNS; phân tích số liệu & viết `capacity-report.md` Tuần 4 đối chiếu Measured Ceiling khớp định cỡ Tuần 3 | Commit [`1b7d2dde`](https://github.com/ductuongne/aws-exam-result-lookup/commit/1b7d2dde), [`ba2287a9`](https://github.com/ductuongne/aws-exam-result-lookup/commit/ba2287a9), [`b75e8dc7`](https://github.com/ductuongne/aws-exam-result-lookup/commit/b75e8dc7) — [`capacity-report.md`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/docs/reports/week-4/capacity-report.md), [`k6_report_spike10k.csv`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/tests/loadtest-results/k6_report_spike10k.csv), [`k6_10k.log`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/tests/loadtest-results/k6_10k.log), [`k6-loadtest-spike10k.png`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/evidence/week-4/k6-loadtest-spike10k.png), [`cw-loadtest-spike10k.png`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/evidence/week-4/cw-loadtest-spike10k.png), [`sns-email-spike10k.png`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/evidence/week-4/sns-email-spike10k.png) | `3 giờ` |
| 4 | Merge PR #22 (`feat/week4-spike10k`) vào `main`; phối hợp cùng Nông Đức Tường kiểm thử luồng trình diễn và quay/dựng video demo hệ thống | Commit [`a0487c93`](https://github.com/ductuongne/aws-exam-result-lookup/commit/a0487c93) — [Video demo (`youtu.be/gNSlgotEmwY`)](https://youtu.be/gNSlgotEmwY) | `2 giờ` |
| 5 | Hoàn thiện `worklog-thinh.md` và phối hợp viết báo cáo Tuần 4 (`CLCO332779_01UTExMC_BaoCaoTuan4_Thinh_Tuong.md`), rà soát hash commit 8 ký tự | [`docs/worklog/week-4/worklog-thinh.md`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/docs/worklog/week-4/worklog-thinh.md), [`docs/reports/week-4/CLCO332779_01UTExMC_BaoCaoTuan4_Thinh_Tuong.md`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/docs/reports/week-4/CLCO332779_01UTExMC_BaoCaoTuan4_Thinh_Tuong.md) | `1 giờ 30 phút` |

*Tổng thời lượng tuần 4: `8 giờ 30 phút`*

### Nông Đức Tường (MSSV: 24110376)

| STT | Công việc đã thực hiện | Bằng chứng | Thời lượng |
| :---: | :--- | :--- | :---: |
| 1 | Bổ sung CORS (`Access-Control-Allow-Origin`, `GET`, `OPTIONS`, `Retry-After`) cho API Gateway, Gateway Responses và Lambda; xây dựng giao diện tra cứu (`index.html`, `style.css`, `app.js`, `config.example.js`, `preview-mock.html`, `README.md`) gọi `GET /results?mssv=...`, hiển thị bảng điểm 9 môn và badge `API_GW_HIT` / `REDIS_HIT` / `DYNAMODB_MISS` | Commit [`a4cb76d1`](https://github.com/ductuongne/aws-exam-result-lookup/commit/a4cb76d1), [`4925d8ea`](https://github.com/ductuongne/aws-exam-result-lookup/commit/4925d8ea), [`eddab701`](https://github.com/ductuongne/aws-exam-result-lookup/commit/eddab701), [`76ddc649`](https://github.com/ductuongne/aws-exam-result-lookup/commit/76ddc649) — [`iac/template.yaml`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/iac/template.yaml), [`src/lookup-lambda/responses.py`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/src/lookup-lambda/responses.py), [`src/frontend/`](https://github.com/ductuongne/aws-exam-result-lookup/tree/main/src/frontend) | `3 giờ` |
| 2 | Triển khai giao diện lên S3 Static Website (`us-east-1`), chụp ảnh minh chứng bucket và giao diện tra cứu | Commit [`288fa31d`](https://github.com/ductuongne/aws-exam-result-lookup/commit/288fa31d), [`3d3f0c4e`](https://github.com/ductuongne/aws-exam-result-lookup/commit/3d3f0c4e) — [`s3-static-web.png`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/evidence/week-4/s3-static-web.png), [`ui-home.png`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/evidence/week-4/ui-home.png), [`ui-lookup.png`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/evidence/week-4/ui-lookup.png) | `30 phút` |
| 3 | Cập nhật sơ đồ kiến trúc và luồng xử lý theo TTL mới (`600s`); cùng Nguyễn Phước Thịnh quay & dựng video demo | Commit [`ee288a29`](https://github.com/ductuongne/aws-exam-result-lookup/commit/ee288a29), [`087a363e`](https://github.com/ductuongne/aws-exam-result-lookup/commit/087a363e) — [`flow.md`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/architecture/flow.md), [`architecture-overview.png`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/architecture/diagrams/architecture-overview.png), [`flow-diagram.png`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/architecture/diagrams/flow-diagram.png), [Video demo (`youtu.be/gNSlgotEmwY`)](https://youtu.be/gNSlgotEmwY) | `2 giờ` |
| 4 | Lập bảng tính chi phí 24 giờ theo giá `us-east-1`; viết báo cáo tối ưu chi phí cho kịch bản thực tế, kịch bản stress và chi phí thực tế Cost Explorer (`$7,82`) | Commit [`5bf4271f`](https://github.com/ductuongne/aws-exam-result-lookup/commit/5bf4271f) — [`cost-optimization.md`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/docs/reports/week-4/cost-optimization.md), [`estimate-calculator.png`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/evidence/week-4/estimate-calculator.png) | `2 giờ 30 phút` |
| 5 | Rà soát commit hash 8 ký tự trong báo cáo, cập nhật `.gitignore`, hoàn thiện `worklog-tuong.md` và báo cáo tuần | Commit [`8619883d`](https://github.com/ductuongne/aws-exam-result-lookup/commit/8619883d) — [`docs/worklog/week-4/worklog-tuong.md`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/docs/worklog/week-4/worklog-tuong.md) | `1 giờ 30 phút` |

*Tổng thời lượng tuần 4: `9 giờ 30 phút`*

---

## 2. Kết quả kỹ thuật đạt được

### 2.1 Giao diện tra cứu điểm thi (S3 Static Website), CORS & Cập nhật Kiến trúc
- **CORS & API Responses ([`a4cb76d1`](https://github.com/ductuongne/aws-exam-result-lookup/commit/a4cb76d1), [`eddab701`](https://github.com/ductuongne/aws-exam-result-lookup/commit/eddab701)):** Bổ sung header CORS (`Access-Control-Allow-Origin`, `GET`, `OPTIONS`) và `Retry-After` cho cả Lambda responses ([`responses.py`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/src/lookup-lambda/responses.py)) lẫn Gateway Responses (`4XX` / `5XX` / `429`) trong [`iac/template.yaml`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/iac/template.yaml) để trình duyệt đọc được thông báo lỗi khi bị throttle.
- **Giao diện Static Web trên S3 ([`76ddc649`](https://github.com/ductuongne/aws-exam-result-lookup/commit/76ddc649), [`288fa31d`](https://github.com/ductuongne/aws-exam-result-lookup/commit/288fa31d), [`3d3f0c4e`](https://github.com/ductuongne/aws-exam-result-lookup/commit/3d3f0c4e)):** Xây dựng frontend thuần HTML/CSS/JS trong [`src/frontend/`](https://github.com/ductuongne/aws-exam-result-lookup/tree/main/src/frontend) gọi `GET /results?mssv=...`, hiển thị bảng điểm 9 môn, pipeline & badge tầng xử lý (`API_GW_HIT` / `REDIS_HIT` / `DYNAMODB_MISS`) và xử lý lỗi `404` / `429` / `5xx`; triển khai lên S3 bucket riêng `exam-lookup-ui-thinh-tuong-2026` (`us-east-1`, tag `Project=ExamLookup`, `Owner=Thinh-Tuong`) với bằng chứng [`s3-static-web.png`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/evidence/week-4/s3-static-web.png), [`ui-home.png`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/evidence/week-4/ui-home.png), [`ui-lookup.png`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/evidence/week-4/ui-lookup.png).
- **Đồng bộ Sơ đồ Kiến trúc & Luồng xử lý ([`ee288a29`](https://github.com/ductuongne/aws-exam-result-lookup/commit/ee288a29), [`087a363e`](https://github.com/ductuongne/aws-exam-result-lookup/commit/087a363e)):** Cập nhật [`flow.md`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/architecture/flow.md), [`architecture-overview.drawio`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/architecture/diagrams/architecture-overview.drawio) / [`.png`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/architecture/diagrams/architecture-overview.png) và [`flow-diagram.drawio`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/architecture/diagrams/flow-diagram.drawio) / [`.png`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/architecture/diagrams/flow-diagram.png) khớp cấu hình thực tế Redis `CACHE_TTL = 600s` (Stale `3600s`, Negative `30s`) và API GW Cache `300s`.

### 2.2 Kiểm thử tải cực đại 10.000 CCU (`spike10k`) & Đối chiếu Measured Ceiling
Chi tiết toàn bộ bảng số liệu và bằng chứng xem tại [`docs/reports/week-4/capacity-report.md`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/docs/reports/week-4/capacity-report.md) (commit [`b75e8dc7`](https://github.com/ductuongne/aws-exam-result-lookup/commit/b75e8dc7)):

- **Cấu hình thực thi ([`a872c671`](https://github.com/ductuongne/aws-exam-result-lookup/commit/a872c671), [`ba2287a9`](https://github.com/ductuongne/aws-exam-result-lookup/commit/ba2287a9)):** Chạy `SCENARIO=spike10k` từ EC2 Load Generator `t3.large` (`us-east-1`, `ulimit -n 65535`), warm-up `20.000` Hot Keys trong `270s` (`80 req/s`), sau đó tăng tải 4 bậc `1.000 → 2.500 → 5.000 → 10.000 CCU` (ramp `30s`, giữ tải `150s`, think time `5–10s`); DynamoDB `50 RCU / 50 WCU`, API GW Cache `0,5 GB` (`TTL = 300s`), `ReservedConcurrentExecutions = 10`. Tổng cộng **448.335 iterations** hoàn tất (`0` bị ngắt), **369.140 requests** trong các pha giữ tải.

| CCU | Requests | Avg RPS | p50 | p95 | p99 | Lỗi `500_502` | Lỗi `429` / `503` | Tỷ lệ thành công |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1.000 | 19.952 | 133,0 | 6,9 ms | 41,4 ms | 59,2 ms | 0 | 0 | **100,00%** |
| 2.500 | 49.805 | 332,0 | 7,1 ms | 40,7 ms | 55,9 ms | 7 | 0 | **99,99%** |
| 5.000 | 99.800 | 665,3 | 6,5 ms | 42,9 ms | 65,7 ms | 58 | 0 | **99,94%** |
| **10.000** | **199.583** | **1.330,6** | **6,7 ms** | **44,1 ms** | **88,3 ms** | **1.346** | **0** | **99,33%** |

*Phân tách tại đỉnh `10.000 CCU`:* nhóm `hot` (`80%`, `159.908` req) đạt **`1.066,1 RPS`**, **`p50 = 6,5 ms`**, **`99,70%`** thành công; nhóm `cold` (`20%`, `39.675` req) đạt **`264,5 RPS`**, **`p50 = 26,7 ms`**, **`97,80%`** thành công.

- **Đối chiếu Trần chịu tải thực đo (Measured Ceiling) khớp Định cỡ Tuần 3:**

| Chỉ số | Dự báo định cỡ (Tuần 3 — Mục 3.2) | Thực đo `spike10k` (`10.000 CCU`) | Kết luận đối chiếu |
| :--- | :--- | :--- | :--- |
| **Throughput đỉnh** | Cơ sở `1.000 RPS` / Cao điểm `2.500 RPS` | **`1.330,6 RPS`** (`79,9K req/phút`) | Vượt mức Cơ sở `1.000 RPS` (`99,33%` thành công, `p50 = 6,7 ms`, `p99 = 88,3 ms`) |
| **Hấp thụ API GW Cache** | `73% – 89,2%` | **`~85,4%`** (`68,23K / 79,9K`) | Khớp vùng dự báo khi đã warm-up `20%` hot keys |
| **Trần Lambda (`10` concurrent)** | `274 – 345 RPS` | **`~241 RPS` TB** (`cold = 264,5 RPS`) | **Measured Ceiling khớp lý thuyết:** burst vượt `~274 RPS` gây `Throttles` (`0,67%` `502`) & kích hoạt `Api5XXSpikeAlarm` SNS ([`sns-email-spike10k.png`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/evidence/week-4/sns-email-spike10k.png)) |
| **DynamoDB RCU đỉnh** | `50 – 115 RCU` | **`~110 RCU/s`** (`6,58K/phút`, `0` throttle) | Nằm đúng dải đã định cỡ |
| **ElastiCache Redis CPU** | Nhẹ trên `cache.t3.micro` | **`4,73%`** | Còn dư >95% headroom |

### 2.3 Phân tích Tối ưu Chi phí 24 giờ, Chi phí Thực tế Learner Lab & Dọn dẹp Tài nguyên
Chi tiết bảng tính đơn giá `us-east-1` và đối chiếu AWS Pricing Calculator ([`estimate-calculator.png`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/evidence/week-4/estimate-calculator.png)) xem tại [`docs/reports/week-4/cost-optimization.md`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/docs/reports/week-4/cost-optimization.md) (commit [`5bf4271f`](https://github.com/ductuongne/aws-exam-result-lookup/commit/5bf4271f)):

| Kịch bản 24h (`100.000` thí sinh) | Tổng request | Phương án A (giữ cấu hình cao điểm) | Phương án B (hạ 3 giai đoạn: tắt API GW Cache & giảm `50 → 5 RCU` từ giờ 8) | Tiết kiệm |
| :--- | ---: | ---: | ---: | ---: |
| **Thực tế** (`100.000` thí sinh × ~3 lượt) | `300.000` | **`$2,35`** | **`$1,94`** | **`$0,41` (`17,3%`)** |
| **Stress** (giữ đỉnh `1.330 RPS` 2h đầu) | `16.848.000` | `$61,07` | `$60,94` | `$0,14` (`0,2%`) |

- **Chi phí thực tế toàn đợt trên AWS Learner Lab** (Cost Explorer, tài khoản `455051508685`, kỳ `07/12/2026 – 01/01/2027`):
  - Tổng chi phí sử dụng (**Usage**) ghi nhận **`$7,82`** (chủ yếu từ API Gateway `$5,4826` do giữ Cache `0,5 GB` bật liên tục nhiều ngày phục vụ đo kiểm, ElastiCache `$0,8670`, EC2 Load Generator `$0,8358` + EC2-Other `$0,3295`, CloudWatch `$0,2568`, VPC `$0,0504` và các dịch vụ phụ `≈ $0,0011`).
  - Toàn bộ **`$7,82`** được bù bằng credit của Learner Lab nên **chi phí thực trả là `$0,00`**.
- **Dọn dẹp tài nguyên sau demo:** Thực hiện `sam delete --stack-name exam-lookup` (xóa API Gateway, Lambda, DynamoDB, ElastiCache, CloudWatch, SNS), xóa S3 bucket static website (`aws s3 rb "s3://exam-lookup-ui-thinh-tuong-2026" --force`) và terminate EC2 Load Generator để tránh phát sinh chi phí ngoài ý muốn.

---

## 3. Tổng hợp đáp ứng yêu cầu Đợt 2 (Tuần 1 – Tuần 4)

| Yêu cầu đề tài Đợt 2 | Nội dung đã thực hiện | Bằng chứng chính |
| :--- | :--- | :--- |
| Dữ liệu mô phỏng `100.000` thí sinh (DynamoDB) | Đã nạp đủ `100.000` bản ghi vào bảng `ExamResults`, kết nối qua Gateway VPC Endpoint | `data/`, `evidence/week-1/`, `evidence/week-2/` |
| Lambda `ReservedConcurrentExecutions ≤ 10` + API GW Cache/Throttling + ElastiCache | Đã cấu hình giới hạn `10` concurrent, API GW Cache `0,5 GB` (`TTL 300s`) và Redis `cache.t3.micro` (`TTL 600s` / `Stale 3600s`) | [`iac/template.yaml`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/iac/template.yaml), [`flow.md`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/architecture/flow.md) |
| Kiểm thử tải `10.000 CCU` + Capacity Report & Measured Ceiling | Đã chạy kịch bản `spike10k` (`1.330,6 RPS`, `p50 = 6,7 ms`, `p95 = 44,1 ms`, `p99 = 88,3 ms`, `99,33%` thành công) và đối chiếu khớp định cỡ Tuần 3 | [`capacity-report.md` (W4)](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/docs/reports/week-4/capacity-report.md), [`k6_report_spike10k.csv`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/tests/loadtest-results/k6_report_spike10k.csv) |
| Monitoring & Alerting (CloudWatch Dashboard + 4 Alarms + SNS) | Đã thiết lập Dashboard `p50/p95/p99` và 4 Alarms (`Api4XXSpikeAlarm`, `Api5XXSpikeAlarm`, `LambdaThrottleAlarm`, `DynamoDBThrottleAlarm`) gửi email thật qua SNS | [`cw-alarms-list.png`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/evidence/week-3/cw-alarms-list.png), [`sns-email-spike10k.png`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/evidence/week-4/sns-email-spike10k.png) |
| Fault Resilience (nghẽn DynamoDB `2 RCU` & Blast Radius) | Đã mô phỏng nghẽn `2 RCU` (nhóm `hot` giữ `99,16%` `200 OK` nhờ Stale Fallback; nhóm `miss` cô lập `95,6%` `503`) | [`capacity-report.md` (W3)](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/docs/reports/week-3/capacity-report.md), [`k6_report_chaos.csv`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/tests/loadtest-results/k6_report_chaos.csv) |
| IaC AWS SAM + Phân tích chi phí 24h + Giao diện S3 UI + Video Demo (`≤ 10 phút`) | Đã triển khai IaC SAM + UI trên S3 Static Website; ước tính 24h `$1,94–$2,35` (thực tế cả đợt `$7,82` đã bù credit); quay video demo `youtu.be/gNSlgotEmwY` | [`cost-optimization.md`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/docs/reports/week-4/cost-optimization.md), [`src/frontend/`](https://github.com/ductuongne/aws-exam-result-lookup/tree/main/src/frontend), [Video demo](https://youtu.be/gNSlgotEmwY) |

---

## 4. Khai báo công cụ AI

**Phần kê khai công cụ AI chi tiết nằm ở phần `AI HỖ TRỢ` trên website nộp bài.**

| Thành viên | Công cụ AI sử dụng | Hạng mục hỗ trợ | Cách tự kiểm chứng & hoàn thiện |
| :--- | :--- | :--- | :--- |
| **Nguyễn Phước Thịnh**<br>*(MSSV: `24110339`)* | **Gemini / ChatGPT** | Giải thích lý thuyết thiết lập EC2 Load Generator, hướng dẫn lệnh SSH kết nối instance, cấu hình `ulimit -n` và cài đặt `k6`. | Tự khởi tạo EC2 `t3.large` (`us-east-1`), tự SSH và chạy trực tiếp kịch bản `spike10k`, đối chiếu từng chỉ số trong `k6_report_spike10k.csv` và `k6_10k.log` với biểu đồ CloudWatch (`cw-loadtest-spike10k.png`) và email SNS (`sns-email-spike10k.png`). |
| **Nông Đức Tường**<br>*(MSSV: `24110376`)* | **Gemini 4 Helium** | Gợi ý cấu trúc giao diện `src/frontend/` và khung bảng tính chi phí 24 giờ. | Tự triển khai giao diện lên S3 Static Website (`us-east-1`), kiểm thử CORS thực tế và đối chiếu toàn bộ số liệu chi phí với AWS Pricing Calculator, Cost Explorer (`$7,82`) và video demo. |

---

## 5. Nhật ký thay đổi báo cáo (Commit Tracking)

- Khôi phục mục `Kế hoạch Tuần 4` trong báo cáo Tuần 3: [`4b0d916e`](https://github.com/ductuongne/aws-exam-result-lookup/commit/4b0d916e).
- Cập nhật `capacity-report.md` Tuần 4 (Measured Ceiling `10.000 CCU`): [`b75e8dc7`](https://github.com/ductuongne/aws-exam-result-lookup/commit/b75e8dc7) (PR #22 [`a0487c93`](https://github.com/ductuongne/aws-exam-result-lookup/commit/a0487c93)).
- Cập nhật sơ đồ kiến trúc & luồng xử lý (`TTL 600s`): [`ee288a29`](https://github.com/ductuongne/aws-exam-result-lookup/commit/ee288a29), [`087a363e`](https://github.com/ductuongne/aws-exam-result-lookup/commit/087a363e) (PR #23 [`ba8b3f30`](https://github.com/ductuongne/aws-exam-result-lookup/commit/ba8b3f30)).
- Bổ sung báo cáo tối ưu chi phí 24h & `worklog-tuong.md`: [`5bf4271f`](https://github.com/ductuongne/aws-exam-result-lookup/commit/5bf4271f), [`8619883d`](https://github.com/ductuongne/aws-exam-result-lookup/commit/8619883d) (PR #24 [`0102bd62`](https://github.com/ductuongne/aws-exam-result-lookup/commit/0102bd62)).
- Khởi tạo `worklog-thinh.md` và `CLCO332779_01UTExMC_BaoCaoTuan4_Thinh_Tuong.md` trên nhánh `docs/week4-worklog-thinh` (PR gộp vào `main`).
