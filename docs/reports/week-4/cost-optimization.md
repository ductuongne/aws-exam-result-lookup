# Báo cáo Tối ưu chi phí — Khung 24 giờ sau công bố điểm

- **Đề tài:** Exam results lookup system for sudden traffic spikes (Group: Domain Apps)
- **Mục tiêu:** Ước tính chi phí 24 giờ sau khi công bố điểm và so sánh **Phương án A** (giữ cấu hình cao điểm suốt 24 giờ) với **Phương án B** (hạ cấu hình theo 3 giai đoạn).

**Kết luận nhanh (2 kịch bản, dữ liệu mô phỏng `100.000` thí sinh):**
| Kịch bản | Tổng request 24 h | Phương án A (giữ cấu hình cao điểm) | Phương án B (hạ theo 3 giai đoạn) | Tiết kiệm |
| :--- | ---: | ---: | ---: | ---: |
| **Thực tế** (`100.000` thí sinh × ~3 lượt tra) | `300.000` | **`$2,35`** | **`$1,94`** | **`$0,41` (`17,3%`)** |
| **Stress** (tải đỉnh `10.000 CCU` kéo dài như bài test) | `16.848.000` | `$61,07` | `$60,94` | `$0,14` (`0,2%`) |

- Ở kịch bản thực tế, chi phí **cố định theo giờ** (API GW Cache, Redis, RCU/WCU) chiếm phần lớn nên **hạ cấu hình theo giai đoạn có hiệu quả rõ rệt**.
- Ở kịch bản stress, **`97%` chi phí là phí request API Gateway REST** nên việc hạ cấu hình gần như không đổi tổng chi phí; đòn bẩy lớn nhất là giảm đơn giá request (HTTP API hoặc CloudFront), xem Mục 5.
- Các Mục 2–4 tính chi tiết kịch bản **Stress**; Mục 4.5 tính kịch bản **Thực tế**.

---

## 1. Cấu hình hiện tại

| Thành phần | Cấu hình |
| :--- | :--- |
| API Gateway (REST, stage `prod`) | Cache `0,5 GB` **bật**, `CacheTtlInSeconds = 300` | `template.yaml` + `aws apigateway get-stages` |
| Lambda `ExamLookupFunction` | `python3.13`, `256 MB`, `Timeout 5 s`, `ReservedConcurrentExecutions = 10` | 
| ElastiCache Redis | `cache.t3.micro` × 1 node, `CACHE_TTL = 600 s` | 
| DynamoDB `ExamResults` | `PROVISIONED`, đang đặt `50 RCU / 5 WCU` | 
| Cảnh báo | SNS + CloudWatch Alarm (`Api5XXSpikeAlarm`, `LambdaThrottleAlarm`, `DynamoDBThrottleAlarm`) | 

---

## 2. Giả định tải và đơn giá

### 2.1. Mô hình tải 3 giai đoạn
Tải đỉnh lấy từ số liệu đo thực tế ở capacity-report.md: `1.330,6 RPS` tại `10.000 CCU`, API GW Cache hấp thụ `~85%` (Lambda nhận `~15%`). Hai giai đoạn sau là **giả định** theo đường cong tải thông thường sau công bố điểm.

| Giai đoạn | Thời lượng | RPS trung bình | Tổng request | Căn cứ |
| :--- | :---: | :---: | ---: | :--- |
| **GĐ1 — Giờ 0–2 (cao điểm)** | `2 h` | `1.330` | `9.576.000` | Số đo `spike10k` |
| **GĐ2 — Giờ 2–8 (giảm nhiệt)** | `6 h` | `270` (~20% đỉnh) | `5.832.000` | Giả định |
| **GĐ3 — Giờ 8–24 (ổn định)** | `16 h` | `25` (~2% đỉnh) | `1.440.000` | Giả định |
| **Tổng** | `24 h` | | **`16.848.000`** | |

### 2.2. Đơn giá dùng để tính (`us-east-1`)

