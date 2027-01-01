# Nhật ký công việc cá nhân — Tuần 4
- **Thành viên:** Nguyễn Phước Thịnh — **MSSV:** `24110339` — **User GitHub:** `thingdaguy`
- **Đề tài:** Exam results lookup system for sudden traffic spikes (Group: Domain Apps)
- **Phạm vi phụ trách Tuần 4:** Khôi phục & hoàn tất duyệt báo cáo Tuần 3, khởi tạo EC2 Load Generator (`t3.large`) & chạy kiểm thử tải cực đại `10.000 CCU` (`spike10k`), đối chiếu trần chịu tải thực đo (**Measured Ceiling**) trong `capacity-report.md`, phối hợp quay video demo, viết báo cáo Tuần 4.
- **Thời gian thực hiện:** `26/12/2026` – `01/01/2027` | **Tổng thời lượng:** `8.5 giờ`.

---

## 1. Bảng theo dõi công việc

| Ngày | Hạng mục công việc | Nhánh / Commit | Sản phẩm / Bằng chứng | Thời lượng |
| :---: | :--- | :--- | :--- | :---: |
| **Ngày 2**<br>*(27/12)* | Rà soát nhận xét GVHD Tuần 3, khôi phục mục `Kế hoạch Tuần 4` vào báo cáo Tuần 3 để hoàn tất duyệt Tuần 3 (`4b0d916e`) và rà soát 3 lưu ý chuyển tiếp sang Tuần 4. | `main`<br>[`4b0d916e`](https://github.com/ductuongne/aws-exam-result-lookup/commit/4b0d916e) | [`docs/reports/week-3/CLCO332779_01UTExMC_BaoCaoTuan3_Thinh_Tuong.md`](../reports/week-3/CLCO332779_01UTExMC_BaoCaoTuan3_Thinh_Tuong.md) | `0.5 giờ` |
| **Ngày 3**<br>*(28/12)* | Tạo & cấu hình EC2 Load Generator `t3.large` (`us-east-1`), tăng `ulimit -n 65535`, kết nối SSH và cài đặt `k6` chuẩn bị cho kịch bản tải cực đại `10.000 CCU`. | `feat/week4-spike10k`<br>[`a872c671`](https://github.com/ductuongne/aws-exam-result-lookup/commit/a872c671) | `evidence/week-4/ec2-loadgen-t3large.png`, `ec2-ssh-connect.png`, `ec2-install-k6.png` | `1.5 giờ` |
| **Ngày 4**<br>*(29/12)* | Chạy `SCENARIO=spike10k` (`1.000 → 2.500 → 5.000 → 10.000 CCU`, warm-up `20.000` Hot Keys), xuất `k6_report_spike10k.csv`, `k6_10k.log` và ảnh k6/CloudWatch/SNS; phân tích số liệu & viết `capacity-report.md` đối chiếu Measured Ceiling (`1.330,6 RPS`, `99,33%` thành công, API GW Cache hấp thụ `~85,4%`) khớp định cỡ Tuần 3. | `feat/week4-spike10k`<br>[`1b7d2dde`](https://github.com/ductuongne/aws-exam-result-lookup/commit/1b7d2dde), [`ba2287a9`](https://github.com/ductuongne/aws-exam-result-lookup/commit/ba2287a9), [`b75e8dc7`](https://github.com/ductuongne/aws-exam-result-lookup/commit/b75e8dc7) | `docs/reports/week-4/capacity-report.md`<br>`tests/loadtest-results/k6_report_spike10k.csv`, `k6_10k.log`<br>`evidence/week-4/k6-loadtest-spike10k.png`, `cw-loadtest-spike10k.png`, `sns-email-spike10k.png` | `3.0 giờ` |
| **Ngày 6**<br>*(31/12)* | Merge PR #22 (`feat/week4-spike10k`) vào `main`; phối hợp cùng Nông Đức Tường kiểm thử luồng trình diễn và quay/dựng video demo hệ thống. | `main`<br>[`a0487c93`](https://github.com/ductuongne/aws-exam-result-lookup/commit/a0487c93) | Video demo: [youtu.be/gNSlgotEmwY](https://youtu.be/gNSlgotEmwY) | `2.0 giờ` |
| **Ngày 7**<br>*(01/01)* | Viết nhật ký công việc cá nhân Tuần 4 (`worklog-thinh.md`) và soạn báo cáo `.md` Tuần 4 (`CLCO332779_01UTExMC_BaoCaoTuan4_Thinh_Tuong.md`), rà soát hash commit 8 ký tự và đối chiếu số liệu `capacity-report.md`, `cost-optimization.md`. | `docs/week4-worklog-thinh` | `docs/worklog/week-4/worklog-thinh.md`<br>`docs/reports/week-4/CLCO332779_01UTExMC_BaoCaoTuan4_Thinh_Tuong.md` | `1.5 giờ` |

---

## 2. Khó khăn gặp phải & Cách khắc phục
- **Nghẽn tài nguyên phía client khi giả lập `10.000 CCU`:** Máy cá nhân dễ bị giới hạn file descriptor và băng thông mạng khi mở đồng thời hàng nghìn kết nối. **Cách xử lý:** Khởi tạo EC2 Load Generator `t3.large` ngay trong `us-east-1` (tuân thủ giới hạn Learner Lab) và cấu hình `ulimit -n 65535` trước khi chạy `k6`.
- **Xuất hiện `502` khi burst vượt ngưỡng `10` Lambda concurrent ở bậc `10.000 CCU`:** Lưu lượng nhánh `cold` đạt `264,5 RPS` tiệm cận trần lý thuyết `274 – 345 RPS`, làm phát sinh `1.346` lỗi `500_502` (`0,67%`) và kích hoạt `Api5XXSpikeAlarm` qua SNS. **Cách xử lý:** Ghi nhận đây là **Measured Ceiling** khớp trực tiếp với mô hình định cỡ Tuần 3 trong `capacity-report.md`, đồng thời khuyến nghị giữ pre-warm và đặt API Gateway Throttling (`1.200 – 1.500 RPS`) để trả `429` có kiểm soát ở biên thay vì dồn burst xuống Lambda.

---

## 3. Khai báo sử dụng công cụ AI cá nhân
* **Công cụ sử dụng:** Gemini / ChatGPT.
* **Nội dung hỗ trợ:** Giải thích lý thuyết thiết lập EC2 Load Generator, hướng dẫn lệnh SSH kết nối instance, cấu hình `ulimit -n` và cài đặt `k6`.
* **Tự kiểm chứng:** Tự khởi tạo EC2 `t3.large` (`us-east-1`), tự SSH và chạy trực tiếp kịch bản `spike10k`, đối chiếu từng chỉ số trong `k6_report_spike10k.csv` và `k6_10k.log` với biểu đồ CloudWatch (`cw-loadtest-spike10k.png`) và email SNS (`sns-email-spike10k.png`).
