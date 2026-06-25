import streamlit as st
import os
import sys
import pandas as pd

# Handle directory structuring parameters cleanly
current_dir = os.path.dirname(os.path.abspath(__file__))
app_dir = os.path.join(current_dir, "app")
if app_dir not in sys.path:
    sys.path.insert(0, app_dir)
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

from parser import extract_text_from_pdf, clean_resume_text, calculate_match_score
import database

st.set_page_config(
    page_title="ET Engine Pro", 
    page_icon="💜", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- ADVANCED METICULOUS SAAS STYLE INJECTION ---
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700&display=swap');
    
    /* Global Overrides */
    html, body, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        background-color: #0b0d17 !important;
        color: #94a3b8 !important;
    }
    
    /* Sidebar Deep Dark Design */
    [data-testid="stSidebar"] {
        background-color: #0f111a !important;
        border-right: 1px solid #1e2235;
    }
    
    /* Clean up default Streamlit element wrapper spacing */
    .block-container { padding: 2rem 4rem !important; max-width: 1400px; }
    
    /* Custom Header Design */
    .saas-header { margin-bottom: 2.5rem; }
    .saas-badge {
        background: rgba(147, 51, 234, 0.1);
        color: #c084fc;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 600;
        letter-spacing: 0.05em;
        display: inline-block;
        border: 1px solid rgba(147, 51, 234, 0.2);
        margin-bottom: 0.75rem;
    }
    .saas-title { font-size: 2.5rem; font-weight: 700; color: #ffffff !important; margin: 0; letter-spacing: -0.02em; }
    .saas-subtitle { font-size: 1rem; color: #64748b; margin-top: 0.5rem; }
    
    /* SaaS Content Cards Layout */
    .saas-card {
        background: #131622;
        border: 1px solid #1e2235;
        border-radius: 16px;
        padding: 2rem;
        margin-bottom: 1.5rem;
        position: relative;
    }
    .saas-card-header { display: flex; align-items: center; gap: 1rem; margin-bottom: 1.5rem; }
    .saas-icon-wrapper {
        background: #1c1f30;
        border: 1px solid #2e344d;
        width: 48px;
        height: 48px;
        border-radius: 12px;
        display: flex;
        align-items: center;
        justify-content: center;
        color: #a855f7;
        font-size: 1.25rem;
    }
    .saas-card-title { color: #ffffff !important; font-size: 1.25rem; font-weight: 600; margin: 0; }
    .saas-card-desc { font-size: 0.87rem; color: #64748b; margin: 2px 0 0 0; }
    
    /* Custom Info Pill Message Box */
    .info-pill-box {
        background: rgba(30, 41, 59, 0.5);
        border: 1px dashed #334155;
        border-radius: 12px;
        padding: 1rem;
        font-size: 0.85rem;
        color: #94a3b8;
        display: flex;
        align-items: center;
        gap: 0.75rem;
        margin-top: 1rem;
    }
    
    /* Form Input Element Overrides */
    div[data-baseweb="textarea"], div[data-baseweb="base-input"] {
        background-color: #0b0d17 !important;
        border: 1px solid #1e2235 !important;
        border-radius: 12px !important;
        transition: all 0.2s ease;
    }
    div[data-baseweb="textarea"]:focus-within, div[data-baseweb="base-input"]:focus-within {
        border-color: #a855f7 !important;
        box-shadow: 0 0 0 2px rgba(168, 85, 247, 0.1) !important;
    }
    textarea { color: #e2e8f0 !important; font-size: 0.95rem !important; }
    
    /* Dynamic File Uploader Polishing */
    div[data-testid="stFileUploaderDropzone"] {
        background-color: #0b0d17 !important;
        border: 2px dashed #1e2235 !important;
        border-radius: 12px !important;
        padding: 2rem !important;
    }
    
    /* Streamlit Tab Custom Styling */
    button[data-baseweb="tab"] {
        color: #64748b !important;
        font-weight: 500 !important;
        font-size: 1rem !important;
        border-bottom-width: 2px !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        color: #a855f7 !important;
        border-bottom-color: #a855f7 !important;
    }
    
    /* Premium Action Button Ribbon Footer */
    .action-ribbon {
        background: linear-gradient(90deg, #4c1d95 0%, #2563eb 100%);
        border-radius: 16px;
        padding: 1.5rem 2rem;
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-top: 2rem;
        box-shadow: 0 10px 30px -10px rgba(168, 85, 247, 0.3);
    }
    .action-text h3 { color: #ffffff !important; margin: 0; font-size: 1.25rem; font-weight: 600; }
    .action-text p { color: #c084fc !important; margin: 4px 0 0 0; font-size: 0.88rem; }
    
    /* Primary Call to Action Button */
    .stButton>button {
        background: #ffffff !important;
        color: #0f111a !important;
        border: none !important;
        border-radius: 10px !important;
        padding: 0.75rem 2rem !important;
        font-weight: 600 !important;
        font-size: 0.95rem !important;
        height: auto !important;
        box-shadow: 0 4px 12px rgba(255,255,255,0.15);
        transition: all 0.2s ease;
    }
    .stButton>button:hover {
        transform: translateY(-1px);
        box-shadow: 0 6px 20px rgba(255,255,255,0.25) !important;
    }
    
    /* Metric Pill Grid layout */
    .metric-grid { display: flex; gap: 1rem; margin-bottom: 2rem; }
    .metric-box {
        flex: 1;
        background: #131622;
        border: 1px solid #1e2235;
        border-radius: 12px;
        padding: 1.25rem;
    }
    .metric-box-label { font-size: 0.75rem; text-transform: uppercase; color: #64748b; font-weight: 600; letter-spacing: 0.05em; }
    .metric-box-value { font-size: 1.75rem; font-weight: 700; color: #ffffff; margin-top: 0.25rem; }
    
    /* Assessment Block Box */
    .assessment-box {
        background: #1c1f30;
        border-left: 4px solid #a855f7;
        border-radius: 8px;
        padding: 1.25rem;
        color: #e2e8f0;
        line-height: 1.6;
    }
    
    /* Clean Badge Indicator for Status Bar Keys */
    .status-badge-connected {
        color: #10b981;
        font-size: 0.85rem;
        font-weight: 500;
        display: flex;
        align-items: center;
        gap: 0.5rem;
        margin-top: 0.5rem;
    }
    
    /* Custom Slider Customization styling lines */
    div[data-testid="stSlider"] [data-testid="stDecoration"] { background: #a855f7 !important; }
    </style>
""", unsafe_allow_html=True)

# --- SIDEBAR ACCESS & CONTROLS CONFIGURATION ---
with st.sidebar:
    st.markdown("<div style='padding: 10px 0px;'><h2 style='margin:0; font-size:1.1rem; color:white; font-weight:600; text-transform:uppercase; letter-spacing:0.05em;'>Access & Configuration</h2></div>", unsafe_allow_html=True)
    st.markdown("<br/>", unsafe_allow_html=True)
    
    # Secure Cloud Secrets Link Layer Access Layer
    if "GEMINI_API_KEY" in st.secrets:
        default_key = st.secrets["GEMINI_API_KEY"]
    else:
        # Fallback tracking parameters for localized desktop verification runs
        default_key = "passswrd"
    
    gemini_api_key = st.text_input(
        "Gemini API Key", 
        value=default_key, 
        type="password",
        help="Access Token vector key used to prompt semantic matching computations."
    )
    
    if gemini_api_key:
        st.markdown("<div class='status-badge-connected'>● API key connected</div>", unsafe_allow_html=True)
        
    st.markdown("<br/><br/>", unsafe_allow_html=True)
    st.markdown("<div style='padding: 10px 0px;'><h2 style='margin:0; font-size:0.8rem; color:#64748b; font-weight:600; text-transform:uppercase; letter-spacing:0.05em;'>Active Filtering Metrics</h2></div>", unsafe_allow_html=True)
    threshold = st.slider("Minimum Benchmark Target (%)", min_value=0, max_value=100, value=55)
    
    st.markdown("<br/><br/>", unsafe_allow_html=True)
    st.markdown("<div style='padding: 10px 0px;'><h2 style='margin:0; font-size:0.8rem; color:#64748b; font-weight:600; text-transform:uppercase; letter-spacing:0.05em;'>Privacy Settings</h2></div>", unsafe_allow_html=True)
    blind_screening = st.checkbox("Enable Blind Screening Mode", help="Toggles masking parameters over target structural logs.")
    
    if blind_screening:
        st.markdown("""
            <div class="info-pill-box" style="margin-top: 0.5rem; background: rgba(147, 51, 234, 0.05); border-color: rgba(147, 51, 234, 0.2);">
                <span>🔒 Candidate personal information will be hidden during screening.</span>
            </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
            <div class="info-pill-box" style="margin-top: 0.5rem;">
                <span>ℹ️ Candidate identity profiles will remain visible across data grids.</span>
            </div>
        """, unsafe_allow_html=True)

    st.markdown("<br/><br/>", unsafe_allow_html=True)
    st.markdown("""
        <div style="background: rgba(30, 41, 59, 0.4); border: 1px solid #1e2235; border-radius: 12px; padding: 1rem;">
            <span style="color: #ffffff; font-size: 0.85rem; font-weight: 600; display: block; margin-bottom: 0.25rem;">🛡️ Enterprise Grade Security</span>
            <span style="color: #64748b; font-size: 0.75rem; display: block; line-height: 1.4;">Your data is encrypted and protected with localized workspace transaction standards.</span>
        </div>
    """, unsafe_allow_html=True)

# --- MAIN HERO TITLE HEADER PANEL ---
st.markdown("""
    <div class="saas-header">
        <span class="saas-badge">AI SCREENING WORKSPACE</span>
        <h1 class="saas-title">AI Screening Workspace</h1>
        <p class="saas-subtitle">Precision semantic evaluation pipeline for high-quality hiring at scale.</p>
    </div>
""", unsafe_allow_html=True)

# --- NAVIGATION HUB TABS ---
tab1, tab2 = st.tabs(["📋 Screening Operations Hub", "📜 Live Candidate History Logs"])

with tab1:
    col1, col2 = st.columns([1, 1], gap="large")
    
    with col1:
        st.markdown("""
            <div class="saas-card-header">
                <div class="saas-icon-wrapper">📄</div>
                <div>
                    <h3 class="saas-card-title">Core Role Blueprint</h3>
                    <p class="saas-card-desc">Define role requirements, responsibilities, and evaluation criteria.</p>
                </div>
            </div>
        """, unsafe_allow_html=True)
        job_desc = st.text_area("Define target candidate parameters...", height=280, placeholder="Requirements, metrics, technology stacks...")
        
    with col2:
        st.markdown("""
            <div class="saas-card-header">
                <div class="saas-icon-wrapper">📁</div>
                <div>
                    <h3 class="saas-card-title">Candidate Profile Batch</h3>
                    <p class="saas-card-desc">Upload multiple resume PDFs simultaneously for screening.</p>
                </div>
            </div>
        """, unsafe_allow_html=True)
        uploaded_files = st.file_uploader("Drop candidate profile assets simultaneously", type=["pdf"], accept_multiple_files=True, label_visibility="collapsed")

    # --- ACTION LAUNCH BAR ---
    st.markdown("""
        <div class="action-ribbon">
            <div class="action-text">
                <h3>Run Scaled Enterprise AI Diagnostics</h3>
                <p>Start comprehensive screening and get actionable insights.</p>
            </div>
            <div>
    """, unsafe_allow_html=True)
    
    # Streamlit button renders inside the target action container cleanly
    trigger_execution = st.button("Run Diagnostics →")
    
    st.markdown("""
            </div>
        </div>
        <div style="display:flex; gap:2rem; justify-content:center; margin-top:1rem; font-size:0.8rem; color:#475569;">
            <span>✓ Advanced AI Analysis</span>
            <span>• Bias-aware Screening</span>
            <span>• Enterprise Security</span>
            <span>• Scalable Infrastructure</span>
        </div>
    """, unsafe_allow_html=True)
    
    # --- PIPELINE BATCH EXECUTION RUN ENGINE ---
    if trigger_execution:
        if not gemini_api_key:
            st.error("Operational Exception: Security credential keys missing inside Left Panel Configuration.")
        elif not uploaded_files:
            st.error("Operational Exception: Ingestion payload empty. Provide source PDF document matrices.")
        elif job_desc.strip() == "":
            st.error("Operational Exception: Semantic blueprint target is empty.")
        else:
            import time
            results_list = []
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            total_files = len(uploaded_files)
            
            for idx, uploaded_file in enumerate(uploaded_files):
                status_text.text(f"Parsing Vector Core ({idx+1}/{total_files}): {uploaded_file.name}...")
                
                temp_path = os.path.join(current_dir, "data", f"temp_{uploaded_file.name}")
                os.makedirs(os.path.dirname(temp_path), exist_ok=True)
                
                with open(temp_path, "wb") as f:
                    f.write(uploaded_file.getbuffer())
                
                raw_text = extract_text_from_pdf(temp_path)
                cleaned_text = clean_resume_text(raw_text)
                analysis = calculate_match_score(cleaned_text, job_desc, gemini_api_key)
                
                if os.path.exists(temp_path):
                    os.remove(temp_path)
                    
                raw_name = uploaded_file.name.replace(".pdf", "").replace("_", " ").title()
                display_name = f"Candidate Profile Ref #{100 + idx}" if blind_screening else raw_name
                
                numeric_score = int(analysis.get('score', 0))
                display_score = f"{numeric_score}%" if analysis.get("is_resume", True) else "⚠️ INVALID PROFILE"
                passed_flag = "PASSED" if (numeric_score >= threshold and analysis.get("is_resume", True)) else "FLAGGED"
                
                database.save_evaluation_record(
                    name=display_name,
                    display_score=display_score,
                    numeric_score=numeric_score,
                    is_valid=analysis.get("is_resume", True),
                    summary=analysis.get("justification", ""),
                    skills_list=analysis.get("skills", [])
                )
                
                results_list.append({
                    "Candidate Name": display_name,
                    "Match Fit Score": display_score,
                    "Numeric Score": numeric_score,
                    "Status Check": passed_flag,
                    "Summary Statement": analysis.get("justification", ""),
                    "Strengths Core": analysis.get("strengths", []),
                    "Gaps Detected": analysis.get("gaps", []),
                    "Skills": ", ".join(analysis.get("skills", []))
                })
                
                progress_bar.progress((idx + 1) / total_files)
                
                # Protect local/free runtime tiers from sudden 429 rate blocks
                time.sleep(4.0)
                
            status_text.success("🎉 Diagnostic pipeline complete! Matrix arrays saved cleanly to local SQLite tables.")
            progress_bar.empty()
            st.session_state['pro_batch_results'] = results_list

    # --- ACTIVE DATA VISUALIZATION VIEWPORTS ---
    if 'pro_batch_results' in st.session_state and st.session_state['pro_batch_results']:
        df = pd.DataFrame(st.session_state['pro_batch_results'])
        
        total_evals = len(df)
        passed_count = len(df[df["Status Check"] == "PASSED"])
        avg_fit_score = int(df["Numeric Score"].mean())
        
        st.markdown(f"""
            <br/><br/>
            <div class="metric-grid">
                <div class="metric-box"><div class="metric-box-label">Total Evaluated</div><div class="metric-box-value">{total_evals}</div></div>
                <div class="metric-box"><div class="metric-box-label">Passed Benchmark</div><div class="metric-box-value" style="color:#10b981;">{passed_count}</div></div>
                <div class="metric-box"><div class="metric-box-label">Average Fit Index</div><div class="metric-box-value" style="color:#a855f7;">{avg_fit_score}%</div></div>
            </div>
        """, unsafe_allow_html=True)
        
        # --- NEW: AUTOMATED EXCEL EXPORT & HR EMAIL ENGINE ---
        df_passed = df[df["Status Check"] == "PASSED"]
        if not df_passed.empty:
            st.markdown("<div class='saas-card' style='border-left: 4px solid #10b981;'>", unsafe_allow_html=True)
            st.markdown("<h3 style='color:white; margin-top:0;'>📬 HR Dispatch Automation</h3>", unsafe_allow_html=True)
            st.write(f"Found **{len(df_passed)}** candidate(s) who passed the match criteria target.")
            
            with st.form("email_hr_form"):
                hr_email = st.text_input("HR Recipient Email Address", placeholder="hr@company.com")
                email_subject = st.text_input("Email Subject Line", value=f"Passed Candidates Report - Batch Screening")
                
                # Fetch automated mailing parameters out of secure secrets layer if deployed
                sender_email = st.secrets.get("SENDER_EMAIL", "your_system_email@gmail.com")
                sender_password = st.secrets.get("SENDER_PASSWORD", "your_app_specific_password")
                
                submit_dispatch = st.form_submit_button("✉️ Dispatch Passed Candidates to HR")
                
                if submit_dispatch:
                    if not hr_email:
                        st.error("Recipient email address is required.")
                    else:
                        try:
                            import io
                            excel_buffer = io.BytesIO()
                            with pd.ExcelWriter(excel_buffer, engine='xlsxwriter') as writer:
                                df_passed[["Candidate Name", "Match Fit Score", "Skills", "Summary Statement"]].to_excel(writer, index=False, sheet_name='Shortlisted Candidates')
                            excel_data = excel_buffer.getvalue()
                            
                            import smtplib
                            from email.mime.multipart import MIMEMultipart
                            from email.mime.text import MIMEText
                            from email.mime.base import MIMEBase
                            from email import encoders
                            
                            msg = MIMEMultipart()
                            msg['From'] = sender_email
                            msg['To'] = hr_email
                            msg['Subject'] = email_subject
                            
                            body = f"Hello HR Team,\n\nPlease find attached the structured spreadsheet report of the selected candidates who successfully met the target benchmark parameters.\n\nTotal Qualified Candidates: {len(df_passed)}\n\nBest Regards,\nTalentEngine Automated Screening Pipeline"
                            msg.attach(MIMEText(body, 'plain'))
                            
                            part = MIMEBase('application', 'octet-stream')
                            part.set_payload(excel_data)
                            encoders.encode_base64(part)
                            part.add_header('Content-Disposition', 'attachment; filename="Passed_Candidates.xlsx"')
                            msg.attach(part)
                            
                            server = smtplib.SMTP('smtp.gmail.com', 587)
                            server.starttls()
                            server.login(sender_email, sender_password)
                            server.sendmail(sender_email, hr_email, msg.as_string())
                            server.quit()
                            
                            st.success(f"🚀 Excel manifest cleanly dispatched to HR at {hr_email} successfully!")
                        except Exception as e:
                            st.error(f"Failed to deliver transmission logs: {str(e)}")
            st.markdown("</div>", unsafe_allow_html=True)
        
        st.markdown("<div class='saas-card'>", unsafe_allow_html=True)
        st.markdown("<h3 style='color:white; margin-top:0;'>📊 Interactive Screening Leaderboard</h3>", unsafe_allow_html=True)
        
        csv_data = df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Download Executive Spreadsheet Report (CSV)",
            data=csv_data,
            file_name="TalentEngine_Leaderboard.csv",
            mime="text/csv"
        )
        
        st.dataframe(df[["Candidate Name", "Match Fit Score", "Status Check", "Skills"]], use_container_width=True, hide_index=True)
        st.markdown("</div>", unsafe_allow_html=True)
        
        st.markdown("<div class='saas-card'>", unsafe_allow_html=True)
        st.markdown("<h3 style='color:white; margin-top:0;'>🔍 Granular Profile Inspector</h3>", unsafe_allow_html=True)
        
        candidate_selector = st.selectbox("Choose candidate profile vector:", [res["Candidate Name"] for res in st.session_state['pro_batch_results']])
        
        for candidate in st.session_state['pro_batch_results']:
            if candidate["Candidate Name"] == candidate_selector:
                st.markdown(f"<h4>Analytical Insights Grid: <span style='color:#a855f7;'>{candidate['Candidate Name']}</span></h4>", unsafe_allow_html=True)
                
                met1, met2 = st.columns(2)
                with met1:
                    st.metric(label="Match Index Evaluation Score", value=candidate["Match Fit Score"])
                with met2:
                    if candidate["Status Check"] == "PASSED":
                        st.success("🎯 Profile Cleared Benchmark Criteria")
                    else:
                        st.warning("⚠️ Profile Flagged Below Target Parameters")
                
                st.markdown(f"<div class='assessment-box'><strong>AI Synthesized Assessment Justification:</strong><br/>{candidate['Summary Statement']}</div>", unsafe_allow_html=True)
                st.markdown("<br/>", unsafe_allow_html=True)
                
                inner_col1, inner_col2 = st.columns(2)
                with inner_col1:
                    st.markdown("<span style='color:#10b981; font-weight:600;'>⚡ Highlight Strengths</span>", unsafe_allow_html=True)
                    for s in candidate["Strengths Core"]:
                        st.markdown(f"- {s}")
                with inner_col2:
                    st.markdown("<span style='color:#ef4444; font-weight:600;'>⚠️ Highlight Gaps</span>", unsafe_allow_html=True)
                    for g in candidate["Gaps Detected"]:
                        st.markdown(f"- {g}")
        st.markdown("</div>", unsafe_allow_html=True)

with tab2:
    st.markdown("<div class='saas-card'>", unsafe_allow_html=True)
    st.markdown("<h3 style='color:white; margin-top:0;'>📜 Data Persistence Logs</h3>", unsafe_allow_html=True)
    
    if st.button("🔄 Trigger Storage Array Refresh"):
        st.rerun()
        
    db_history = database.fetch_all_history()
    if db_history:
        df_db = pd.DataFrame(db_history)
        
        if blind_screening:
            df_db["candidate_name"] = "Anonymized Historical Record Profile"
            
        df_db.columns = ["Candidate Name", "Logged Score Summary", "Numeric Scale Metric", "AI Assessment Justification", "Skills Vector Matrix", "Timestamp Logs"]
        st.dataframe(df_db, use_container_width=True, hide_index=True)
    else:
        st.info("Storage logs are empty. Run an evaluation cycle to write persistent historical lines.")
    st.markdown("</div>", unsafe_allow_html=True)