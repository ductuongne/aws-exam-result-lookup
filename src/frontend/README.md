# Frontend — Tra Cứu Điểm Thi

Giao diện web tĩnh (HTML/CSS/JS thuần) gọi `GET /results?mssv=...`, hiển thị bảng điểm 9 môn, badge & pipeline 3 tầng (`API_GW_HIT` / `REDIS_HIT` / `DYNAMODB_MISS`) và xử lý lỗi `404` / `429` / `5xx`.

## Cấu trúc

- `index.html`, `style.css`, `app.js`: giao diện & logic tra cứu.
- `config.example.js`: mẫu cấu hình `window.APP_CONFIG.API_URL`.
- `config.js`: file runtime chứa `ApiInvokeUrl` thật (không commit lên Git).

## Chạy local

Copy `config.example.js` thành `config.js`, điền `ApiInvokeUrl` rồi mở `index.html` trên trình duyệt.

## Triển khai S3 Static Website

> Tạo **1 S3 bucket riêng** cho UI (không dùng chung với bucket SAM hoặc bucket dữ liệu raw).

### 1. Tạo bucket & bật Static Website (làm 1 lần)

```powershell
$BUCKET = "exam-lookup-ui-thinh-tuong-2026"

aws s3 mb "s3://$BUCKET" --region us-east-1
aws s3api put-bucket-tagging --bucket $BUCKET --tagging "TagSet=[{Key=Project,Value=ExamLookup},{Key=Owner,Value=Thinh-Tuong}]"
aws s3api put-public-access-block --bucket $BUCKET --public-access-block-configuration "BlockPublicAcls=false,IgnorePublicAcls=false,BlockPublicPolicy=false,RestrictPublicBuckets=false"
aws s3 website "s3://$BUCKET" --index-document index.html

@"
{
  "Version": "2012-10-17",
  "Statement": [{
    "Sid": "PublicReadGetObject",
    "Effect": "Allow",
    "Principal": "*",
    "Action": "s3:GetObject",
    "Resource": "arn:aws:s3:::$BUCKET/*"
  }]
}
"@ | Out-File -Encoding ascii s3-policy.json
aws s3api put-bucket-policy --bucket $BUCKET --policy file://s3-policy.json
Remove-Item s3-policy.json
```

### 2. Sinh `config.js` & đẩy code lên S3

```powershell
$url = aws cloudformation describe-stacks --stack-name exam-lookup --region us-east-1 --query "Stacks[0].Outputs[?OutputKey=='ApiInvokeUrl'].OutputValue" --output text
"window.APP_CONFIG = { API_URL: '$url' };" | Out-File -Encoding utf8 src/frontend/config.js

aws s3 sync src/frontend/ "s3://$BUCKET/" --exclude "config.example.js" --exclude "README.md" --exclude "preview-mock.html" --delete --region us-east-1
```

Truy cập: `http://<BUCKET>.s3-website-us-east-1.amazonaws.com`

## Dọn dẹp

```powershell
aws s3 rb "s3://$BUCKET" --force --region us-east-1
```
