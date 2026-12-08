# AGENTS.md — High-Throughput Exam Result Lookup System on AWS

## 1. Project & Language Convention
- **System:** Serverless exam result lookup on AWS handling 10,000 concurrent users (CCU) with `ReservedConcurrentExecutions: 10`.
- **Team:** 2 members.
- **Time**: 4-week timeline.
- **Languages:** Communicate and write documentation/reports in **Vietnamese**; write code, identifiers, IaC templates, technical comments, and Git commits in **English**.

## 2. Commands
- **Allowed (Local & CloudShell):**
  - `sam validate --template iac/template.yaml` and `sam build --template iac/template.yaml`.
  - `python3 -m py_compile src/lookup-lambda/*.py data/scripts/*.py`.
  - `aws sts get-caller-identity && date -u && aws configure get region` (for CLI evidence)
- **Require Explicit User Approval:**
  - `sam deploy` / `sam delete` (provisions or destroys paid AWS resources).
  - Running `data/scripts/import_dynamodb.py` or `tests/load-test/` against live AWS endpoints.
  - Adding new Python/JS dependencies to `requirements.txt`.
- **Banned:**
  - Provisioning NAT Gateways, multi-node ElastiCache clusters, or `AWS::IAM::Role` / `AWS::IAM::User`.
  - Deploying outside `us-east-1` or `us-west-2`.

## 3. Stack & AWS Learner Lab Guardrails
- **IaC:** AWS SAM / CloudFormation (`iac/template.yaml`).
- **Backend:** Python 3.12 (`boto3`, `redis`) in `src/lookup-lambda/`.
- **Data:** DynamoDB table `ExamResults` (Partition Key: `mssv` String, 100,000 records, schema: `mssv` + subject scores only).
- **IAM:** Always attach existing `!Sub arn:aws:iam::${AWS::AccountId}:role/LabRole`.
- **Compute Limits:** Lambda `ReservedConcurrentExecutions: 10`; EC2 load-test nodes `t3.nano`–`t3.large` (max 9 instances, max 32 vCPUs total).
- **Tagging:** Every taggable resource MUST include `Project=ExamLookup` and `Owner=<MemberName>`.

## 4. Do Not
- Never hardcode AWS credentials, Redis endpoints, or table names; read from environment variables (`REDIS_HOST`, `TABLE_NAME`).
- Never commit `.env`, `*.pem`, raw 100k CSV files, `mssv_list.txt`, or `.aws-sam/` (keep only `data/sample/sample_scores.csv`).
- Never bundle heavy data/test libraries (`pandas`, `locust`) into `src/lookup-lambda/requirements.txt`.
- Never fabricate benchmark metrics (p50/p95/p99), CloudWatch screenshots, or billing figures.

## 5. Workflow & Mandatory Domain Docs
- **Small edits:** Execute directly, run syntax/template validation, and report changed files concisely.
- **Structural or IaC changes:** Present a brief file-change plan first and wait for confirmation before editing.
- **MANDATORY — Read the relevant `.agents/` file before modifying that domain:**
  - Project scope, 4 advanced requirements & 4-week milestones: `.agents/plan-summary.md`
  - AWS SAM template, VPC, ElastiCache, CloudWatch/SNS & 24h cost rules: `.agents/rules/iac-aws.md`
  - Lambda Look-aside cache logic & DynamoDB batch import scripts: `.agents/rules/backend-python.md`
  - 10,000 CCU load testing (k6/Locust) & 2 RCU throttling simulation: `.agents/rules/load-testing.md`