# Integration Testing (Cloud)

This guide shows how to run integration tests against **real cloud services** in an isolated sandbox account. The tests cover behavior that local emulators cannot cover, such as DynamoDB Streams, IAM policies, S3 versioning, and real network latency. Both tiers run the same test code. Only the environment variables change.

## On This Page

- [Terminology](#terminology)
- [Architecture](#architecture)
- [Setup Steps](#setup-steps)
  - [1. AWS Sandbox Account](#_1-aws-sandbox-account)
  - [2. IAM Unit-Tester User](#_2-iam-unit-tester-user)
  - [3. Store Credentials](#_3-store-credentials)
  - [4. Environment File](#_4-environment-file)
  - [5. Run Tests](#_5-run-tests)
- [Safety Rules](#safety-rules)
- [Per-Module Documentation](#per-module-documentation)
- [When to Run Integration Tests](#when-to-run-integration-tests)
- [Further Reading](#further-reading)

---
## Terminology

| Term | Meaning |
|---|---|
| **Emulated integration testing** | Tests against local emulators (DynamoDB Local, Garage, etc.) via Docker |
| **Integration testing** | Tests against real cloud services in an isolated non-production (sandbox) AWS account |

Both are forms of integration testing. The key difference is whether the external service is emulated locally or real.

## Architecture

```
Developer Machine                        AWS Sandbox Account
┌──────────────────┐                     ┌───────────────────────────────┐
│ source init-env.sh│                     │  IAM: unit-tester             │
│ (select integration)│                     │    - test_* tables only       │
│                   │ ─── AWS SDK ──────> │    - test_* buckets only      │
│ cd _test          │                     │    - test_* queues only       │
│ npm test          │                     │                               │
└──────────────────┘                     │  Resources (test_ prefix):    │
                                         │    - DynamoDB: test_crud       │
                                         │    - S3: test-uploads          │
                                         │    - SQS: test_actions         │
                                         └───────────────────────────────┘
```

## Setup Steps

### 1. AWS Sandbox Account

Follow the AWS account setup runbook in `ops/01-cloud-provider/aws-account-setup.md` of the JS reference application to create a sandbox AWS account. This should be a separate account from production (or at minimum, a separate region with resource isolation).

### 2. IAM Unit-Tester User

Create a dedicated IAM user for running tests. This user must have **minimal permissions** - only access to resources prefixed with `test_`.

Example IAM policy for DynamoDB testing:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "dynamodb:GetItem",
        "dynamodb:PutItem",
        "dynamodb:UpdateItem",
        "dynamodb:DeleteItem",
        "dynamodb:Query",
        "dynamodb:Scan",
        "dynamodb:BatchGetItem",
        "dynamodb:BatchWriteItem",
        "dynamodb:CreateTable",
        "dynamodb:DeleteTable",
        "dynamodb:DescribeTable",
        "dynamodb:ListTables"
      ],
      "Resource": "arn:aws:dynamodb:*:*:table/test_*"
    }
  ]
}
```

**Naming convention:** `unit-tester-{service}` (e.g., `unit-tester-dynamodb`)

See the IAM setup runbook in `ops/05-identity-access/aws-iam-setup.md` of the JS reference application for detailed IAM setup.

### 3. Store Credentials

Store the IAM access key in `__dev__/secrets.json` through the secrets helper ([Layer 3 - Secrets](../../principles/operations-documentation.md#layer-3-secrets-dev-secrets-json)). The `set` command reads each value from the terminal with no echo:

```bash
# Cwd = the workspace root
python3 codebase-superloom/.devin/secrets/secrets-helper.py set aws.sandbox.unit_tester_dynamodb.access_key_id
python3 codebase-superloom/.devin/secrets/secrets-helper.py set aws.sandbox.unit_tester_dynamodb.secret_access_key
```

The file is outside every repository. Never commit credentials.

### 4. Environment File

Create `__dev__/.env.integration` with:

```
AWS_ACCESS_KEY_ID=[SECRET: aws.sandbox.unit_tester_dynamodb.access_key_id]
AWS_SECRET_ACCESS_KEY=[SECRET: aws.sandbox.unit_tester_dynamodb.secret_access_key]
AWS_REGION=ap-south-1
```

Do **not** set `DYNAMODB_ENDPOINT` - the SDK uses real AWS endpoints when no endpoint is specified.

### 5. Run Tests

```bash
source init-env.sh    # Select 'integration'
# Then from the module's _test/ directory
npm install
npm test
```

## Safety Rules

- **Resource prefix:** All test resources must use `test_` prefix
- **IAM restriction:** Unit-tester user can only access `test_*` resources
- **Cleanup:** Tests should clean up after themselves (delete test data)
- **Cost awareness:** Integration testing against real cloud may incur small charges
- **No CI/CD:** Integration tests are developer-triggered only - never in CI pipelines
- **No production data:** Sandbox accounts must never contain production data

## Per-Module Documentation

Each service-dependent module documents its specific integration testing setup in:

```
_test/ops/01-integration-testing/{vendor-service-integration-setup.md}
```

This includes:
- Specific IAM policy for that service
- How to create test resources
- Environment variables needed
- Verification steps

## When to Run Integration Tests

- **Before major version releases** - validates real cloud behavior
- **After cloud-specific changes** - IAM, encryption, streams, TTL
- **Optional for patches** - if emulated tests cover the change
- **Not required for CI/CD** - emulated tests gate publishing

## Further Reading

- [Module Testing](module-testing.md) - the emulated tier and CI/CD setup
- [Testing Strategy](testing-strategy.md) - directory layout and the test loader pattern
- [Architectural Philosophy](project-structure.md#environment-strategy) - dev vs integration environments
