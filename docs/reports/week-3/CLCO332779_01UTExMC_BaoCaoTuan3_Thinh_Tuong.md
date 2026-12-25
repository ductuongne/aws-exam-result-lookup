# Nhật ký công việc - Tuần 3: Giám sát CloudWatch/SNS, Kiểm thử tải k6, Blast Radius & Capacity Report

- **Thời gian:** Từ ngày `19/12/2026` đến ngày `25/12/2026`
- **Mục tiêu tuần:** Hoàn thiện tầng giám sát & cảnh báo tự động (`CloudWatch Dashboard p50/p95/p99`, 4 Alarms, `SNS AlertTopic`); đồng bộ triển khai AWS SAM IaC; thực hiện kiểm thử tải k6 (`zipf`, `uniform`, `negative`, `chaos` Blast Radius); lập **Capacity Report** ước tính peak RPS cho 100.000 thí sinh & định cỡ WCU/RCU, API GW Cache, ElastiCache; và sửa nhãn giờ UTC trong báo cáo Tuần 2.
- **Trạng thái:** Hoàn thành

---

## 1. Phân công công việc

### Nguyễn Phước Thịnh (MSSV: 24110339)

| STT | Công việc đã thực hiện | Bằng chứng | Thời lượng |
| :---: | :--- | :--- | :---: |
| 1 | Tiếp nhận nhận xét GVHD sau khi duyệt Tuần 2 (`19/12`); rà soát `iac/template.yaml`, nghiên cứu cấu hình tách 2 `AWS::SNS::Subscription` cho `AlertTopic` và bổ sung chỉ số `p50/p95/p99` cho `ExamLookupDashboard` | Nhánh `feat/week3-monitoring-sns` — [`iac/template.yaml`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/iac/template.yaml) | `2 giờ` |
| 2 | Cập nhật `iac/template.yaml` & `parameters/*.json`, dọn tài nguyên tạo tay Tuần 2 (giữ nguyên bảng `ExamResults` 100.000 dòng), cài AWS CLI v2 / SAM CLI / Python 3.13, chạy `sam validate`/`sam build`/`sam deploy` (`CreateDynamoTable=false`), xác nhận email SNS `Confirmed` và merge PR #12 | Commit [`7c317697`](https://github.com/ductuongne/aws-exam-result-lookup/commit/7c317697), [`5b259f88`](https://github.com/ductuongne/aws-exam-result-lookup/commit/5b259f88) — [`iac/template.yaml`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/iac/template.yaml), [`sns-confirmed.png`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/evidence/week-3/sns-confirmed.png), [`sns-email-notification.png`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/evidence/week-3/sns-email-notification.png), [`sns-confirm-button.png`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/evidence/week-3/sns-confirm-button.png), [`sns-subscription-confirmed-page.png`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/evidence/week-3/sns-subscription-confirmed-page.png) | `3 giờ` |
| 3 | Phối hợp cùng Nông Đức Tường kiểm tra kịch bản `tests/load-test/spike_test.js` (`zipf`, `uniform`, `negative`, `chaos`), rà soát số liệu `tests/loadtest-results/*.csv` và ảnh `ExamLookupDashboard` sau PR #13, #14 | Commit [`94fcd353`](https://github.com/ductuongne/aws-exam-result-lookup/commit/94fcd353), [`4daf270f`](https://github.com/ductuongne/aws-exam-result-lookup/commit/4daf270f) — [`tests/load-test/spike_test.js`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/tests/load-test/spike_test.js), [`tests/loadtest-results/`](https://github.com/ductuongne/aws-exam-result-lookup/tree/main/tests/loadtest-results) | `1 giờ 30 phút` |
| 4 | Đồng bộ stack `exam-lookup` (`CACHE_TTL = 600s`), chụp 4 CloudWatch Alarms; phối hợp Tường rà soát, bổ sung số liệu CSV, link `../../../` và hoàn thiện `capacity-report.md` cùng `worklog-thinh.md` | Commit [`8fb5296a`](https://github.com/ductuongne/aws-exam-result-lookup/commit/8fb5296a), [`542a1ceb`](https://github.com/ductuongne/aws-exam-result-lookup/commit/542a1ceb), [`f8cfd009`](https://github.com/ductuongne/aws-exam-result-lookup/commit/f8cfd009) — [`cw-alarms-list.png`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/evidence/week-3/cw-alarms-list.png), [`docs/reports/week-3/capacity-report.md`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/docs/reports/week-3/capacity-report.md), [`docs/worklog/week-3/worklog-thinh.md`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/docs/worklog/week-3/worklog-thinh.md) | `2 giờ 30 phút` |

*Tổng thời lượng tuần 3: `9 giờ`*

### Nông Đức Tường (MSSV: 24110376)

| STT | Công việc đã thực hiện | Bằng chứng | Thời lượng |
| :---: | :--- | :--- | :---: |
| 1 | Sửa nhãn giờ UTC sang UTC+7 trong báo cáo đo Tuần 2 | Commit [`1edd6ba7`](https://github.com/ductuongne/aws-exam-result-lookup/commit/1edd6ba7) — [`CLCO332779_01UTExMC_BaoCaoTuan2_Thinh_Tuong.md`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/docs/reports/week-2/CLCO332779_01UTExMC_BaoCaoTuan2_Thinh_Tuong.md) | `30 phút` |
| 2 | Đối chiếu dashboard CloudWatch/SNS do Thịnh cấu hình để chuẩn bị chỉ số cần đo khi chạy tải | — | `30 phút` |
| 3 | Viết script k6 cho các kịch bản Zipf, Uniform, Negative, Chaos; xuất p50/p95/p99, RPS, tỷ lệ lỗi | Commit [`94fcd353`](https://github.com/ductuongne/aws-exam-result-lookup/commit/94fcd353) — [`tests/load-test/spike_test.js`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/tests/load-test/spike_test.js) | `2 giờ` |
| 4 | Chạy 4 kịch bản, lưu ảnh k6 và CloudWatch (`zipf`, `uniform`, `negative`, `chaos`) | Commit [`7ffcf80f`](https://github.com/ductuongne/aws-exam-result-lookup/commit/7ffcf80f), [`c982234d`](https://github.com/ductuongne/aws-exam-result-lookup/commit/c982234d), [`ccc4436f`](https://github.com/ductuongne/aws-exam-result-lookup/commit/ccc4436f), [`7b49e4b2`](https://github.com/ductuongne/aws-exam-result-lookup/commit/7b49e4b2), [`94459b36`](https://github.com/ductuongne/aws-exam-result-lookup/commit/94459b36), [`1bac475f`](https://github.com/ductuongne/aws-exam-result-lookup/commit/1bac475f) — [`tests/loadtest-results/`](https://github.com/ductuongne/aws-exam-result-lookup/tree/main/tests/loadtest-results), [`k6-loadtest-zipf.png`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/evidence/week-3/k6-loadtest-zipf.png), [`cw-loadtest-zipf.png`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/evidence/week-3/cw-loadtest-zipf.png), [`cw-loadtest-chaos.png`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/evidence/week-3/cw-loadtest-chaos.png), [`sns-email-chaos.png`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/evidence/week-3/sns-email-chaos.png), [`sns-email-negative.png`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/evidence/week-3/sns-email-negative.png) | `2 giờ` |
| 5 | Phối hợp với Thịnh phân tích số liệu k6 và CloudWatch sau đó viết phân tích và báo cáo trong `capacity-report.md` | Commit [`542a1ceb`](https://github.com/ductuongne/aws-exam-result-lookup/commit/542a1ceb) — [`docs/reports/week-3/capacity-report.md`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/docs/reports/week-3/capacity-report.md) | `3 giờ` |
| 6 | Hoàn thiện `worklog` cá nhân Tuần 3 | Commit [`c82a5202`](https://github.com/ductuongne/aws-exam-result-lookup/commit/c82a5202) — [`docs/worklog/week-3/worklog-tuong.md`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/docs/worklog/week-3/worklog-tuong.md) | `1 giờ` |

*Tổng thời lượng tuần 3: `9 giờ`*

---

## 2. Kết quả kỹ thuật đạt được

### 2.1 Hạ tầng Giám sát, Cảnh báo & Đồng bộ IaC
- Nâng cấp [`iac/template.yaml`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/iac/template.yaml): bổ sung 2 `AWS::SNS::Subscription` email cho cả 2 thành viên vào `AlertTopic`, cập nhật `ExamLookupDashboard` thành 6 biểu đồ hiển thị đầy đủ **`p50 / p95 / p99`** (API Gateway Latency & Lambda Duration) và **Cache Hit / Miss** (API Gateway & ElastiCache Redis).
- Xác nhận hoạt động thực tế của **4 CloudWatch Alarms** chu kỳ 1 phút (`Api4XXSpikeAlarm`, `Api5XXSpikeAlarm`, `LambdaThrottleAlarm`, `DynamoDBThrottleAlarm`): kích hoạt thành công email cảnh báo thật qua SNS khi chạy kịch bản `negative` ([`sns-email-negative.png`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/evidence/week-3/sns-email-negative.png)) và `chaos` ([`sns-email-chaos.png`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/evidence/week-3/sns-email-chaos.png)).

### 2.2 Tóm tắt Capacity Report & Blast Radius
Chi tiết toàn bộ số liệu, công thức và bằng chứng xem tại [`docs/reports/week-3/capacity-report.md`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/docs/reports/week-3/capacity-report.md):

| Kịch bản kiểm thử | Quy mô tải | Kết quả nổi bật | Ý nghĩa định cỡ |
| :--- | :--- | :--- | :--- |
| **Zipf 80/20** ([`k6_report_zipf.csv`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/tests/loadtest-results/k6_report_zipf.csv)) | `500 → 1.000 → 2.500 → 5.000 CCU` (`179.543` req) | Tại `5.000 CCU`: **`665,3 RPS`**, **`p50 = 6,4 ms`**, **`p95 = 41,4 ms`**, **`p99 = 58,9 ms`**, thành công **`99,95%`** | API GW Cache hấp thụ **`~73%`** tải biên (`10.87K` Lambda vs `39.97K` API GW/phút), Redis CPU max `4,26%` |
| **Uniform 100% Miss** ([`k6_report_uniform.csv`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/tests/loadtest-results/k6_report_uniform.csv)) | `50 → 100 → 200 → 400 CCU` | **`0,00%` lỗi**, **`p50 = 35,2 – 37,1 ms`** (khớp mức miss `36,8 ms` Tuần 2) | Xác lập năng lực thuần của `10` Lambda concurrent: **`~274 RPS`** (miss DB) – **`~345 RPS`** (hit Redis) |
| **Negative** ([`k6_report_negative.csv`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/tests/loadtest-results/k6_report_negative.csv)) | `500 → 1.000 CCU` | **`0` lỗi `5xx`**, chặn `758` req `400` tại validator & `2.852` req `404` tại Negative Cache (`p50 = 6,7 – 7,0 ms`) | Truy vấn rác không gây tải lên DynamoDB; kích hoạt `Api4XXSpikeAlarm` đúng ngưỡng |
| **Chaos (`2 RCU`)** ([`k6_report_chaos.csv`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/tests/loadtest-results/k6_report_chaos.csv)) | `500 CCU` trong `600s` (`39.759` req) | Nhóm `hot` đạt **`99,16%` `200 OK`** (`0,84%` lỗi, `72,9%` qua `200_stale`); nhóm `miss` cô lập **`95,6%`** lỗi `503` | Look-aside + Stale Fallback (`3600s`) bảo vệ vùng nóng; `fail-fast` giữ Lambda `9/10` (`0` Throttles) |

- **Ước tính Peak RPS & Định cỡ cho `100.000` thí sinh** (giả định TB `3` lượt/thí sinh, `80%` dồn vào `10 phút đầu`, hệ số đỉnh $\times 2,5$):
  - **Cơ sở (`1.000 RPS`) & Cao điểm (`2.500 RPS`):** Giữ cứng **`ReservedConcurrentExecutions = 10`** theo ràng buộc đề tài; bật **API GW Stage Cache (`0,5 GB`, `TTL 300s`) + Pre-warm** (hấp thụ `73% – 90%` tải biên) + **Throttling `429`**; dùng **`cache.t3.micro`** (`CACHE_TTL = 600s`, `STALE_TTL = 3600s`); cấu hình DynamoDB **`50 – 115 RCU`** (khi bật cache biên) và **`5 WCU`** sau khi nạp dữ liệu.

---

## 3. Kế hoạch Tuần 4 (`26/12/2026` – `01/01/2027`)

1. **Kiểm thử tải cực đại `10.000 CCU` (`spike10k`):**
   - Chạy kịch bản `SCENARIO=spike10k` (`1.000 → 2.500 → 5.000 → 10.000 CCU`) trong `tests/load-test/spike_test.js` từ EC2 load generator.
   - Ghi nhận **`p50 / p95 / p99` latency**, **error rate** và xác định trần chịu tải đo được (**measured ceiling**) cho Capacity Report cuối kỳ.
2. **Phân tích tối ưu chi phí cửa sổ 24 giờ sau công bố điểm:**
   - Lập bảng mô hình hóa & so sánh chi phí 24h theo các mức kích thước API Gateway Cache (`0.5 GB` vs `1.6 GB`), DynamoDB (`Provisioned + Auto Scaling` vs `On-Demand`) và ElastiCache `cache.t3.micro`.
3. **Dọn dẹp tài nguyên & Chốt chi phí Learner Lab:**
   - Chạy `sam delete` / xóa các tài nguyên tính phí theo giờ sau khi hoàn tất đo kiểm, chụp ảnh xác nhận cleanup và ghi nhận tổng chi phí cuối đợt (`Final cost`).
4. **Hoàn thiện Báo cáo tổng kết & Video Demo:**
   - Chốt sơ đồ kiến trúc hoàn chỉnh, tổng hợp báo cáo cuối kỳ (kèm worklog & AI declaration Tuần 4) và quay **video demo hệ thống ($\le 10$ phút)** chuẩn bị cho buổi phản biện (`04/01/2027`).

---

## 4. Khai báo công cụ AI

**Phần kê khai công cụ AI chi tiết nằm ở phần `AI HỖ TRỢ` trên website nộp bài.**

| Thành viên | Công cụ AI sử dụng | Hạng mục hỗ trợ | Cách tự kiểm chứng & hoàn thiện |
| :--- | :--- | :--- | :--- |
| **Nguyễn Phước Thịnh**<br>*(MSSV: `24110339`)* | **Gemini / ChatGPT** | Gợi ý cú pháp cập nhật `AlertTopic`, 2 `AWS::SNS::Subscription` và widget `p50/p95/p99` trong [`iac/template.yaml`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/iac/template.yaml). | Tự chạy `sam validate`, `sam build`, `sam deploy` trên tài khoản AWS, kiểm tra trực tiếp từng con số trên `tests/loadtest-results/*.csv` và chụp ảnh bằng chứng thực tế. |
| **Nông Đức Tường**<br>*(MSSV: `24110376`)* | **Gemini 4 Hydrogen** | Hỗ trợ cấu trúc script k6 ([`tests/load-test/spike_test.js`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/tests/load-test/spike_test.js)) cho các kịch bản tải và khung trình bày nhật ký công việc Tuần 3. | Tự kiểm tra lại các kịch bản kiểm thử, chạy k6 thực tế đối chiếu với ảnh CloudWatch, phân tích số liệu viết [`capacity-report.md`](https://github.com/ductuongne/aws-exam-result-lookup/blob/main/docs/reports/week-3/capacity-report.md) và kiểm tra hash commit bằng `git log`. |
