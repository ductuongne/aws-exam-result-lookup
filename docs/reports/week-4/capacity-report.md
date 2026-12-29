# Capacity Report Tuần 4 — Kiểm thử tải cực đại (Spike 10.000 CCU)

- **Mục tiêu:** Xác lập trần chịu tải thực đo (**Measured Ceiling**) ở quy mô **10.000 CCU** dưới ràng buộc cứng **`ReservedConcurrentExecutions = 10`** và đối chiếu trực tiếp với mô hình định cỡ tại [Capacity Report Tuần 3](../week-3/capacity-report.md).
- **Nguồn số liệu:** [`k6_report_spike10k.csv`](../../../tests/loadtest-results/k6_report_spike10k.csv), [`k6_10k.log`](../../../tests/loadtest-results/k6_10k.log) và ảnh bằng chứng trong [`evidence/week-4/`](../../../evidence/week-4/).

> **Tổng hợp kết quả đạt được:**
> - **Kiểm thử tải cực đại (`spike10k` — 10.000 CCU):** Đạt **1.330,6 RPS** tại **10.000 CCU** với **`p50 = 6,7 ms`**, **`p95 = 44,1 ms`**, **`p99 = 88,3 ms`**, tỷ lệ thành công **`99,33%`** (`0,67%` lỗi `500_502` khi nhánh `cold` đạt `264,5 RPS` chạm trần `10` Lambda concurrent), xác lập **Measured Ceiling ~1.330 RPS** cho cấu hình hiện tại.

---

