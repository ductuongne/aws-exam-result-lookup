# Quy ước Git

Tên nhánh, commit message và tiêu đề PR dùng tiếng Anh.

## 1. Nhánh
- `main` (mặc định): bản ổn định, luôn chạy được và sẵn sàng demo. **Cấm push trực tiếp.** Chỉ nhận PR từ nhánh phụ.
- Nhánh phụ (chữ thường, không dấu, nối bằng `-`), luôn tách từ `main` và merge ngược về `main`:
  - `feature/<ten>`: tính năng mới
  - `fix/<ten>`: sửa lỗi
  - `refactor/<ten>`: cấu trúc lại code, không đổi hành vi
  - `docs/<ten>`: tài liệu, báo cáo, sơ đồ
  - `hotfix/<ten>`: sửa gấp khi `main` bị hỏng (cùng quy trình, nhưng review trước)
- Nhánh sống ngắn (tối đa vài ngày) để tránh conflict lớn.

## 2. Commit
- Cú pháp: `<type>(<scope>): <mô tả viết thường, dưới 72 ký tự>`
- `type`: `feat`, `fix`, `refactor`, `style`, `docs`, `perf`, `test`, `chore`.
- `scope` (tùy chọn): `dynamodb`, `lambda`, `apigw`, `cache`, `monitoring`, `iac`, `loadtest`, `report`.
- Ví dụ: `feat(apigw): enable stage cache with 60s ttl`, `fix(lambda): handle missing student id`.
- Mỗi commit chỉ làm một việc. Không viết message mơ hồ (`update`, `fix bug`, `done`, `fix all`...).

## 3. Quy trình làm việc
1. Đồng bộ `main`: `git checkout main && git pull origin main`
2. Tạo nhánh mới: `git checkout -b feature/ten-tinh-nang`
3. Code, commit nhỏ và thường xuyên.
4. Kiểm tra cục bộ trước khi push.
5. Push nhánh (`git push -u origin <ten-nhanh>`) và mở Pull Request vào `main`.
6. Thành viên còn lại review và approve, sau đó merge (squash hoặc merge commit, thống nhất một kiểu và dùng nhất quán).

- **KHÔNG** merge `main` vào nhánh của người khác rồi push lên nhánh đó.
- **KHÔNG** push thẳng lên `main`, trừ thay đổi rất nhỏ (lỗi chính tả, README) đã được cả hai đồng ý.
- **KHÔNG** force-push (`--force`) lên `main`.

## 4. Xử lý Conflict
1. Kéo `main` mới nhất rồi merge vào nhánh đang làm: `git checkout <nhanh-cua-ban> && git merge main`
2. Sửa conflict cẩn thận, đảm bảo không còn các dấu `<<<<<<<`, `=======`, `>>>>>>>`.
3. Test lại, commit phần merge rồi push.