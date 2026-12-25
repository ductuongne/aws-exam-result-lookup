# Nhật ký công việc cá nhân — Tuần 3
- **Thành viên:** Nông Đức Tường — **MSSV:** `24110376` — **User GitHub:** `ductuongne`
- **Đề tài:** Exam results lookup system for sudden traffic spikes (Group: Domain Apps)
- **Phạm vi phụ trách Tuần 3:** Sửa nhãn giờ UTC Tuần 2, viết script Load Test phân phối Zipf 80/20 (k6), kiểm thử chịu lỗi `2 RCU` (Blast Radius) và phân tích số liệu cho Capacity Report.
- **Thời gian thực hiện:** `19/12/2026` – `25/12/2026` | **Tổng thời lượng:** `9 giờ`.

---

## 1. Bảng theo dõi công việc theo ngày

| Ngày | Hạng mục công việc thực hiện | Nhánh / Commit | Sản phẩm / Bằng chứng | Thời lượng |
| :---: | :--- | :--- | :--- | :---: |
| **Ngày 1**<br>*(21/12)* | Sửa nhãn giờ UTC sang UTC+7 trong báo cáo đo Tuần 2. | `docs/fix-week2-utc-timestamp`<br>[`1edd6ba7`](https://github.com/ductuongne/aws-exam-result-lookup/commit/1edd6ba7) | `docs/reports/week-2/CLCO332779_01UTExMC_BaoCaoTuan2_Thinh_Tuong.md` | `30 phút` |
| **Ngày 2**<br>*(22/12)* | Đối chiếu dashboard CloudWatch/SNS do Thịnh cấu hình để chuẩn bị chỉ số cần đo khi chạy tải. | — | — | `30 phút` |
| **Ngày 3**<br>*(23/12)* | Viết script k6 cho các kịch bản Zipf, Uniform, Negative, Chaos; xuất p50/p95/p99, RPS, tỷ lệ lỗi. | `feat/k6-load-script`<br>[`94fcd353`](https://github.com/ductuongne/aws-exam-result-lookup/commit/94fcd353) | `tests/load-test/spike_test.js` | `2.0 giờ` |
| **Ngày 3**<br>*(23/12)* | Chạy 4 kịch bản, lưu ảnh k6 và CloudWatch. | `docs/loadtest`<br>[`7ffcf80f`](https://github.com/ductuongne/aws-exam-result-lookup/commit/7ffcf80f), [`c982234d`](https://github.com/ductuongne/aws-exam-result-lookup/commit/c982234d), [`ccc4436f`](https://github.com/ductuongne/aws-exam-result-lookup/commit/ccc4436f), [`7b49e4b2`](https://github.com/ductuongne/aws-exam-result-lookup/commit/7b49e4b2), [`94459b36`](https://github.com/ductuongne/aws-exam-result-lookup/commit/94459b36), [`1bac475f`](https://github.com/ductuongne/aws-exam-result-lookup/commit/1bac475f) | `tests/loadtest-results/`<br>`evidence/week-3/k6-loadtest-*.png`<br>`evidence/week-3/cw-loadtest-*.png` | `2.0 giờ` |
| **Ngày 4**<br>*(24/12)* | Phối hợp với Thịnh phân tích số liệu k6 và CloudWatch sau đó viết phân tích và báo cáo trong `capacity-report.md`. | | `docs/reports/capacity-report.md` | `3.0 giờ` |
| **Ngày 5**<br>*(25/12)* | Hoàn tiện `worklog` cá nhân | `week3-worklog-dtuong` | `docs\worklog\week-3\worklog-tuong.md` | `1 giờ` |

---

## 2. Khó khăn gặp phải & Cách khắc phục
- **Cache TTL `300s` quá ngắn so với thời gian chạy test:** key nóng hết hạn giữa chừng nên Cache Hit của kịch bản Zipf thấp hơn thực tế.
- **Cách xử lý:** nâng TTL lên `600s` (`7ffcf80f`) rồi chạy lại.

---

## 3. Khai báo sử dụng công cụ AI cá nhân
- **Công cụ sử dụng:** Gemini 4 Hydrogen.
- **Nội dung hỗ trợ:** Hỗ trợ cấu trúc script k6 cho các kịch bản tải và khung trình bày nhật ký công việc Tuần 3.
- **Tự kiểm chứng:** Kiểm tra lại các kịch bản kiểm thử, tự chạy k6 trên AWS, đối chiếu kết quả với ảnh CloudWatch và kiểm tra hash commit bằng `git log`.