| Dịch vụ | Đơn giá |
| :--- | :--- |
| API Gateway REST — request | `$3,50 / triệu` (tính cả request trúng cache) |
| API Gateway Cache `0,5 GB` | `$0,020 / giờ` |
| Lambda — request | `$0,20 / triệu` |
| Lambda — thời gian chạy | `$0,0000166667 / GB-giây` (`256 MB = 0,25 GB`) |
| DynamoDB Provisioned — RCU | `$0,00013 / RCU-giờ` |
| DynamoDB Provisioned — WCU | `$0,00065 / WCU-giờ` |
| ElastiCache `cache.t3.micro` | `$0,017 / giờ` |
| S3 Standard — lưu trữ | `$0,023 / GB-tháng` |
| S3 — GET request | `$0,0004 / 1.000` request |
| S3 / API Gateway — Data Transfer Out | `100 GB` đầu tiên mỗi tháng miễn phí, sau đó `$0,09 / GB` |

Thời gian chạy Lambda giả định: `~30 ms` khi miss (truy vấn DynamoDB), `~10 ms` khi Redis hit.

---

## 3. Chiến lược hạ cấu hình theo giai đoạn (Phương án B)

| Giai đoạn | API GW Cache `0,5 GB` | DynamoDB RCU | Redis | Lý do |
| :--- | :---: | :---: | :---: | :--- |
| GĐ1 (0–2 h) | **Bật** | `50` | Bật | Cache hấp thụ `~85%` tải, bảo vệ trần Lambda `10` concurrent |
| GĐ2 (2–8 h) | **Bật** | `50` | Bật | Vẫn còn `270 RPS`, gần trần `274–345 RPS` của Lambda nếu mất cache |
| GĐ3 (8–24 h) | **Tắt** | **Hạ xuống `5`** | Bật | Chỉ còn `25 RPS`, Redis đủ hấp thụ, Lambda chỉ cần `~7 RPS` × DynamoDB miss |

> Giữ Redis ở cả 3 giai đoạn vì là node đơn giá rất thấp (`$0,017/giờ`) và là tầng đệm cuối trước DynamoDB. Khi demo hạ `2 RCU` (kịch bản chaos/blast radius) chỉ nhằm kiểm thử cảnh báo SNS, không dùng cho vận hành thật vì mức tiết kiệm chỉ khoảng `$0,0005`.

---

## 4. Bảng tính chi phí 24 giờ

### 4.1. Phí theo request (giống nhau ở cả A và B)

| Giai đoạn | Request | API Gateway (`× $3,5/triệu`) |
| :--- | ---: | ---: |
| GĐ1 | `9.576.000` | `$33,52` |
| GĐ2 | `5.832.000` | `$20,41` |
| GĐ3 | `1.440.000` | `$5,04` |
| **Tổng** | `16.848.000` | **`$58,97`** |

### 4.2. Lambda

Lambda chỉ nhận phần request không trúng API GW Cache: `15%` khi cache bật; `100%` khi cache tắt (lúc đó phần lớn trúng Redis, `~10 ms`).

| Giai đoạn | Invocations A (cache bật) | Lambda A | Invocations B | Lambda B |
| :--- | ---: | ---: | ---: | ---: |
| GĐ1 | `1.436.400` | `$0,467` | `1.436.400` | `$0,467` |
| GĐ2 | `874.800` | `$0,284` | `874.800` | `$0,284` |
| GĐ3 | `216.000` | `$0,070` | `1.440.000` | `$0,348` |
| **Tổng** | | **`$0,821`** | | **`$1,099`** |

### 4.3. Tài nguyên tính theo giờ (cố định)

| Hạng mục | Phương án A (24 h) | Phương án B |
| :--- | :--- | :--- |
| API GW Cache `0,5 GB` | `24 × $0,020 = $0,480` | `8 × $0,020 = $0,160` |
| DynamoDB RCU | `50 × 24 × $0,00013 = $0,156` | `50 × 8 × $0,00013 + 5 × 16 × $0,00013 = $0,062` |
| DynamoDB WCU (`5`) | `5 × 24 × $0,00065 = $0,078` | `$0,078` |
| ElastiCache `t3.micro` | `24 × $0,017 = $0,408` | `$0,408` |
| **Tổng** | **`$1,122`** | **`$0,708`** |