## 1. Kịch bản Spike 10.000 CCU (`spike10k` — Tuần 4)
- **Script & dữ liệu:** `SCENARIO=spike10k` trong [`spike_test.js`](../../../tests/load-test/spike_test.js), [`k6_report_spike10k.csv`](../../../tests/loadtest-results/k6_report_spike10k.csv) & [`k6_10k.log`](../../../tests/loadtest-results/k6_10k.log) (commit [`ba2287a`](https://github.com/ductuongne/aws-exam-result-lookup/commit/ba2287a)).
- **Bằng chứng:** [`ec2-loadgen-t3large.png`](../../../evidence/week-4/ec2-loadgen-t3large.png) (commit [`a872c67`](https://github.com/ductuongne/aws-exam-result-lookup/commit/a872c67)); [`k6-loadtest-spike10k.png`](../../../evidence/week-4/k6-loadtest-spike10k.png), [`cw-loadtest-spike10k.png`](../../../evidence/week-4/cw-loadtest-spike10k.png), [`sns-email-spike10k.png`](../../../evidence/week-4/sns-email-spike10k.png) (commit [`1b7d2dd`](https://github.com/ductuongne/aws-exam-result-lookup/commit/1b7d2dd)).

### Cấu hình chạy
- Khởi chạy từ EC2 Load Generator `t3.large` (`us-east-1`, `ulimit -n 65535`), làm nóng `20.000` Hot Keys trong `270 s` (`80 req/s`), sau đó tăng tải theo 4 bậc **`1.000 → 2.500 → 5.000 → 10.000 CCU`** (mỗi bậc ramp `30 s`, giữ tải `150 s`, think time `5–10 s`); DynamoDB đặt `50 RCU / 50 WCU`, bật API GW Cache (`0,5 GB`, `TTL = 300 s`), `ReservedConcurrentExecutions = 10`.

### Kết quả định lượng
Tổng cộng **448.335 iterations** hoàn tất (`0` bị ngắt); các pha giữ tải xử lý **369.140 requests**:

| CCU | Requests | Avg RPS | p50 | p95 | p99 | Lỗi `500_502` | Lỗi `429` / `503` | Tỷ lệ thành công |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1.000 | 19.952 | 133,0 | 6,9 ms | 41,4 ms | 59,2 ms | 0 | 0 | **100,00%** |
| 2.500 | 49.805 | 332,0 | 7,1 ms | 40,7 ms | 55,9 ms | 7 | 0 | **99,99%** |
| 5.000 | 99.800 | 665,3 | 6,5 ms | 42,9 ms | 65,7 ms | 58 | 0 | **99,94%** |
| **10.000** | **199.583** | **1.330,6** | **6,7 ms** | **44,1 ms** | **88,3 ms** | **1.346** | **0** | **99,33%** |

Chi tiết theo nhóm truy cập tại đỉnh **10.000 CCU**:

| Nhóm | Requests | Avg RPS | p50 | p95 | p99 | Lỗi `500_502` | Tỷ lệ thành công |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `hot` (80% tải) | 159.908 | 1.066,1 | 6,5 ms | 37,1 ms | 83,1 ms | 473 | **99,70%** |
| `cold` (20% tải) | 39.675 | 264,5 | 26,7 ms | 52,6 ms | 106,3 ms | 873 | **97,80%** |

### Kết quả đạt được & Xác lập Measured Ceiling
- **API GW Cache hấp thụ ~85% tải ở đỉnh 10.000 CCU:** Trên [`cw-loadtest-spike10k.png`](../../../evidence/week-4/cw-loadtest-spike10k.png) (`21:27 – 21:44 UTC+7`), API Gateway đạt đỉnh **`79,9K requests/phút` (`~1.331 RPS`)**, trong đó `API GW Cache Hit` đạt **`68,23K/phút` (`~85,4%`)**, giảm lưu lượng xuống Lambda còn tối đa **`14,47K invocations/phút` (`~241 RPS` trung bình)**.
- **Trần chịu tải đo được (Measured Ceiling):** Hệ thống vận hành gần như không lỗi (`≥ 99,94%` thành công) tới **`5.000 CCU` (`665,3 RPS`)**, và chạm **ngưỡng trần thực tế ở `10.000 CCU` (`1.330,6 RPS`)** với `99,33%` thành công. Tại bậc `10.000 CCU`, riêng nhánh `cold` đạt **`264,5 RPS`** — tiệm cận giới hạn **`274 – 345 RPS`** của `ReservedConcurrentExecutions = 10`, khiến các nhịp burst tức thời làm Lambda xuất hiện gợn `Throttles` lúc `21:41 – 21:42 UTC+7`, phát sinh `1.346` lỗi `500_502` (`0,67%`) và kích hoạt thành công `Api5XXSpikeAlarm` gửi email cảnh báo qua SNS ([`sns-email-spike10k.png`](../../../evidence/week-4/sns-email-spike10k.png)).
- **Tài nguyên tính toán & CSDL:** CPU ElastiCache `cache.t3.micro` đạt đỉnh chỉ **`4,73%`**; DynamoDB tiêu thụ tối đa **`6,58K RCU/phút` (`~110 RCU/giây`)** với `0` ReadThrottleEvents.

---

## 2. Đối chiếu Trần chịu tải thực đo (Measured Ceiling) với Định cỡ Tuần 3
Số liệu đo thực tế từ `spike10k` (`10.000 CCU`) khớp trực tiếp với mô hình định cỡ tại [Mục 3.2 — Capacity Report Tuần 3](../week-3/capacity-report.md#32-bảng-định-cỡ-tài-nguyên-chuẩn-tuân-thủ-reservedconcurrentexecutions--10):

| Chỉ số | Dự báo theo định cỡ (Tuần 3 — Mục 3.2) | Thực đo tại `spike10k` (`10.000 CCU`) | Kết luận đối chiếu |
| :--- | :--- | :--- | :--- |
| **Throughput đỉnh** | Cơ sở `1.000 RPS` / Cao điểm `2.500 RPS` | **`1.330,6 RPS`** (`79,9K req/phút`) | Vượt mức Cơ sở `1.000 RPS` với `99,33%` thành công, `p50 = 6,7 ms`, `p99 = 88,3 ms` |
| **Tỷ lệ hấp thụ API GW Cache** | `73% – 89,2%` | **`~85,4%`** (`68,23K / 79,9K`) | Khớp vùng dự báo khi đã warm-up `20%` hot keys |
| **Trần Lambda (`10` concurrent)** | `274 – 345 RPS` | **`~241 RPS` TB** (`cold = 264,5 RPS`), bắt đầu throttle khi burst | **Measured Ceiling khớp lý thuyết:** khi nhánh miss (`264,5 RPS`) + hot miss vượt `~274 RPS` sẽ xuất hiện `502` (`0,67%`) |
| **DynamoDB RCU đỉnh** | `50 – 115 RCU` (khi bật cache biên) | **`~110 RCU/s`** (`6,58K/phút`, `0` throttle) | Nằm đúng trong dải `50 – 115 RCU` đã định cỡ |
| **ElastiCache Redis CPU** | Nhẹ trên `cache.t3.micro` | **`4,73%`** | Còn dư >95% headroom |

> **Khuyến nghị chốt trần:** Với ràng buộc cứng `ReservedConcurrentExecutions = 10` và think time `5–10 s`, hệ thống đáp ứng tốt **10.000 CCU (`1.330,6 RPS`, `99,33%` thành công)**. Để hấp thụ an toàn đỉnh Flash Crowd **`2.500 RPS`** mà không để rớt `502`, cần giữ nguyên chiến lược pre-warm trước giờ G và đặt ngưỡng **API Gateway Throttling** (`1.200 – 1.500 RPS`) để chủ động trả `429` tại biên thay vì để burst dồn xuống Lambda.
