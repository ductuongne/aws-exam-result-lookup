# Nhật ký công việc - Tuần 1: Thiết kế Kiến trúc & Nền tảng Hạ tầng

- **Thời gian:** Từ ngày `04/12/2026` đến ngày `11/12/2026`
- **Mục tiêu tuần:** Tìm hiểu cơ chế hoạt động của các dịch vụ AWS liên quan để đánh giá phương án và chốt kiến trúc hệ thống cuối cùng. Dựng kho mã nguồn Git, khởi tạo hạ tầng dịch vụ trên môi trường AWS Learner Lab, đồng thời làm sạch và chuẩn hóa toàn bộ tập dữ liệu 100000 thí sinh.
- **Trạng thái:** Hoàn thành

## 1. Phân công công việc

### Nguyễn Phước Thịnh (MSSV: 24110339) 

| STT | Công việc đã thực hiện | Bằng chứng | Thời lượng |
| :---: | :--- | :--- | :---: |
| 1 | Tìm hiểu các dịch vụ lõi (API Gateway Cache, Lambda Concurrency, ElastiCache, DynamoDB) và giới hạn AWS Learner Lab | `/docs/reports/week-1/week-1.docx` | `2 giờ` |
| 2 | Vẽ sơ đồ kiến trúc hệ thống 4 tầng (luồng Cache Hit, Cache Miss và Throttling) | `architecture/diagrams/system-architecture.png` | `3 giờ` |
| 3 | Kiểm tra quyền `LabRole` trên vùng `us-east-1`, khởi tạo S3 bucket lưu trữ gói triển khai | `evidence/week-1` | `1 giờ 30 phút` |
| 4 | Thiết lập VPC, Security Groups, DynamoDB và ban hành quy ước gắn thẻ (`Project=ExamLookup`) | `evidence/week-1` | `3 giờ` |
| 5 | Viết nội dung trong báo cáo tuần 1 | `/docs/reports/week-1/CLCO332779_01UTExMC_BaoCaoTuan1_Thinh_Tuong.docx` | `2 giờ 30 phút` |

*Tổng thời lượng tuần 1: `12 giờ`*

### Nông Đức Tường (MSSV: 24110376)

| STT | Công việc đã thực hiện | Bằng chứng | Thời lượng |
| :---: | :--- | :--- | :---: |
| 1 | Tìm hiểu các dịch vụ lõi (API Gateway Cache, Lambda Concurrency, ElastiCache, DynamoDB) | `/docs/reports/week-1/week-1.docx` | `2 giờ` |
| 2 | Khởi tạo cấu trúc kho mã nguồn | nhánh `main` commit `c6fb6f3` | `2 giờ` |
| 3 | Vẽ sơ đồ luồng hoạt động | `architecture/flow.md` và `architecture/diagrams/flow-diagram.png` | `2 tiếng 30 phút` |
| 4 | Thiết kế schema bảng `ExamResults` | `architecture/schemas/dynamodb-schema.json` | `1 giờ` |
| 5 | Viết và kiểm thử cục bộ script Python làm sạch dữ liệu, script sinh dữ liệu, script nạp dữ liệu vào DynamoDB , xuất file mẫu `sample_scores.csv` | `data/scripts/clean_data.py` `data/scripts/generate_data.py` `data/scripts/import_dynamodb.py` | `2 tiếng` |
| 6 | Viết nội dung và định dạng báo cáo tuần 1 |  `/docs/reports/week-1/CLCO332779_01UTExMC_BaoCaoTuan1_Thinh_Tuong.docx` | `3 giờ` |

*Tổng thời lượng tuần 1: `12 giờ 30 phút`*

## 2. Kết quả kỹ thuật đạt được
- Chốt thiết kế kiến trúc hệ thống 4 tầng chịu tải đột biến (API Gateway Cache, Lambda giới hạn concurrency, ElastiCache và DynamoDB) cùng schema bảng `ExamResults`.
- Khởi tạo hạ tầng nền tảng trên AWS Learner Lab vùng `us-east-1` (VPC, Security Groups, S3 bucket, DynamoDB).
- Hoàn thiện và kiểm thử cục bộ bộ script Python làm sạch, chuẩn hóa tập dữ liệu 100000 thí sinh.
- Các kết quả đạt được được nhóm trình bày chi tiết trong file báo cáo `CLCO332779_01UTExMC_BaoCaoTuan1_Thinh_Tuong.pdf` tại `/docs/reports/week-1/`

## 3. Bằng chứng triển khai
- **Mã nguồn dự án:** Lưu trữ và quản lý phiên bản trên GitHub tại https://github.com/ductuongne/aws-exam-result-lookup
- **Sơ đồ kiến trúc:** Thiết kế chi tiết các sơ đồ được lưu trong thư mục `architecture/diagrams/`.
- **Minh chứng thực thi:** Toàn bộ lịch sử được commit và ảnh chụp xác nhận cấu hình tuần 1 được lưu tại thư mục `evidence/week-1/`.
- **Báo cáo chi tiết:** Bản tổng hợp chi tiết đầy đủ quy trình thiết kế và kết quả triển khai tại thư mục `docs/reports/week-1/` gồm `CLCO332779_01UTExMC_BaoCaoTuan1_Thinh_Tuong.docx` và `CLCO332779_01UTExMC_BaoCaoTuan1_Thinh_Tuong.pdf` .

## 4. Khó khăn & Kế hoạch tuần 2
- **Khó khăn:** Vì phải sử dụng tài khoản Learner Lab nên không thể đồng bộ chung; nhóm thống nhất dùng chung `LabRole` và nhóm dự định chia sẻ tạm thời `AWS_SESSION_TOKEN` khi phối hợp làm nhóm.
- **Kế hoạch tuần 2:** Nạp đủ 100000 bản ghi lên DynamoDB; triển khai ElastiCache Redis, Lambda tra cứu điểm và cấu hình API Gateway.