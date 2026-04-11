# AegisLog UI (FINAL)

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

        if result.get("statusCode") == 200:

            data = json.loads(result.get("body", "{}"))
            errors = data.get("errors", [])

            if not errors:
                st.warning("No errors found.")
            else:
                st.subheader("AI Investigation Report")
                st.write(f"Total Errors Detected: {len(errors)}")

                for i, err in enumerate(errors, 1):

                    severity = err.get("severity", "low").lower()

                    color = {
                        "high": "red",
                        "medium": "orange",
                        "low": "green"
                    }.get(severity, "gray")

                    st.markdown(f"""
### 🔹 Error {i}: {err.get("title")}

**Issue:**  
{err.get("issue")}

**Root Cause:**  
{err.get("root_cause")}

**Recommended Action:**  
{err.get("recommended_action")}

**Severity:** <span style="color:{color}; font-weight:bold">{severity.upper()}</span>

---
""", unsafe_allow_html=True)

        else:
            st.error(result.get("body"))
