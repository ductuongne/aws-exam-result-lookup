# Nhật ký công việc cá nhân — Tuần 3
- **Thành viên:** Nguyễn Phước Thịnh — **MSSV:** `24110339` — **Git:** `thingdaguy`
- **Đề tài:** Exam results lookup system for sudden traffic spikes (Group: Domain Apps)
- **Phạm vi phụ trách Tuần 3:** Hạ tầng giám sát & cảnh báo tự động (CloudWatch Dashboard `p50/p95/p99`, 4 CloudWatch Alarms, SNS `AlertTopic`), đồng bộ & triển khai AWS SAM IaC, phối hợp kiểm tra load test và rà soát Capacity Report.
- **Thời gian thực hiện:** `20/12/2026` – `24/12/2026` | **Tổng thời lượng:** `9.0 giờ`

---

## 1. Bảng theo dõi công việc theo ngày (Daily Worklog)

| Ngày | Hạng mục công việc thực hiện | Nhánh / Commit | Sản phẩm / Bằng chứng | Thời lượng |
| :---: | :--- | :--- | :--- | :---: |
| **Ngày 1**<br>*(20/12)* | Tiếp nhận nhận xét GVHD sau khi duyệt Tuần 2 (`19/12`); rà soát `iac/template.yaml`, nghiên cứu cấu hình tách 2 `AWS::SNS::Subscription` cho `AlertTopic` và bổ sung chỉ số `p50/p95/p99` cho `ExamLookupDashboard`. | `feat/week3-monitoring-sns` | Thiết kế cập nhật `iac/template.yaml` | `2.0h` |
| **Ngày 2**<br>*(22/12)* | Cập nhật `iac/template.yaml` & `parameters/*.json`, dọn tài nguyên tạo tay Tuần 2 (giữ nguyên bảng `ExamResults` 100.000 dòng), cài AWS CLI v2 / SAM CLI / Python 3.13, chạy `sam validate`/`sam build`/`sam deploy` (`CreateDynamoTable=false`), xác nhận email SNS `Confirmed` và merge PR #12. | `feat/week3-monitoring-sns`<br>`7c317697`, `5b259f88` | [`iac/template.yaml`](../../../iac/template.yaml)<br>[`sns-confirmed.png`](../../../evidence/week-3/sns-confirmed.png)<br>[`sns-email-notification.png`](../../../evidence/week-3/sns-email-notification.png)<br>[`sns-confirm-button.png`](../../../evidence/week-3/sns-confirm-button.png)<br>[`sns-subscription-confirmed-page.png`](../../../evidence/week-3/sns-subscription-confirmed-page.png) | `3.0h` |
| **Ngày 3**<br>*(23/12)* | Phối hợp cùng Nông Đức Tường kiểm tra kịch bản `tests/load-test/spike_test.js` (`zipf`, `uniform`, `negative`, `chaos`), rà soát số liệu `tests/loadtest-results/*.csv` và ảnh `ExamLookupDashboard` sau PR #13, #14. | `feat/k6-load-script` (`94fcd353`)<br>`docs/loadtest` (`4daf270f`) | [`tests/load-test/spike_test.js`](../../../tests/load-test/spike_test.js)<br>[`tests/loadtest-results/`](../../../tests/loadtest-results/) | `1.5h` |
| **Ngày 4**<br>*(24/12)* | Đồng bộ stack `exam-lookup` (`CACHE_TTL = 600s`), chụp 4 CloudWatch Alarms; phối hợp Tường rà soát, bổ sung số liệu CSV, link `../../../` và hoàn thiện `capacity-report.md` cùng `worklog-thinh.md`. | `docs/week3-alarms-evidence` (`8fb5296a`)<br>`docs/capacity-report` (`542a1ce`)<br>`docs/week3-worklog` | [`evidence/week-3/cw-alarms-list.png`](../../../evidence/week-3/cw-alarms-list.png)<br>[`docs/reports/week-3/capacity-report.md`](../../../docs/reports/week-3/capacity-report.md)<br>[`docs/worklog/week-3/worklog-thinh.md`](worklog-thinh.md) | `2.5h` |

---

## 2. Khó khăn gặp phải & Cách khắc phục
* **Lệch tài nguyên tạo tay Tuần 2 với SAM Template:** Một số tài nguyên tạo tay từ Tuần 2 (`exam-lookup-api`, `exam-lookup-fn`, `exam-lookup-redis`) khác tên với `iac/template.yaml`, dễ tốn credit Learner Lab nếu chạy song song. **Cách xử lý:** Xóa các tài nguyên tạo tay cũ, chỉ giữ lại bảng DynamoDB `ExamResults` (100.000 bản ghi) và deploy stack SAM với `CreateDynamoTable=false`.

---

## 3. Khai báo sử dụng công cụ AI cá nhân
* **Công cụ sử dụng:** Gemini / ChatGPT.
* **Nội dung hỗ trợ:** Hỗ trợ kiểm tra cú pháp cập nhật `AlertTopic`, 2 `AWS::SNS::Subscription` và widget `p50/p95/p99` trong `iac/template.yaml`.
* **Tự kiểm chứng:** Tự chạy `sam validate`, `sam build`, `sam deploy` trên tài khoản AWS, kiểm tra trực tiếp từng con số trên `tests/loadtest-results/*.csv` và chụp ảnh bằng chứng thực tế.
