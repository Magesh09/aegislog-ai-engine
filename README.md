# AegisLog AI Agent — Intelligent AWS Log Analysis System

---

## Overview

AegisLog AI Agent is an AI-powered log analysis system built on AWS to simplify debugging of Lambda-based applications.

In real-world cloud environments, engineers rely on Amazon CloudWatch logs to investigate failures. These logs are often verbose and difficult to interpret.

This project introduces an AI Agent powered by Amazon Bedrock that:

- Automatically reads Lambda logs
- Detects multiple errors in a single execution
- Explains root causes
- Suggests actionable fixes
- Classifies severity of issues

Note: The UI is intentionally minimal (Streamlit) and used only for demonstration.  
The primary focus is on AWS integration and AI-driven analysis.

---

## Objective

- Automate AWS Lambda log analysis
- Reduce manual debugging effort
- Detect multiple failures from logs
- Provide structured and readable insights
- Demonstrate real-world use of AI in DevOps

---

## Architecture

Streamlit UI -> AI Analyzer Lambda -> CloudWatch Logs -> Log Processing Layer -> Amazon Bedrock (Nova AI Agent) -> Structured Insights -> UI Display

---

## Tech Stack

### AWS Services

- AWS Lambda
- Amazon CloudWatch Logs
- Amazon Bedrock (Nova Model)
- AWS IAM

### Application Layer

- Python (Boto3)
- Streamlit

---

## Error Simulation

A test Lambda function is used to simulate real-world failures:

- Missing input key
- Division by zero
- Timeout scenario

---

## Test Lambda Code

```python
# Test Lambda: Generates multiple errors

import json
import traceback
import time

def lambda_handler(event, context):

    errors = []

    try:
        user = event["user_id"]
    except Exception as e:
        errors.append({
            "error": "Missing user_id",
            "details": str(e),
            "trace": traceback.format_exc()
        })

    try:
        result = 10 / 0
    except Exception as e:
        errors.append({
            "error": "Division by zero",
            "details": str(e),
            "trace": traceback.format_exc()
        })

    try:
        time.sleep(2)
        raise Exception("Simulated timeout delay")
    except Exception as e:
        errors.append({
            "error": "Timeout simulation",
            "details": str(e),
            "trace": traceback.format_exc()
        })

    for err in errors:
        print(json.dumps(err))

    return {
        "statusCode": 200,
        "body": json.dumps(errors)
    }
```

---

## CloudWatch Logs

![CloudWatch Screenshot](images/CloudWatchLogs.png)

---

## Log Processing

CloudWatch logs contain multiple types of entries:

- System logs (START, END, REPORT)
- Application logs
- Error logs

### Processing Strategy

- Extract only structured JSON logs using regex
- Ignore unnecessary system logs
- Prepare clean error data for AI processing

---

## AI Agent Integration (Amazon Bedrock)

The intelligence layer is powered by Amazon Bedrock (Nova Micro model).

### Responsibilities

- Analyze all detected errors
- Identify root causes
- Suggest actionable fixes
- Classify severity levels

---

## AI Lambda Code

```python
# aegislog-ai-engine Lambda code

import json
import boto3
import re

logs_client = boto3.client('logs')
bedrock = boto3.client('bedrock-runtime', region_name='us-east-1')

def extract_text(resp):
    try:
        return resp['output']['message']['content'][0]['text']
    except:
        return json.dumps(resp)

def lambda_handler(event, context):

    log_group = event.get("log_group")

    streams = logs_client.describe_log_streams(
        logGroupName=log_group,
        orderBy='LastEventTime',
        descending=True,
        limit=1
    )

    if not streams['logStreams']:
        return {"statusCode": 200, "body": json.dumps({"errors": []})}

    log_stream = streams['logStreams'][0]['logStreamName']

    events = logs_client.get_log_events(
        logGroupName=log_group,
        logStreamName=log_stream,
        startFromHead=False
    )

    logs = events['events'][-50:]

    parsed_errors = []

    for log in logs:
        message = log.get("message", "").strip()

        json_match = re.search(r"\{.*\}", message)

        if json_match:
            try:
                parsed_errors.append(json.loads(json_match.group()))
            except:
                continue

    if not parsed_errors:
        return {"statusCode": 200, "body": json.dumps({"errors": []})}

    prompt = f'''
You are an AWS expert.

Analyze ALL errors from the logs below.

Logs:
{json.dumps(parsed_errors, indent=2)}

Return ONLY JSON with:
title, issue, root_cause, recommended_action, severity
'''

    response = bedrock.invoke_model(
        modelId="amazon.nova-micro-v1:0",
        body=json.dumps({
            "messages": [
                {
                    "role": "user",
                    "content": [{"text": prompt}]
                }
            ],
            "inferenceConfig": {
                "maxTokens": 800,
                "temperature": 0.2
            }
        })
    )

    response_body = json.loads(response['body'].read())

    return {
        "statusCode": 200,
        "body": json.dumps(response_body)
    }
```

---

## UI Layer (Streamlit)

A simple interface for triggering AI-based log analysis.

Flow:

- Input CloudWatch log group
- Trigger analysis
- Display structured AI response

---

## Streamlit Code

```python
import streamlit as st
import boto3
import json

st.set_page_config(page_title="AegisLog AI", layout="wide")

st.title("AegisLog AI Agent")
st.caption("AI-powered AWS Lambda log investigation")

log_group = st.text_input("Enter Log Group Name")

if st.button("Run AI Investigation"):

    with st.spinner("Analyzing logs..."):

        lambda_client = boto3.client("lambda", region_name="us-east-1")

        response = lambda_client.invoke(
            FunctionName="aegislog-ai-engine",
            InvocationType="RequestResponse",
            Payload=json.dumps({"log_group": log_group})
        )

        result = json.loads(response["Payload"].read())

        st.write(result)
```

---

## UI Screenshots

![UI Screenshot1](images/UI_1.png)

![UI Screenshot2](images/UI_2.png)

---

## Final Output Screenshots

![Output1 Screenshot](images/Output_1.png)

![Output2 Screenshot](images/Output_2.png)

---

## End-to-End Flow

- User enters log group name
- UI invokes Lambda
- Lambda fetches logs
- Logs are processed
- Sent to Bedrock AI
- AI analyzes errors
- Response returned
- UI displays insights

---

## Cost Optimization

- AWS Lambda: Free tier
- CloudWatch Logs: Minimal
- Amazon Bedrock: Pay-per-use

- Uses Nova Micro model
- Optimized token usage

---

## Use Cases

- Production debugging
- DevOps automation
- Log monitoring
- Root cause analysis

---

## Conclusion

AegisLog AI Agent transforms raw logs into meaningful insights using AI.

- Faster debugging
- Reduced manual effort
- Improved productivity

---

## Future Enhancements

- EventBridge automation
- Slack alerts
- Dashboard analytics
- Multi-service support

---

## Author

Magesh N
