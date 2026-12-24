# Capacity Report & Blast Radius

- **Đề tài:** Exam results lookup system for sudden traffic spikes (Group: Domain Apps)
- **Tác giả:** Nông Đức Tường (`24110376`)
- **Mục tiêu (expected product):** ước tính peak RPS khi công bố điểm cho **100.000 thí sinh**, đối chiếu số đã đo để định cỡ WCU/RCU DynamoDB, cache API Gateway và ElastiCache.
- **Nguồn số liệu:** [`tests/loadtest-results/*.csv`](../../../tests/loadtest-results/), ảnh CloudWatch trong [`evidence/week-3/`](../../../evidence/week-3/), số đo Tuần 2 (23,6 ms / 36,8 ms).

## Mục lục
1. Cấu hình hiện tại
2. Kết quả đo tải (Zipf, Uniform, Negative, CloudWatch, Blast Radius)
3. Ước tính peak RPS cho 100.000 thí sinh
4. Định cỡ sơ bộ
5. Nút thắt đã nhận diện

---

## 1. Cấu hình hiện tại
### 1.1 Tham số triển khai (từ [`iac/template.yaml`](../../../iac/template.yaml), commit [`7c317697`](https://github.com/ductuongne/aws-exam-result-lookup/commit/7c317697) & [`7ffcf80f`](https://github.com/ductuongne/aws-exam-result-lookup/commit/7ffcf80f))
| Thành phần | Giá trị |
| :--- | :--- |
| Lambda | 256 MB, timeout 5 s, **`ReservedConcurrentExecutions = 10`** |
| DynamoDB | Provisioned; mặc định 5 RCU/5 WCU (50 RCU khi load test, 2 RCU khi chaos, 300 WCU khi nạp dữ liệu) |
| ElastiCache | Redis `cache.t3.micro`, 1 node; `CACHE_TTL = 600 s`, negative TTL 30 s |
| API Gateway | Stage cache 0,5 GB (bật/tắt bằng `EnableApiCache`), TTL 300 s; throttle 5.000 RPS / burst 5.000 |

---

## 2. Kết quả đo tải
Bốn kịch bản đo, mỗi kịch bản trình bày theo cùng khuôn: mục tiêu & cấu hình, kết quả, phân tích.

