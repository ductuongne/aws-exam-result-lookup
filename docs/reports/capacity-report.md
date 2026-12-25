# Capacity Report & Blast Radius

- **Mục tiêu:** Đánh giá năng lực chịu tải thực nghiệm, kiểm chứng bán kính ảnh hưởng (Blast Radius) và định cỡ tài nguyên cho quy mô **100.000 thí sinh** dưới ràng buộc cứng **`ReservedConcurrentExecutions = 10`**.
- **Nguồn số liệu:** [`tests/loadtest-results/*.csv`](../../../tests/loadtest-results/), ảnh CloudWatch trong [`evidence/week-3/`](../../../evidence/week-3/), số đo Tuần 2 (`23,6 ms` / `36,8 ms`).

> **Tổng hợp kết quả đạt được:**
> - **Hiệu năng tải cao (Zipf 80/20):** Đạt **665,3 RPS** tại **5.000 CCU** với độ trễ trung vị **`p50 = 6,4 ms`**, **`p99 = 58,9 ms`**, tỷ lệ thành công **`99,95%`**; API Gateway Cache hấp thụ **`~73%`** tổng lưu lượng trước khi tới Lambda.
> - **Năng lực đường đọc thuần (Uniform 100% Miss):** Duy trì **`0,00%` lỗi** xuyên suốt `50 → 400 CCU` với độ trễ **`p50 = 35,2 – 37,1 ms`**, xác lập năng lực xử lý thuần của `10` tiến trình Lambda ở mức **`~274 RPS`** (đọc DynamoDB) đến **`~345 RPS`** (hit Redis).
> - **Chống truy vấn ảo & Cảnh báo tự động (Negative):** Chặn đứng **100%** tải rác (`758` lượt `400` tại validator và `2.852` lượt `404` tại Negative Cache với `p50 = 6,7 – 7,0 ms`), **`0` lỗi `5xx`**, kích hoạt thành công `Api4XXSpikeAlarm` gửi email SNS.
> - **Khả năng chịu lỗi (Blast Radius — DynamoDB `2 RCU`):** Bảo vệ **`99,16%`** request nhóm `hot` trả về `200 OK` (tỷ lệ lỗi chỉ **`0,84%`**) nhờ Look-aside Cache kết hợp `Stale Fallback`, cô lập **`95,6%`** lỗi `503` vào nhánh Cache Miss chưa từng truy cập.
> - **Định cỡ mục tiêu 100.000 thí sinh (`1.000 – 2.500 RPS`):** Giữ cố định **`ReservedConcurrentExecutions = 10`**, kết hợp **API Gateway Cache (`0,5 GB`) + Pre-warming** (hấp thụ `73% – 90%` tải biên), **API Gateway Throttling (`429`)** và **DynamoDB `50 – 170 RCU`** (khi bật cache biên).

## Mục lục
1. Cấu hình hệ thống đã triển khai
2. Kết quả kiểm thử tải & Khả năng chịu lỗi
3. Ước tính Peak RPS & Định cỡ tài nguyên cho 100.000 thí sinh

---