### 4.3b. S3 Static Website Hosting (giao diện tra cứu)

Đo thực tế bằng `aws s3 ls --summarize`: bucket UI `exam-lookup-ui-thinh-tuong-2026` có `4` object, `35.001 byte` (`index.html`, `style.css`, `app.js`, `config.js`); bucket SAM `aws-sam-cli-managed-default-samclisourcebucket-…` có `9` object, `842.755 byte`.

| Hạng mục | Cách tính | Chi phí 24 giờ |
| :--- | :--- | ---: |
| Lưu trữ (`~0,00088 GB` cả hai bucket) | `0,00088 × $0,023 / 30` | `≈ $0,000001` |
| GET request | `100.000` lượt mở trang × `4` file = `400.000` GET × `$0,0004/1.000` | **`$0,16`** |
| Data Transfer Out | `100.000 × 35 KB ≈ 3,5 GB` (< `100 GB` miễn phí) | `$0,00` |
| **Tổng S3** | | **`$0,16`** |

Số lượt mở trang giả định bằng số thí sinh (`100.000`), dùng chung cho cả hai kịch bản vì kịch bản Stress chỉ tăng số lượt gọi API chứ không tăng số lượt tải giao diện.

### 4.4. Tổng hợp

| Hạng mục | Phương án A | Phương án B | Chênh lệch |
| :--- | ---: | ---: | ---: |
| API Gateway request | `$58,97` | `$58,97` | `$0,00` |
| Lambda | `$0,821` | `$1,099` | `+$0,278` |
| Cache + DynamoDB + Redis | `$1,122` | `$0,708` | `−$0,414` |
| S3 Static Website (Mục 4.3b) | `$0,16` | `$0,16` | `$0,00` |
| **Tổng 24 giờ** | **`$61,07`** | **`$60,94`** | **`−$0,14` (`0,2%`)** |
| *Riêng nhóm có thể tinh chỉnh* | *`$1,94`* | *`$1,81`* | *`−7%`* |

### 4.5. Kịch bản thực tế: `100.000` thí sinh tra cứu sau công bố điểm

Giả định: mỗi thí sinh tra trung bình `3` lượt (nhập sai, tra lại, chia sẻ cho người khác) nên tổng `300.000` request; phân bố `60% / 25% / 15%` theo 3 giai đoạn. Cùng đơn giá, cùng cấu hình, cùng tỷ lệ miss như trên.

| Giai đoạn | Request | RPS TB | API Gateway | Lambda A | Lambda B |
| :--- | ---: | ---: | ---: | ---: | ---: |
| GĐ1 (2 h) | `180.000` | `25` | `$0,630` | `$0,009` | `$0,009` |
| GĐ2 (6 h) | `75.000` | `3,5` | `$0,263` | `$0,004` | `$0,004` |
| GĐ3 (16 h) | `45.000` | `0,8` | `$0,158` | `$0,002` | `$0,011` |
| **Tổng** | `300.000` | | **`$1,05`** | **`$0,015`** | **`$0,023`** |

| Hạng mục | Phương án A | Phương án B |
| :--- | ---: | ---: |
| API Gateway request | `$1,05` | `$1,05` |
| Lambda | `$0,015` | `$0,023` |
| Cache + DynamoDB + Redis (Mục 4.3) | `$1,122` | `$0,708` |
| S3 Static Website (Mục 4.3b) | `$0,16` | `$0,16` |
| **Tổng 24 giờ** | **`$2,35`** | **`$1,94`** |
| **Tiết kiệm** | | **`$0,41` (`17,3%`)** |

> Đây là con số nên dùng làm **chi phí vận hành dự kiến** của hệ thống. Kịch bản Stress ở Mục 4.1–4.4 là cận trên khi lưu lượng giữ ở mức đỉnh của bài test `10.000 CCU` suốt 2 giờ đầu.

---


## 5. Tuân thủ yêu cầu đề bài và chi phí thực tế trong Learner Lab

