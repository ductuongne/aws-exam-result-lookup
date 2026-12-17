# Nhật ký công việc cá nhân — Tuần 2
- **Thành viên:** Nông Đức Tường — **MSSV:** `24110376` — **User GitHub:** `ductuongne`
- **Đề tài:** Exam results lookup system for sudden traffic spikes (Group: Domain Apps)
- **Phạm vi phụ trách Tuần 2:** Nạp 100.000 bản ghi lên DynamoDB, lập trình Lambda Look-aside Cache (`src/lookup-lambda/`) và kiểm thử tra cứu thực tế.
- **Thời gian thực hiện:** `12/12/2026` – `18/12/2026` | **Tổng thời lượng:** `8.5 giờ`.

---

## 1. Bảng theo dõi công việc theo ngày 

| Ngày | Hạng mục công việc thực hiện | Nhánh / Commit | Sản phẩm / Bằng chứng | Thời lượng |
| :---: | :--- | :--- | :--- | :---: |
| **Ngày 1**<br>*(12/12)* | Tạo nhánh `feat/lambda-lookup-core`, chạy `data/scripts/import_dynamodb.py` nạp 100.000 bản ghi vào bảng `ExamResults` và xác thực số lượng trên AWS Console. | `feat/lambda-lookup-core` | `evidence/week-2/script-nap-100k.png`<br>`evidence/week-2/aws-db-item.png` | `3.0h` |
| **Ngày 2**<br>*(14/12)* | Lập trình các module Lambda (`config.py`, `repository.py`, `cache.py`, `service.py`, `app.py`), deploy lên AWS, kiểm thử qua Lambda Console, kiểm thử trên trình duyệt qua url api`. | `feat/lambda-lookup-core` | `src/lookup-lambda/*.py`<br>`evidence/week-2/lambda-hit-miss.png` <br> `evidence/week-2/lambda.png` | `3.5h` |
| **Ngày 3**<br>*(17/12)* | Tạo nhánh `docs/week-2-worklog`, hoàn thiện nhật ký cá nhân, kê khai công cụ AI và tổng hợp báo cáo Tuần 2 nộp lên website. | `docs/week-2-worklog` | `docs/worklog/week-2-tuong.md`<br>Báo cáo Tuần 2 | `2.0h` |
---

## 2. Khó khăn gặp phải & Cách khắc phục
- **Lỗi `ProvisionedThroughputExceededException` và tốc độ chậm khi nạp 100000 bản ghi:** Bảng `ExamResults` để mặc định `5 WCU` nên `import_dynamodb.py` bị throttle khi nạp hàng loạt, đồng thời chạy 1 luồng tuần tự 4000 batch từ Việt Nam sang `us-east-1` tiêu tốn quá nhiều thời gian. 
- **Cách xử lý:** Nâng tạm `WriteCapacityUnits` lên `300` bằng AWS CLI trong lúc nạp rồi hạ về `5` ngay sau khi xong, nâng cấp `data/scripts/import_dynamodb.py` chạy song song 8 luồng.
---

## 3. Khai báo sử dụng công cụ AI cá nhân
- **Công cụ sử dụng:** Gemini 4 Hydrogen.
- **Nội dung hỗ trợ:** Hỗ trợ cấu trúc hóa các module Python của Lambda và khung trình bày nhật ký công việc Tuần 2.
- **Tự kiểm chứng:** Tự rà soát logic từng nhánh xử lý, deploy trực tiếp lên AWS Learner Lab, kiểm thử bằng Lambda Test Event và gọi trực tiếp URL API Gateway trên trình duyệt (`HIT`, `MISS`, `400`, `404`).