### 2.1 Zipf 80/20 (tăng tải theo bậc)
- Script: [`spike_test.js`](../../../tests/load-test/spike_test.js) (commit [`94fcd353`](https://github.com/ductuongne/aws-exam-result-lookup/commit/94fcd353)); kết quả thô [`k6_report_zipf.csv`](../../../tests/loadtest-results/k6_report_zipf.csv) (commit [`ccc4436f`](https://github.com/ductuongne/aws-exam-result-lookup/commit/ccc4436f)).
- Bằng chứng: [`k6-loadtest-zipf.png`](../../../evidence/week-3/k6-loadtest-zipf.png), [`cw-loadtest-zipf.png`](../../../evidence/week-3/cw-loadtest-zipf.png) (CloudWatch, period 1 phút).

#### 2.1.1 Mục tiêu & cấu hình
**Mục tiêu.** Đo năng lực hệ thống với phân phối truy cập gần thực tế (80% lượt tra dồn vào 20% MSSV — nhóm `hot`, phần còn lại là `cold`), tìm mức CCU/RPS cao nhất giữ được lỗi thấp.

**Cấu hình.** Tăng tải theo bậc 500 → 1.000 → 2.500 → 5.000 CCU; cấu hình hạ tầng như mục 1.1 (50 RCU, bật cache API Gateway).

#### 2.1.2 Kết quả
| CCU | RPS | p50 | p95 | p99 | Lỗi 5xx | Tỷ lệ lỗi |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 500 | 66,5 | 7,2 ms | 46,5 ms | 64,2 ms | 0 | 0,00% |
| 1.000 | 132,9 | 30,8 ms | 51,2 ms | 68,5 ms | 1 | 0,01% |
| 2.500 | 332,2 | 6,5 ms | 46,1 ms | 57,1 ms | 6 | 0,01% |
| **5.000** | **665,3** | 6,4 ms | 41,4 ms | 58,9 ms | 53 | 0,05% |

Phân nhóm ở 5.000 CCU:

| Nhóm | RPS | p50 | p99 | Tỷ lệ lỗi |
| :--- | ---: | ---: | ---: | ---: |
| `hot` | 531,9 | 6,1 ms | 48,3 ms | 0,03% (23 lỗi 5xx) |
| `cold` | 133,4 | 32,6 ms | 82,8 ms | 0,15% (30 lỗi 5xx) |

CloudWatch ở 5.000 CCU:
- API Gateway `Count` đỉnh ≈ 39,97K/phút (≈ 666 RPS, khớp k6).
- Lambda `Invocations` đỉnh ≈ 10,87K/phút (≈ 181 RPS).
- `Throttles` ≈ 0; Redis CPU tối đa 4,26%.

#### 2.1.3 Phân tích
- RPS tăng tuyến tính theo CCU (≈ 0,133 RPS/CCU); p50 chỉ ≈ 6–7 ms ở các bậc 500, 2.500 và 5.000 CCU, tức phần lớn request được cache phục vụ. Bậc 1.000 CCU có p50 30,8 ms cao bất thường, chưa giải thích được.
- **API Gateway cache hấp thụ khoảng 73%** lưu lượng (181 so với 666 RPS) trước khi tới Lambda.
- Lỗi tăng nhẹ theo tải (0% → 0,05%) và tập trung ở nhóm `cold` (p50 32,6 ms ≈ đường DynamoDB); với `Throttles ≈ 0` thì nguyên nhân 53 lỗi 5xx chưa xác định (xem mục 5.3).
- Hạn chế: các ảnh dashboard chỉ cho thấy đỉnh `ConsumedReadCapacityUnits` ở mức vài nghìn/phút mà không đọc chính xác được ⇒ cần xuất bằng CLI trước khi chốt số RCU.

### 2.2 Uniform (toàn bộ là miss)
- Kết quả thô: [`k6_report_uniform.csv`](../../../tests/loadtest-results/k6_report_uniform.csv) (commit [`94459b36`](https://github.com/ductuongne/aws-exam-result-lookup/commit/94459b36)).
- Bằng chứng: [`k6-loadtest-uniform.png`](../../../evidence/week-3/k6-loadtest-uniform.png), [`cw-loadtest-uniform.png`](../../../evidence/week-3/cw-loadtest-uniform.png).

#### 2.2.1 Mục tiêu & cấu hình
**Mục tiêu.** Đo đường đọc DynamoDB thuần (mỗi request một MSSV khác nhau, không có hit) để có độ trễ miss làm cận trên.

**Cấu hình.** Các bậc 50, 100, 200, 400 CCU; cấu hình hạ tầng như mục 1.1.

#### 2.2.2 Kết quả
| CCU | RPS | p50 | p95 | p99 | Lỗi |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 50 | 6,7 | 37,1 ms | 50,7 ms | 75,0 ms | 0% |
| 100 | 13,3 | 37,0 ms | 51,2 ms | 102,5 ms | 0% |
| 200 | 26,5 | 35,2 ms | 49,3 ms | 80,2 ms | 0% |
| 400 | 52,8 | 36,0 ms | 53,3 ms | 76,2 ms | 0% |

#### 2.2.3 Phân tích
- p50 ≈ 36 ms khớp số đo Tuần 2 (miss = 36,8 ms) ⇒ đường DynamoDB ≈ 36–37 ms, đường cache ≈ 6–7 ms (Lambda) hoặc 23,6 ms (đo Tuần 2 từ client).
- Độ trễ không đổi khi tăng CCU và không có lỗi ở mức tải đã đo.
- Hạn chế: chỉ đo tới 400 CCU (≈ 53 RPS), chưa biết đường miss chịu được bao nhiêu RPS trước khi chạm giới hạn RCU/Lambda.

### 2.3 Negative (input sai / không tồn tại)
- Kết quả thô: [`k6_report_negative.csv`](../../../tests/loadtest-results/k6_report_negative.csv) (commit [`7b49e4b2`](https://github.com/ductuongne/aws-exam-result-lookup/commit/7b49e4b2)).
- Bằng chứng: [`k6-loadtest-negative.png`](../../../evidence/week-3/k6-loadtest-negative.png), [`cw-loadtest-negative.png`](../../../evidence/week-3/cw-loadtest-negative.png), [`sns-email-negative.png`](../../../evidence/week-3/sns-email-negative.png).

#### 2.3.1 Mục tiêu & cấu hình
**Mục tiêu.** Kiểm tra input sai định dạng hoặc MSSV không tồn tại có làm tăng tải DynamoDB không.

**Cấu hình.** Tăng tải 500 → 1.000 CCU; cấu hình hạ tầng như mục 1.1 (validator + negative cache 30 s).

#### 2.3.2 Kết quả
| CCU | RPS | p50 | p95 | p99 | `400` | `404` | Lỗi 5xx |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 500 | 66,5 | 7,4 ms | 41,3 ms | 57,0 ms | 278 | 930 | 0 |
| 1.000 | 133,1 | 23,4 ms | 43,7 ms | 59,4 ms | 480 | 1.922 | 0 |

#### 2.3.3 Phân tích
- Input sai/không tồn tại không làm tăng tải DynamoDB đáng kể nhờ validator (chặn `400` trước khi đọc) và negative cache (hấp thụ `404` lặp lại).
- Hạn chế: chưa đo riêng RCU tiêu thụ ở kịch bản này để chứng minh bằng số.

### 2.4 Blast Radius — DynamoDB hạ xuống 2 RCU (Chaos Test)

- Kịch bản: `SCENARIO=chaos` trong [`spike_test.js`](../../../tests/load-test/spike_test.js); kết quả thô [`k6_report_chaos.csv`](../../../tests/loadtest-results/k6_report_chaos.csv) (commit [`1bac475f`](https://github.com/ductuongne/aws-exam-result-lookup/commit/1bac475f)).
- Bằng chứng: [`k6-loadtest-chaos.png`](../../../evidence/week-3/k6-loadtest-chaos.png), [`cw-loadtest-chaos.png`](../../../evidence/week-3/cw-loadtest-chaos.png), [`sns-email-chaos.png`](../../../evidence/week-3/sns-email-chaos.png).

#### 2.4.1 Mục tiêu & cấu hình
**Mục tiêu.** Khi DynamoDB bị bóp công suất đọc xuống `2 RCU` (sự cố/nghẽn), xác định: (1) Cache bảo vệ được bao nhiêu % request; (2) bao nhiêu request bị ảnh hưởng ở nhánh Cache Miss (bán kính ảnh hưởng).

**Cấu hình.**
| Tham số | Giá trị |
| :--- | :--- |
| Tải | 500 CCU, giữ 600 s, think time 5–10 s (~66 RPS) |
| Warm-up | 270 s làm nóng cache cho nhóm **hot** (20% MSSV) trước khi hạ RCU |
| Nhóm `hot` | MSSV đã có trong cache (≈ 80% lưu lượng) |
| Nhóm `miss` | MSSV chưa từng gọi (mỗi request một key mới ⇒ bắt buộc đọc DynamoDB, ≈ 20% lưu lượng) |
| DynamoDB | `ExamResults`, Provisioned, hạ từ 5/50 RCU xuống **2 RCU** (tham số `DynamoReadCapacity` trong `iac/template.yaml`) |
| Lambda | 256 MB, `ReservedConcurrentExecutions = 10`, `dynamo_read_timeout = 2 s` (fail-fast) |
| Cache | Redis `cache.t3.micro`, `CACHE_TTL = 600 s`, `STALE_TTL = 3600 s` (stale fallback khi DynamoDB lỗi) |

#### 2.4.2 Kết quả (từ `k6_report_chaos.csv`)

**Lưu lượng & Độ trễ:**

| Nhóm | Số request | RPS | p50 | p95 | p99 |
| :--- | ---: | ---: | ---: | ---: | ---: |
| `all` | 39.759 | 66,3 | 33,8 ms | 56,3 ms | 597,7 ms |
| `hot` (cache) | 31.916 | 53,2 | 29,9 ms | 54,4 ms | 470,0 ms |
| `miss` (DynamoDB) | 7.843 | 13,1 | 39,1 ms | 96,0 ms | 797,8 ms |

**Phân bố mã HTTP & Tỷ lệ lỗi:**

| Nhóm | HTTP 200 | `200_stale` | `503` | `5xx` khác | Tỷ lệ lỗi |
| :--- | ---: | ---: | ---: | ---: | ---: |
| `all` | 33.577 | 23.571 | 6.181 | 1 | **15,55%** |
| `hot` (cache) | 31.648 | 23.062 | 268 | 0 | **0,84%** |
| `miss` (DynamoDB) | 1.929 | 509 | 5.913 | 1 | **75,40%** |

#### 2.4.3 Phân tích
- **Cache bảo vệ nhánh hot:** 99,16% request nhóm hot vẫn trả `200` dù DynamoDB gần như tê liệt. Chỉ 268/31.916 request bị `503`.
- **Blast radius tập trung ở Cache Miss:** nhóm miss chiếm 19,7% lưu lượng nhưng gây **5.913/6.182 = 95,6%** số lỗi `503`. Chỉ 24,6% request miss thành công (khả năng nhờ burst capacity tích lũy và 2 RCU còn lại); phần còn lại bị từ chối ngay (fail-fast) thay vì treo.
- **Stale fallback phát huy tác dụng:** 23.062/31.648 = **72,9%** số `200` của nhóm hot là `200_stale` — do TTL `600 s` hết hạn giữa pha giữ tải 600 s, Lambda không đọc được DynamoDB và trả dữ liệu cũ thay vì lỗi. Đây là lý do tỷ lệ lỗi nhóm hot chỉ 0,84%.
- **Độ trễ đuôi tăng:** p99 lên 470–798 ms (so với ~60 ms khi bình thường) do các request chờ/timeout trước khi fail-fast; p50 gần như không đổi (33,8 ms) nên đa số người dùng không thấy khác biệt.
- **Lambda không nghẽn:** CloudWatch (22:48 giờ local) ghi `ConcurrentExecutions = 9`, `Throttles = 0`, Duration p99 ≈ 768 ms, Redis CPU chỉ 2,3–3,8%. Tức nút cổ chai nằm ở DynamoDB, không phải Lambda/Redis. Lưu ý `9/10` là sát trần `ReservedConcurrentExecutions` (xem mục 5).
- **Cảnh báo:** SNS gửi email khi vượt ngưỡng (xem `sns-email-chaos.png`).

**Kết luận & khuyến nghị.**
1. Mô hình Look-aside + stale fallback giữ lỗi ở nhóm đã cache dưới 1%; thiệt hại gói gọn ở các MSSV chưa có trong cache (≈ 75% lỗi trên nhánh đó).
2. **Warm-up cache** (nạp trước Hot Keys trước giờ công bố điểm) là biện pháp rẻ nhất để giảm blast radius.
3. Không để DynamoDB ở mức 2–5 RCU lúc công bố; định cỡ theo mục 4.
4. Cân nhắc trả `429` kèm `Retry-After` thay cho `503` ở nhánh miss để client giãn tải thử lại.

**Hạn chế.**
- Chỉ chạy 1 lần, 1 mức 500 CCU, nên chưa có khoảng tin cậy.
- Số `200` của nhóm miss (1.929) chưa tách riêng nguồn (burst capacity, key đã có trong cache từ trước, v.v.); cần log chi tiết hơn để kết luận.
- Giá trị `ConsumedReadCapacityUnits` cụ thể chưa trích được từ ảnh dashboard; cần xuất metric bằng CLI để đưa vào báo cáo cuối.

---

## 3. Ước tính peak RPS cho 100.000 thí sinh
### 3.1 Giả định
*(cần GVHD/nhóm xác nhận)* Mỗi thí sinh tra trung bình 3 lần (bản thân, tra lại, người thân); 80% lượt tra dồn trong 10 phút đầu sau công bố; hệ số đỉnh ×2,5 so với trung bình.

### 3.2 Kịch bản peak RPS
| Kịch bản | Cách tính | Peak RPS |
| :--- | :--- | ---: |
| Cơ sở | 100.000 × 3 × 0,8 / 600 s = 400 RPS trung bình; ×2,5 | **≈ 1.000** |
| Xấu nhất | 100.000 lượt tra trong 60 s đầu (thông báo hàng loạt) ×1,5 | **≈ 2.500** |

### 3.3 Đối chiếu với số đã đo
Số đã đo cao nhất là **665 RPS** (5.000 CCU) với lỗi 0,05%. Mức 1.000 RPS cần khoảng 7.500 CCU với think time 5–10 s, tức **chưa được kiểm chứng** (profile `spike10k` đã có trong script, chưa chạy).

---

## 4. Định cỡ sơ bộ
### 4.1 Tỷ lệ cache hit
Mỗi MSSV lần tra đầu tiên chắc chắn miss: với 3 lượt/thí sinh ⇒ hit ≈ 2/3 ≈ 67% (thấp nhất), Zipf đo được ≈ 80%. Dùng 67% cho tính toán an toàn.

### 4.2 Bảng định cỡ theo thành phần
| Thành phần | Công thức | Cơ sở 1.000 RPS | Xấu nhất 2.500 RPS |
| :--- | :--- | ---: | ---: |
| Miss tới DynamoDB (nếu chỉ có cache Redis) | RPS × 33% | ≈ 333 RPS | ≈ 833 RPS |
| **RCU** (eventually consistent, item ≤ 4 KB: 0,5 RCU/lần đọc) | miss × 0,5 | **≈ 170 RCU** | **≈ 420 RCU** |
| RCU nếu đọc strongly consistent | miss × 1 | ≈ 333 | ≈ 833 |
| **Lambda concurrency** (Little: RPS × thời gian xử lý; thời gian TB ≈ 0,67×7 ms + 0,33×37 ms ≈ 17 ms) | RPS × 0,017 s | ≈ 17 | ≈ 43 |
| **WCU** | Bảng chỉ đọc sau công bố | Tối thiểu (5); chỉ cần ≈ 300 WCU lúc nạp 100.000 bản ghi (≈ 6 phút, đã làm Tuần 2) | — |
| **ElastiCache** | 100.000 key × ~1 KB ≈ 100 MB | `cache.t3.micro` (~0,5 GB) đủ bộ nhớ; CPU đo tối đa 4,26% ở 665 RPS | Cần đo lại ở ≥ 1.000 RPS; nếu CPU > 60% nâng `cache.t3.small`/`m5.large` hoặc thêm replica |
| **Cache API Gateway** | Đo được hấp thụ ≈ 73% | Bật, 0,5 GB đủ cho ~100K key nhỏ nhưng cần kiểm chứng dung lượng; giảm miss xuống ≈ 9% ⇒ RCU còn ≈ 45–50 | Bật, cân nhắc 1,6 GB |

### 4.3 Ảnh hưởng của cache API Gateway
Nếu API GW cache giữ hiệu quả ≈ 73% thì lượng tới Lambda chỉ còn khoảng 27% tổng RPS, kéo cả concurrency và RCU xuống tương ứng (≈ 5 concurrent và ≈ 45–50 RCU ở 1.000 RPS). Tuy nhiên hiệu quả này phụ thuộc phân phối key: lượt tra đầu của 100.000 MSSV khác nhau vẫn miss cả hai tầng.

---

## 5. Nút thắt đã nhận diện
### 5.1 Giới hạn Lambda
**`ReservedConcurrentExecutions = 10`.** Chaos test cho `ConcurrentExecutions = 9`, sát trần, dù chỉ 66 RPS (do DynamoDB chậm giữ Lambda lâu). Với 1.000 RPS cần ≈ 17–43 concurrent ⇒ phải nâng trần lên tối thiểu **50** (kiểm tra quota tài khoản Learner Lab trước).

### 5.2 Công suất DynamoDB
**DynamoDB 5 RCU mặc định** không đủ cho công bố điểm (cần ≥ 170 RCU hoặc chuyển On-Demand); 2 RCU gây lỗi 75% ở nhánh miss.

### 5.3 Lỗi 5xx chưa rõ nguyên nhân
**53 lỗi 5xx ở 5.000 CCU** (0,05%, tập trung ở `cold`) trong khi `Throttles ≈ 0`; nguyên nhân chưa xác định (nghi timeout Redis 100 ms/DynamoDB), cần đọc log Lambda.

### 5.4 Điểm lỗi đơn (Redis)
Redis chỉ có 1 node (single point of failure); stale fallback và DynamoDB là phương án dự phòng duy nhất.