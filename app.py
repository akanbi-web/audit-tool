import streamlit as st
import pandas as pd
import re
import io
from datetime import datetime

# 1. Professional UI Setup
st.set_page_config(page_title="CBN Audit Portal", page_icon="🏦", layout="centered")

st.title("🏦 CBN CSAT Audit Log Parser")
st.markdown("---")
st.info("🎯 **Official Tool for Automated Log Reporting (v2.4.1 Stable)**")
st.write("Upload your raw server `auth.log` or `.txt` file below to generate the Excel report.")

# 2. File Upload Widget
uploaded_file = st.file_uploader("📤 Select Server Log File", type=["log", "txt"])

if uploaded_file is not None:
    with st.spinner('Processing logs for CBN Compliance...'):
        # Read the file
        content = uploaded_file.read().decode('utf-8', errors='ignore')
        lines = content.splitlines()

        failed_attempts = []
        privileged_access = []

        # Your Logic (Optimized)
        failed_pattern = re.compile(r'(Failed password|authentication failure|Failed login|invalid user).*?from\s+([\d.]+)', re.IGNORECASE)
        priv_pattern = re.compile(r'(sudo|root|admin|privileged).*?(session opened|accepted|command executed|login)', re.IGNORECASE)

        for line in lines:
            # Failed logins
            failed_match = failed_pattern.search(line)
            if failed_match:
                ip = failed_match.group(2)
                timestamp = line[:15] if len(line) > 15 else "Unknown"
                failed_attempts.append({"Timestamp": timestamp, "IP_Address": ip, "Event_Type": "Failed_Login"})

            # Privileged access
            priv_match = priv_pattern.search(line)
            if priv_match:
                timestamp = line[:15] if len(line) > 15 else "Unknown"
                privileged_access.append({"Timestamp": timestamp, "Event_Type": "Privileged_Access"})

        # Create DataFrames
        df_failed = pd.DataFrame(failed_attempts)
        df_priv = pd.DataFrame(privileged_access)

        # CBN Summary Metrics
        summary = {
            "Metric": [
                "Total Failed Login Attempts",
                "Unique IPs with Failed Attempts",
                "Total Privileged Access Events",
                "Total Lines Processed",
                "Report Generated On"
            ],
            "Value": [
                len(df_failed),
                df_failed["IP_Address"].nunique() if not df_failed.empty else 0,
                len(df_priv),
                len(lines),
                datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            ]
        }
        df_summary = pd.DataFrame(summary)

        # Show a preview to the user
        st.success("✅ Analysis Complete!")
        col1, col2, col3 = st.columns(3)
        col1.metric("Failed Logins", len(df_failed))
        col2.metric("Privileged Events", len(df_priv))
        col3.metric("Bad IPs", summary["Value"][1])

        # 3. Create Excel in Memory
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df_summary.to_excel(writer, sheet_name="CSAT_Summary", index=False)
            if not df_failed.empty:
                df_failed.to_excel(writer, sheet_name="Failed_Logins_Detail", index=False)
            if not df_priv.empty:
                df_priv.to_excel(writer, sheet_name="Privileged_Access_Detail", index=False)
        
        processed_data = output.getvalue()

        # 4. Professional Download Button
        st.download_button(
            label="📥 Download Official Excel Report",
            data=processed_data,
            file_name=f"CBN_Audit_Report_{datetime.now().strftime('%d_%m_%Y')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

st.markdown("---")
st.caption("🔒 **Security Note:** Data is processed in temporary RAM. No files are stored or cached on our servers.")
