# AegisLog AI Agent

**An AI agent that reads AWS logs, finds every error, explains the cause and suggests a fix.**

When a Lambda function fails, the reason is buried in CloudWatch logs. AegisLog reads those logs for you and returns a short report for each error: the issue, root cause, recommended action and severity.

![AegisLog report showing three detected errors](images/Output_1.png)

## Result

I tested it on a function with three planted errors in one run. It found all three.

| Planted error | Root cause given by the agent | Severity |
| :-- | :-- | :-- |
| Missing `user_id` | The `event` dictionary does not contain the `user_id` key | High |
| Division by zero | The code divided by a denominator of zero | High |
| Simulated timeout | An exception was raised on purpose to simulate a delay | Medium |

[See the rest of the report](images/Output_2.png)

## How it works

```mermaid
flowchart LR
    A[Streamlit page] --> B[Analyzer Lambda]
    B --> C[CloudWatch Logs]
    C --> D[Keep only error entries]
    D --> E[Amazon Bedrock<br>Nova Micro]
    E --> F[Cause, fix, severity]
```

1. You enter the name of a CloudWatch log group.
2. The analyzer Lambda reads the last 50 entries from the newest log stream.
3. It keeps the structured error entries and skips system lines such as `START`, `END` and `REPORT`.
4. Amazon Bedrock analyses all the errors together and returns structured JSON.
5. The page shows one clear report per error.

## Files

| File | Purpose |
| :-- | :-- |
| `aegislog-ai-engine` | The analyzer Lambda function |
| `test-failure-function` | A Lambda function that fails on purpose, for testing |
| `app.py` | The Streamlit page |

## Try it

You need an AWS account with access to Amazon Bedrock Nova Micro in `us-east-1`, plus Python 3 and AWS credentials on your computer.

1. Create a Lambda function named `test-failure-function` from the test code and run it once to create logs.
2. Create a Lambda function named `aegislog-ai-engine` from the analyzer code. Allow it to read CloudWatch Logs and call Bedrock.
3. Start the page:

```bash
pip install streamlit boto3
streamlit run app.py
```

4. Enter `/aws/lambda/test-failure-function` and select **Run AI Investigation**.

AWS may charge a small amount for Lambda, CloudWatch and Bedrock use.

## Current limits

- It reads only the newest log stream, up to 50 entries.
- It expects errors to be logged as JSON.
- It has been tested with planted errors, not production logs.

## Next

Version 2 is planned.

---

Built by [Magesh Narayanaswamy](https://github.com/Magesh09) · [LinkedIn](https://www.linkedin.com/in/magesh-n-5a7057235/)