| Yêu cầu đề bài | Đáp ứng |
| :--- | :--- |
| Lambda concurrency ≤ 10 | `ReservedConcurrentExecutions = 10`; API GW Cache giảm tải xuống Lambda còn `~15%` |
| Dịch vụ: DynamoDB, API Gateway, Lambda, ElastiCache, CloudWatch | Đều được tính trong bảng chi phí (CloudWatch/SNS xem mục hạn chế) |
| Phân tích chi phí khung 24 giờ sau công bố | Mục 3–4 (3 giai đoạn, 2 kịch bản) |
| Region `us-east-1`, dùng LabRole, gắn tag `Project`/`Owner` | Tag `OwnerTag = Thinh-Tuong` trong `template.yaml` |
| Báo cáo chi phí cuối đợt, dọn tài nguyên | Số liệu thực tế từ Cost Explorer ở bảng dưới; kế hoạch dọn tài nguyên ở cuối mục |

**Chi phí thực tế ghi nhận trong Learner Lab** (AWS Cost Explorer, tài khoản `455051508685`, kỳ `07/12/2026 – 01/01/2027`, đo ngày `01/01/2027`, chưa trừ credit):

| Dịch vụ | Chi phí (USD) |
| :--- | ---: |
| Amazon API Gateway (request của các bài test + API GW Cache `0,5 GB` chạy liên tục) | `5,4826` |
| Amazon ElastiCache (`cache.t3.micro`) | `0,8670` |
| Amazon EC2 - Compute (EC2 Load Generator) | `0,8358` |
| EC2 - Other (EBS, data transfer của EC2) | `0,3295` |
| AmazonCloudWatch | `0,2568` |
| Amazon VPC | `0,0504` |
| SNS, S3, KMS, CloudShell, CloudWatch Events, Lambda, DynamoDB, CloudFormation | `≈ 0,0011` |
| **Tổng chi phí sử dụng (Usage)** | **`$7,82`** |
| Credit của Learner Lab | `−$7,82` |
| **Chi phí thực trả** | **`$0,00`** |

> [!NOTE]
> Toàn bộ `$7,82` được Learner Lab bù bằng credit nên chi phí thực trả là `$0`. Số liệu Cost Explorer có thể trễ tới 24 giờ (`Estimated = True`). Lambda và DynamoDB ghi nhận `$0` do nằm trong free tier / chưa phát sinh đáng kể.
>
> **Đối chiếu với ước tính:** API Gateway Cache `0,5 GB` là khoản lớn nhất vì bị giữ bật liên tục cả tuần (`$0,02/giờ ≈ $0,48/ngày`), chứ không chỉ 24 giờ sau công bố điểm. Điều này củng cố đề xuất **tắt cache khi hết cao điểm** ở Mục 3 và 5. Phí thực tế của toàn bộ đợt (`$7,82`) cao hơn ước tính 24 giờ của kịch bản thực tế (`$1,94 – $2,35`) vì gồm cả thời gian dựng và kiểm thử nhiều ngày, EC2 Load Generator và các bài test tải.

**Kế hoạch dọn tài nguyên sau khi chấm demo:** `sam delete --stack-name exam-lookup` (API Gateway, Lambda, DynamoDB, ElastiCache, CloudWatch, SNS), xoá S3 bucket static website, dừng/terminate EC2 Load Generator. Toàn bộ tài nguyên gắn tag `Project`/`Owner`.

---

## 6. Hạn chế của ước tính
- GĐ2 và GĐ3 (`270` và `25 RPS`) là giả định, chưa có dữ liệu thực tế sau công bố điểm.
- Thời gian chạy Lambda (`30 ms` / `10 ms`) là giá trị ước lượng; độ trễ đo được `p50 = 6,7 ms` ở phía client.
- Chưa tính CloudWatch Logs/Metrics, SNS, EC2 Load Generator (chỉ dùng khi kiểm thử) và thuế.
- Đơn giá API Gateway, Lambda, DynamoDB, ElastiCache đã đối chiếu với AWS Pricing Calculator; giá HTTP API (`~$1,00/triệu`) ở Mục 5 lấy theo bảng giá công khai, chưa tính lại bằng Calculator.

---