## 1. Cấu hình hệ thống đã triển khai
Triển khai đồng bộ qua AWS SAM tại [`iac/template.yaml`](../../../iac/template.yaml) (commit [`7c317697`](https://github.com/ductuongne/aws-exam-result-lookup/commit/7c317697) & [`7ffcf80f`](https://github.com/ductuongne/aws-exam-result-lookup/commit/7ffcf80f)):

| Thành phần | Thông số cấu hình thực tế |
| :--- | :--- |
| **AWS Lambda** | 256 MB RAM, timeout `5 s`, **`ReservedConcurrentExecutions = 10`**, `dynamo_read_timeout = 2 s` (fail-fast) |
| **Amazon DynamoDB** | Bảng `ExamResults` (Provisioned); mặc định `5 RCU / 5 WCU` (`50 RCU` khi load test, `2 RCU` khi chaos test, `300 WCU` khi nạp 100.000 bản ghi) |
| **ElastiCache Redis** | Node `cache.t3.micro` (1 node, `0,5 GB` RAM); `CACHE_TTL = 600 s`, `STALE_TTL = 3600 s`, negative TTL `30 s` |
| **Amazon API Gateway (API GW)** | Regional REST API; Stage cache `0,5 GB` (`EnableApiCache = true`), TTL `300 s`; throttling `5.000 RPS` / burst `5.000` |
| **Giám sát & Cảnh báo** | CloudWatch Dashboard `ExamLookupDashboard` + 4 Alarms (`4XXError`, `5XXError`, `Lambda Throttles`, `DynamoDB ReadThrottleEvents`) kết nối SNS |

---

## 2. Kết quả kiểm thử tải & Khả năng chịu lỗi

### 2.1 Kịch bản Zipf 80/20 (Tăng tải theo bậc `500 → 5.000 CCU`)
- **Script & dữ liệu:** [`spike_test.js`](../../../tests/load-test/spike_test.js) (commit [`94fcd353`](https://github.com/ductuongne/aws-exam-result-lookup/commit/94fcd353)), [`k6_report_zipf.csv`](../../../tests/loadtest-results/k6_report_zipf.csv) (commit [`ccc4436f`](https://github.com/ductuongne/aws-exam-result-lookup/commit/ccc4436f)).
- **Bằng chứng:** [`k6-loadtest-zipf.png`](../../../evidence/week-3/k6-loadtest-zipf.png), [`cw-loadtest-zipf.png`](../../../evidence/week-3/cw-loadtest-zipf.png).

#### Cấu hình chạy
- Làm nóng `20.000` Hot Keys trong `250 s` (`80 req/s`), sau đó tăng tải theo 4 bậc `500 → 1.000 → 2.500 → 5.000 CCU` (mỗi bậc ramp `30 s`, giữ tải `150 s`, think time `5–10 s`); DynamoDB đặt `50 RCU`, bật API GW Cache.

#### Kết quả định lượng
Tổng cộng **179.543 requests** được xử lý trong các pha giữ tải:

| CCU | Requests | Avg RPS | p50 | p95 | p99 | Lỗi `502` | Lỗi `503` | Tỷ lệ thành công |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 500 | 9.977 | 66,5 | 7,2 ms | 46,5 ms | 64,2 ms | 0 | 0 | **100,00%** |
| 1.000 | 19.934 | 132,9 | 30,8 ms | 51,2 ms | 68,5 ms | 1 | 0 | **99,99%** |
| 2.500 | 49.835 | 332,2 | 6,5 ms | 46,1 ms | 57,1 ms | 6 | 0 | **99,99%** |
| **5.000** | **99.797** | **665,3** | **6,4 ms** | **41,4 ms** | **58,9 ms** | **53** | **0** | **99,95%** |

Chi tiết theo nhóm truy cập tại đỉnh **5.000 CCU**:

| Nhóm | Requests | Avg RPS | p50 | p95 | p99 | Lỗi `502` | Tỷ lệ thành công |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `hot` (80% tải) | 79.791 | 531,9 | 6,1 ms | 27,8 ms | 48,3 ms | 23 | **99,97%** |
| `cold` (20% tải) | 20.006 | 133,4 | 32,6 ms | 52,4 ms | 82,8 ms | 30 | **99,85%** |

#### Kết quả đạt được
- **Hấp thụ 73% lưu lượng tại tầng biên:** Tại đỉnh `5.000 CCU`, API GW đạt **`39,97K requests/phút` (`~666 RPS`)** nhưng chỉ để lọt **`10,87K invocations/phút` (`~181 RPS`)** xuống Lambda, giữ `p50` toàn hệ thống ở mức **`6,4 ms`** (`6,1 ms` cho nhánh `hot`) và **`0` Lambda Throttles**.
- **Chuyển tầng đệm mượt mà giữa API GW (`300 s`) và Redis (`600 s`):** Tại bậc `1.000 CCU` (`480–630 s`), loạt `20.000` Hot Keys từ pha warm-up (`0–250 s`) đồng loạt hết hạn `300 s` trên API GW Cache và được ElastiCache Redis (`CACHE_TTL = 600 s`) phục vụ làm mới ở mức `p50 = 28,6 ms`, sau đó đưa `p50` bậc `2.500` và `5.000 CCU` trở lại **`6,2 ms` và `6,1 ms`**.
- **Tài nguyên tính toán vận hành nhẹ:** CPU của `cache.t3.micro` chỉ đạt tối đa **`4,26%`** ở đỉnh `665,3 RPS`; tỷ lệ lỗi toàn phiên chỉ **`0,05%`** (`53` lỗi `502` phát sinh khi `10` container Lambda xử lý đồng thời ở đỉnh tải).

---

### 2.2 Kịch bản Uniform (100% Cache Miss)
- **Dữ liệu & bằng chứng:** [`k6_report_uniform.csv`](../../../tests/loadtest-results/k6_report_uniform.csv) (commit [`94459b36`](https://github.com/ductuongne/aws-exam-result-lookup/commit/94459b36)); [`k6-loadtest-uniform.png`](../../../evidence/week-3/k6-loadtest-uniform.png), [`cw-loadtest-uniform.png`](../../../evidence/week-3/cw-loadtest-uniform.png).

#### Cấu hình chạy
- Không warm-up (`warmup = 0`), mỗi request truy vấn một MSSV duy nhất chưa từng gọi qua 4 bậc `50 → 100 → 200 → 400 CCU` trên hạ tầng `50 RCU`.

#### Kết quả định lượng

| CCU | Requests | Avg RPS | p50 | p95 | p99 | Tỷ lệ thành công |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 50 | 999 | 6,7 | 37,1 ms | 50,7 ms | 75,0 ms | **100,00%** |
| 100 | 1.999 | 13,3 | 37,0 ms | 51,2 ms | 102,5 ms | **100,00%** |
| 200 | 3.972 | 26,5 | 35,2 ms | 49,3 ms | 80,2 ms | **100,00%** |
| 400 | 7.916 | 52,8 | 36,0 ms | 53,3 ms | 76,2 ms | **100,00%** |

#### Kết quả đạt được
- **Xác lập chuẩn độ trễ & thông lượng thuần của Backend:** Toàn bộ **14.886 requests** đọc trực tiếp DynamoDB đạt **`100,00%` thành công** với `p50` ổn định ở **`35,2 – 37,1 ms`** (khớp số đo Tuần 2 là `36,8 ms`). Từ số liệu thực đo này, năng lực xử lý tối đa của `ReservedConcurrentExecutions = 10` đạt **`~274 RPS`** ($\frac{10}{0,0365\text{ s}}$) cho nhánh miss DynamoDB và **`~345 RPS`** ($\frac{10}{0,029\text{ s}}$) cho nhánh hit Redis.

---

### 2.3 Kịch bản Negative (Truy vấn sai định dạng & MSSV không tồn tại)
- **Dữ liệu & bằng chứng:** [`k6_report_negative.csv`](../../../tests/loadtest-results/k6_report_negative.csv) (commit [`7b49e4b2`](https://github.com/ductuongne/aws-exam-result-lookup/commit/7b49e4b2)); [`k6-loadtest-negative.png`](../../../evidence/week-3/k6-loadtest-negative.png), [`cw-loadtest-negative.png`](../../../evidence/week-3/cw-loadtest-negative.png), [`sns-email-negative.png`](../../../evidence/week-3/sns-email-negative.png).

#### Cấu hình chạy
- Trộn `12%` truy vấn rác (`abc` trả `400` và `99990000..99990199` trả `404`) vào luồng Zipf ở hai bậc `500 → 1.000 CCU` với validator Lambda và Negative Cache (`TTL = 30 s`) trên Redis.

#### Kết quả định lượng

| CCU | Requests | Avg RPS | p50 | p95 | p99 | Mã `400` | Mã `404` | Lỗi `5xx` |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 500 | 9.974 | 66,5 | 7,4 ms | 41,3 ms | 57,0 ms | 278 | 930 | **0** |
| 1.000 | 19.966 | 133,1 | 23,4 ms | 43,7 ms | 59,4 ms | 480 | 1.922 | **0** |

#### Kết quả đạt được
- **Chặn đứng Cache Penetration & Kích hoạt cảnh báo SNS:** `758` request sai định dạng bị loại ngay tại tầng validate (`400 Bad Request`) và `2.852` lượt tra cứu MSSV ảo lặp lại được trả về từ Negative Cache trên Redis với **`p50` nhóm `junk` chỉ `6,7 – 7,0 ms`**, không làm phát sinh tải đọc xuống DynamoDB và đạt **`0` lỗi `5xx`**. Cảnh báo `Api4XXSpikeAlarm` chuyển trạng thái `ALARM` và gửi email tự động qua SNS thành công.

---

### 2.4 Kiểm thử chịu lỗi Blast Radius (Hạ DynamoDB xuống `2 RCU`)
- **Kịch bản & dữ liệu:** `SCENARIO=chaos` trong [`spike_test.js`](../../../tests/load-test/spike_test.js), [`k6_report_chaos.csv`](../../../tests/loadtest-results/k6_report_chaos.csv) (commit [`1bac475f`](https://github.com/ductuongne/aws-exam-result-lookup/commit/1bac475f)).
- **Bằng chứng:** [`k6-loadtest-chaos.png`](../../../evidence/week-3/k6-loadtest-chaos.png), [`cw-loadtest-chaos.png`](../../../evidence/week-3/cw-loadtest-chaos.png), [`sns-email-chaos.png`](../../../evidence/week-3/sns-email-chaos.png).

#### Cấu hình chạy
- Làm nóng nhóm `hot` (`20%` MSSV) trong `270 s`, hạ công suất đọc bảng `ExamResults` xuống **`2 RCU`** (`~4 reads/s`), sau đó duy trì **`500 CCU` trong `600 s`** (`~66,3 RPS`) với `80%` lưu lượng vào nhóm `hot` và `20%` vào nhóm `miss` (MSSV mới hoàn toàn).

#### Kết quả định lượng
*(Cột `HTTP 200 (tổng)` đã bao gồm cả phản hồi tươi và phản hồi dự phòng `200_stale`)*:

| Nhóm truy cập | Requests | Avg RPS | p50 | p95 | p99 | `HTTP 200` (tổng) | Trong đó `200_stale` | Mã `503` | Mã `502` | Tỷ lệ lỗi |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **`all`** (toàn hệ thống) | 39.759 | 66,3 | 33,8 ms | 56,3 ms | 597,7 ms | 33.577 | 23.571 | 6.181 | 1 | **15,55%** |
| **`hot`** (80,3% tải) | 31.916 | 53,2 | 29,9 ms | 54,4 ms | 470,0 ms | **31.648** | **23.062** | 268 | 0 | **0,84%** |
| **`miss`** (19,7% tải) | 7.843 | 13,1 | 39,1 ms | 96,0 ms | 797,8 ms | 1.929 | 509 | 5.913 | 1 | **75,40%** |

#### Kết quả đạt được
- **Bảo vệ 99,16% lưu lượng nóng khi DB suy giảm công suất 96%:** Dù DynamoDB bị bóp từ `50 RCU` xuống `2 RCU`, **`31.648 / 31.916` request nhóm `hot` vẫn nhận `200 OK`** (`p50 = 29,9 ms`, tỷ lệ lỗi chỉ **`0,84%`**).
- **Cô lập bán kính ảnh hưởng (Blast Radius):** Nhánh `miss` (`19,7%` tải) khoanh vùng **`95,6%`** tổng số lỗi `503` (`5.913 / 6.182`). Trong nhánh này, `1.420` lượt đọc thành công từ DynamoDB trong `600 s` (`~2,37 reads/s`, khớp giới hạn vật lý `2 RCU`) và `509` lượt được cứu bởi `200_stale`; phần vượt ngưỡng được ngắt nhanh (`fail-fast` timeout `2 s`) trả về `503` thay vì làm treo container.
- **Hiệu quả của `Stale Fallback` (`STALE_TTL = 3600 s`):** Chiếm **`72,9%`** (`23.062 / 31.648`) tổng số phản hồi thành công của nhóm `hot` sau khi khóa chính (`600 s`) hết hạn giữa phiên test, duy trì tính sẵn sàng liên tục cho thí sinh.
- **Giữ ổn định tầng Compute & Cảnh báo tự động:** Lambda duy trì `ConcurrentExecutions = 9 / 10` với **`0` Throttles**, CPU Redis ở mức `2,3 – 3,8%`, và `DynamoReadThrottleAlarm` kích hoạt gửi email cảnh báo qua SNS thành công.

---

## 3. Ước tính Peak RPS & Định cỡ tài nguyên cho 100.000 thí sinh

### 3.1 Mô hình lưu lượng đỉnh (100.000 thí sinh)
Dựa trên quy mô `100.000` thí sinh, trung bình `3` lượt tra cứu/thí sinh (tra điểm, tải lại trang, người thân tra hộ) và `80%` lưu lượng dồn trong `10 phút đầu` (`600 s`) với hệ số đỉnh $\times 2,5$:

| Kịch bản vận hành | Công thức tính toán | Peak RPS mục tiêu |
| :--- | :--- | ---: |
| **Cơ sở (Base Case)** | $\frac{100.000 \times 3 \times 0,8}{600\text{ s}} = 400\text{ RPS (TB)} \times 2,5$ | **1.000 RPS** |
| **Bùng phát đồng loạt (Flash Crowd)** | $100.000\text{ lượt trong } 60\text{ s đầu} \times 1,5$ | **2.500 RPS** |

### 3.2 Bảng định cỡ tài nguyên chuẩn (Tuân thủ `ReservedConcurrentExecutions = 10`)
Từ kết quả thực đo độ trễ miss (`36,5 ms`), tỷ lệ hấp thụ của API GW Cache (`73%`) và tỷ lệ hit của phân phối Zipf (`80%`, tối thiểu `67%` khi chưa warm-up):

| Thành phần | Cơ sở tính toán từ số đo thực tế | Cấu hình kịch bản cơ sở (`1.000 RPS`) | Cấu hình kịch bản cao điểm (`2.500 RPS`) |
| :--- | :--- | :--- | :--- |
| **AWS Lambda** | Khóa cứng `10` concurrent $\Rightarrow$ xử lý tối đa **`274 – 345 RPS`** | **Giữ cứng `10`** *(API GW Cache hấp thụ `73%` $\Rightarrow$ tải xuống Lambda còn `270 RPS`)* | **Giữ cứng `10`** *(Pre-warm đạt hit biên $\ge 89,2\%$ giữ tải Lambda $\le 270\text{ RPS}$, xả dư bằng `429`)* |
| **API GW Stage Cache** | `100.000` bản ghi $\approx 20\text{ MB}$; hấp thụ đo được `~73%` | **Bật `0,5 GB` (`TTL = 300 s`) + Pre-warm** | **Bật `0,5 GB` (`TTL = 300 s`) + Pre-warm + Throttling `429`** |
| **ElastiCache Redis** | `100.000` key + bản `stale` $\approx 30\text{ MB}$ RAM; CPU `4,26%` ở `665 RPS` | **`cache.t3.micro`** (`0,5 GB` RAM, `CACHE_TTL = 600 s`, `STALE_TTL = 3600 s`) | **`cache.t3.micro`** (`CACHE_TTL = 600 s`, `STALE_TTL = 3600 s`) |
| **DynamoDB RCU** | Eventually Consistent (`0,5 RCU`/item < 1 KB); miss `20% – 33%` | **`50 RCU`** *(khi bật API GW Cache + pre-warm)* / **`170 RCU`** *(nếu chỉ dùng Redis)* | **`115 RCU`** *(khi bật API GW Cache + pre-warm)* / **`420 RCU`** *(nếu chỉ dùng Redis)* |
| **DynamoDB WCU** | Hệ thống chỉ đọc sau thời điểm công bố điểm | **`5 WCU`** *(nâng tạm `300 WCU` trong `6 phút` lúc nạp dữ liệu)* | **`5 WCU`** |