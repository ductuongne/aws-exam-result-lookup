# Nhật ký công việc cá nhân — Tuần 4
- **Thành viên:** Nông Đức Tường — **MSSV:** `24110376` — **User GitHub:** `ductuongne`
- **Đề tài:** Exam results lookup system for sudden traffic spikes (Group: Domain Apps)
- **Phạm vi phụ trách Tuần 4:** CORS & UI tra cứu điểm trên S3 Static Website, phân tích chi phí 24 giờ sau công bố điểm, phối hợp quay video demo, chốt báo cáo tổng kết.
- **Thời gian thực hiện:** `26/12/2026` – `01/01/2027` | **Tổng thời lượng:** `9.5 giờ`.

---

## 1. Bảng theo dõi công việc

| Ngày | Hạng mục công việc | Nhánh / Commit | Sản phẩm / Bằng chứng | Thời lượng |
| :---: | :--- | :--- | :--- | :---: |
| **Ngày 4**<br>*(29/12)* | Bổ sung CORS (`Access-Control-Allow-Origin`, `GET`, `OPTIONS`) cho API Gateway và header CORS cho response lỗi, thêm `Retry-After`. Xây giao diện tra cứu (`index.html`, `style.css`, `app.js`, `config.js`) gọi `GET /results?mssv=...`, hiển thị bảng điểm và badge `API_GW_HIT` / `REDIS_HIT` / `DYNAMODB_MISS`. | `feat/week4-lookup-ui`<br>[`a4cb76d1`](https://github.com/ductuongne/aws-exam-result-lookup/commit/a4cb76d1), [`4925d8ea`](https://github.com/ductuongne/aws-exam-result-lookup/commit/4925d8ea), [`eddab701`](https://github.com/ductuongne/aws-exam-result-lookup/commit/eddab701), [`76ddc649`](https://github.com/ductuongne/aws-exam-result-lookup/commit/76ddc649) | `iac/template.yaml`, `frontend/*` | `3.0 giờ` |
| **Ngày 5**<br>*(30/12)* | Triển khai giao diện lên S3 Static Website (`us-east-1`), chụp ảnh minh chứng bucket và giao diện. | `docs/week4-s3-ui-evidence`<br>[`288fa31d`](https://github.com/ductuongne/aws-exam-result-lookup/commit/288fa31d), [`3d3f0c4e`](https://github.com/ductuongne/aws-exam-result-lookup/commit/3d3f0c4e) | `evidence/week-4/s3-static-web.png`, `ui-home.png`, `ui-lookup.png` | `0.5 giờ` |
| **Ngày 6**<br>*(31/12)* | Cập nhật sơ đồ kiến trúc và luồng theo TTL mới (`600s`); cùng Nguyễn Phước Thịnh quay & dựng video demo | `fix/diagrams`<br>[`ee288a29`](https://github.com/ductuongne/aws-exam-result-lookup/commit/ee288a29), [`087a363e`](https://github.com/ductuongne/aws-exam-result-lookup/commit/087a363e) | Video demo: [youtu.be/gNSlgotEmwY](https://youtu.be/gNSlgotEmwY) | `2.0 giờ` |
| **Ngày 7**<br>*(01/01)* | Lập bảng tính chi phí 24 giờ theo giá `us-east-1`. Viết báo cáo: kịch bản thực tế, kịch bản stress, chi phí thực tế Cost Explorer. | `docs/week4-cost-report`<br>[`5bf4271f`](https://github.com/ductuongne/aws-exam-result-lookup/commit/5bf4271f) | `docs/reports/week-4/cost-optimization.md`<br>`evidence/week-4/estimate-calculator.png` | `2.5 giờ` |
| **Ngày 7**<br>*(01/01)* | Rà soát commit hash 8 ký tự trong báo cáo; hoàn thiện worklog và báo cáo tuần. | `docs/week4-final-report` | `docs/worklog/week-4/worklog-tuong.md` | `1.5 giờ` |
---

## 2. Khó khăn gặp phải & Cách khắc phục
- **CORS:** response lỗi (4xx/5xx, `429`) từ Gateway không kèm header CORS nên UI không đọc được lỗi. Đã thêm CORS cho Lambda và Gateway Responses, kèm `Retry-After` (`a4cb76d1`, `eddab701`).
- **Chi phí thực tế cao hơn ước tính 24 giờ:** `$7,82` cho cả đợt, chủ yếu do API GW Cache bật liên tục nhiều ngày. Đã ghi rõ trong báo cáo và dọn tài nguyên bằng `sam delete` sau demo.

---

## 3. Khai báo sử dụng công cụ AI cá nhân
- **Công cụ sử dụng:** Gemini 4 Helium.
- **Nội dung hỗ trợ:** Gợi ý cấu trúc giao diện `frontend/`, khung bảng tính chi phí
- **Tự kiểm chứng:** Đã triển khai lên S3 Static Website (`us-east-1`) và đối chiếu số liệu với báo cáo/video demo.
