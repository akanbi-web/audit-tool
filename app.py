import streamlit as st
import pandas as pd
import re
import io
from datetime import datetime

# 1. Page Config & Professional Branding
st.set_page_config(page_title="CBN Audit Portal | Akanbi Consulting", page_icon="🏦")
st.title("🏦 CBN CSAT Audit Log Parser")
st.markdown("---")
st.info("🎯 **Official Tool for Automated Log Reporting (v2.4.1 Stable)**")
st.write("Upload your raw server `auth.log` or `.txt` file below to generate the Excel report.")

# 2. File Upload Widget
uploaded_file = st.file_uploader("📤 Select Server Log File for Analysis", type=["log", "txt"])

if uploaded_file is not None:
    with st.spinner('Analyzing logs for CBN Compliance...'):
        content = uploaded_file.read().decode('utf-8', errors='ignore')
        lines = content.splitlines()

        failed_attempts = []
        privileged_access = []

        # Professional Parsing Logic
        failed_pattern = re.compile(r'(Failed password|authentication failure|Failed login|invalid user).*?from\s+([\d.]+)', re.IGNORECASE)
        priv_pattern = re.compile(r'(sudo|root|admin|privileged).*?(session opened|accepted|command executed|login)', re.IGNORECASE)

        for line in lines:
            failed_match = failed_pattern.search(line)
            if failed_match:
                ip = failed_match.group(2)
                failed_attempts.append({"Timestamp": line[:15], "IP_Address": ip, "Event": "Failed_Login"})

            priv_match = priv_pattern.search(line)
            if priv_match:
                privileged_access.append({"Timestamp": line[:15], "Event": "Privileged_Access"})

        # 3. SHOW PREVIEW (The "Proof of Value")
        st.success("✅ Analysis Complete! Log Data Extracted.")
        
        col1, col2, col3 = st.columns(3)
        col1.metric("Failed Logins", len(failed_attempts))
        col2.metric("Privileged Events", len(privileged_access))
        col3.metric("Total Lines", len(lines))

        st.warning("⚠️ **Compliance Report Generated.** Access restricted to licensed users.")
        st.markdown("---")

        # 4. THE LOCK (The Money Maker)
        st.subheader("🔑 Unlock Official Report")
        st.write("Enter the **License Key** provided by Akanbi Consulting to download the CBN-compliant Excel file.")
        
        # YOUR SECRET KEY - You can change this anytime to lock them out again
        SECRET_KEY = "AKANBI_PRO_2024" 
        
        user_key = st.text_input("License Key", type="password", placeholder="Enter Key here...")

        if user_key == SECRET_KEY:
            st.balloons()
            st.success("License Verified! Access Granted.")
            
            output = io.BytesIO()
            with pd.ExcelWriter(output, engine='openpyxl') as writer:
                # Summary Sheet
                summary_data = {
                    "Metric": ["Total Failed Logins", "Total Privileged Access", "Audit Date"],
                    "Value": [len(failed_attempts), len(privileged_access), datetime.now().strftime("%Y-%m-%d")]
                }
                pd.DataFrame(summary_data).to_excel(writer, sheet_name="Summary", index=False)
                pd.DataFrame(failed_attempts).to_excel(writer, sheet_name="Failed_Logins", index=False)
                pd.DataFrame(privileged_access).to_excel(writer, sheet_name="Privileged_Access", index=False)
            
            st.download_button(
                label="📥 Download Official Report",
                data=output.getvalue(),
                file_name=f"CBN_Audit_Report_{datetime.now().strftime('%d_%m')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
        elif user_key != "":
            st.error("Invalid License Key. Please contact Akanbi for authorization.")

# 5. THE PROFESSIONAL FOOTER
st.markdown("<br><br>", unsafe_allow_html=True)
st.markdown("---")
st.markdown(f"""
    <div style="text-align: center; background-color: #f0f2f6; padding: 20px; border-radius: 10px;">
        <h4 style="margin: 0; color: #1f77b4;">Akanbi Technical Consulting</h4>
        <p style="margin: 5px 0; color: #555;"><b>Lead Consultant:</b> Akanbi</p>
        <p style="font-size: 0.8em; color: gray;">
            Providing Automated Solutions for CBN CSAT Portal Submissions.<br>
            🔒 <i>Secure Processing: All data is cleared upon session termination.</i>
        </p>
    </div>
""", unsafe_allow_html=True)
