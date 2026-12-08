# Rules: AWS Infrastructure as Code (`iac/`)

- **Template Format:** Use AWS SAM (`Transform: AWS::Serverless-2016-10-31`) in `iac/template.yaml`.
- **VPC & Networking:**
  - Attach Lambda to VPC subnets so it can reach ElastiCache Redis on port `6379`.
  - Provision a free **Gateway VPC Endpoint** (`com.amazonaws.us-east-1.dynamodb`) attached to the VPC Route Table so Lambda reaches DynamoDB without a NAT Gateway.
  - Restrict `Exam-Redis-SG` inbound TCP `6379` exclusively to `Exam-Lambda-SG`.
- **Cost & Cleanup Safety:**
  - API Gateway Stage cache (`0.5 GB`) and ElastiCache (`cache.t3.micro`) bill hourly even when idle. Include parameterized toggles (e.g., `EnableApiCache: true/false`) in `iac/parameters/` to support 24h cost-optimization modeling and teardown.
- **CloudWatch Alarms:** Define explicit `AWS::CloudWatch::Alarm` resources for API Gateway `4XXError`, API Gateway `5XXError`, Lambda `Throttles`, and DynamoDB `ReadThrottleEvents` pointing to an `AWS::SNS::Topic`.