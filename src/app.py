import streamlit as st
import pandas as pd
import time
import json
from datetime import datetime

# Graceful imports
try:
    from engine import load_cases, get_case, diagnose_case, get_all_case_ids, get_case_stats
    ENGINE_LOADED = True
except ImportError:
    ENGINE_LOADED = False

# Page Configuration
st.set_page_config(
    page_title="NetSage AI — Network Diagnostic Platform",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Premium Dark Theme CSS
CSS = """
<style>
    /* Base theme */
    .stApp {
        background-color: #0e1117;
        color: #e0e6ed;
    }
    
    /* Headers */
    h1, h2, h3, h4, h5, h6 {
        color: #ffffff;
        font-family: 'Inter', sans-serif;
        font-weight: 600;
    }
    
    /* Hero Title */
    .hero-title {
        background: -webkit-linear-gradient(45deg, #00d4ff, #00e676);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 3rem;
        font-weight: 800;
        margin-bottom: 0;
    }
    
    /* Glassmorphism Cards */
    .glass-card {
        background: rgba(255, 255, 255, 0.03);
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 20px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        transition: transform 0.2s, box-shadow 0.2s;
    }
    .glass-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 15px rgba(0, 0, 0, 0.2);
    }
    
    /* Badges */
    .badge {
        padding: 4px 10px;
        border-radius: 16px;
        font-size: 0.8rem;
        font-weight: 600;
        text-transform: uppercase;
        display: inline-block;
        margin-right: 5px;
    }
    .badge-critical { background-color: rgba(255, 82, 82, 0.2); color: #ff5252; border: 1px solid #ff5252; }
    .badge-high { background-color: rgba(255, 171, 0, 0.2); color: #ffab00; border: 1px solid #ffab00; }
    .badge-medium { background-color: rgba(255, 215, 0, 0.2); color: #ffd700; border: 1px solid #ffd700; }
    .badge-low { background-color: rgba(0, 230, 118, 0.2); color: #00e676; border: 1px solid #00e676; }
    
    .badge-layer { background-color: rgba(0, 212, 255, 0.2); color: #00d4ff; border: 1px solid #00d4ff; }
    
    /* Confidence Badges */
    .conf-high { background-color: rgba(0, 230, 118, 0.2); color: #00e676; padding: 2px 8px; border-radius: 12px; font-weight: bold; }
    .conf-medium { background-color: rgba(255, 171, 0, 0.2); color: #ffab00; padding: 2px 8px; border-radius: 12px; font-weight: bold; }
    .conf-low { background-color: rgba(255, 82, 82, 0.2); color: #ff5252; padding: 2px 8px; border-radius: 12px; font-weight: bold; }
    
    /* Custom Metric Cards */
    div[data-testid="metric-container"] {
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 10px;
        padding: 15px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    
    /* Highlight */
    .highlight {
        color: #00d4ff;
        font-weight: bold;
    }
    
    /* Buttons */
    .stButton>button {
        width: 100%;
        border-radius: 8px;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    .btn-approve>button { background-color: #00e676; color: #000; border: none; }
    .btn-approve>button:hover { background-color: #00c853; color: #000; }
    .btn-edit>button { background-color: #ffab00; color: #000; border: none; }
    .btn-edit>button:hover { background-color: #ffd600; color: #000; }
    .btn-reject>button { background-color: #ff5252; color: white; border: none; }
    .btn-reject>button:hover { background-color: #d50000; color: white; }
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

# Initialize Session State
if 'audit_log' not in st.session_state:
    st.session_state.audit_log = []
if 'activity_feed' not in st.session_state:
    st.session_state.activity_feed = []
if 'batch_results' not in st.session_state:
    st.session_state.batch_results = None

def get_severity_badge(severity):
    severity = str(severity).lower()
    if 'critical' in severity: return '<span class="badge badge-critical">Critical</span>'
    elif 'high' in severity: return '<span class="badge badge-high">High</span>'
    elif 'medium' in severity: return '<span class="badge badge-medium">Medium</span>'
    else: return '<span class="badge badge-low">Low</span>'

def get_confidence_badge(confidence):
    conf = str(confidence).lower()
    if 'high' in conf: return '<span class="conf-high">High Confidence</span>'
    elif 'medium' in conf: return '<span class="conf-medium">Medium Confidence</span>'
    else: return '<span class="conf-low">Low Confidence</span>'

# Main App Execution
if not ENGINE_LOADED:
    st.error("🚨 `engine.py` module not found. Please ensure `engine.py` is in the same directory.")
    st.stop()

# Load Data
try:
    df_cases = load_cases()
    stats = get_case_stats()
    case_ids = get_all_case_ids()
except Exception as e:
    st.error(f"Error loading cases: {e}")
    st.stop()

# --- SIDEBAR ---
with st.sidebar:
    st.markdown("<h2>🌐 NetSage AI</h2>", unsafe_allow_html=True)
    st.markdown("*AI-Assisted Network Diagnostics*")
    st.markdown("---")
    
    page = st.radio("Navigation", ["Dashboard Overview", "Case Diagnosis", "Audit Log & Responsible AI", "Batch Analysis"])
    
    st.markdown("---")
    st.markdown("### Quick Stats")
    st.metric("Total Cases", stats.get("total_cases", 0))
    st.metric("Critical Issues", stats.get("by_severity", {}).get("Critical", 0))
    
    st.markdown("---")
    mode = st.radio("Operation Mode", ["Simulation", "AI (Live)"])
    use_ai = (mode == "AI (Live)")
    
    st.markdown("---")
    st.markdown("<small>Powered by Cisco & AI</small>", unsafe_allow_html=True)

# --- PAGE 1: DASHBOARD OVERVIEW ---
if page == "Dashboard Overview":
    st.markdown('<p class="hero-title">NetSage AI Dashboard</p>', unsafe_allow_html=True)
    st.markdown("Human-in-the-loop operations console for network troubleshooting.")
    
    st.markdown("### Key Metrics")
    col1, col2, col3, col4 = st.columns(4)
    with col1: st.metric("Total Cases", stats.get("total_cases", 0))
    with col2: st.metric("Critical Issues", stats.get("by_severity", {}).get("Critical", 0))
    
    total_reviewed = len(st.session_state.audit_log)
    with col3: st.metric("Cases Reviewed", total_reviewed)
    
    agreements = sum(1 for log in st.session_state.audit_log if log.get("agreed", False))
    agreement_rate = f"{(agreements / total_reviewed * 100):.1f}%" if total_reviewed > 0 else "N/A"
    with col4: st.metric("AI Agreement Rate", agreement_rate)
    
    st.markdown("### Network Issue Distribution")
    colA, colB = st.columns(2)
    
    with colA:
        st.markdown("<div class='glass-card'><h4>Cases by OSI Layer</h4>", unsafe_allow_html=True)
        layer_data = stats.get("by_layer", {})
        if layer_data:
            st.bar_chart(pd.Series(layer_data))
        st.markdown("</div>", unsafe_allow_html=True)
        
    with colB:
        st.markdown("<div class='glass-card'><h4>Cases by Severity</h4>", unsafe_allow_html=True)
        severity_data = stats.get("by_severity", {})
        if severity_data:
            st.bar_chart(pd.Series(severity_data))
        st.markdown("</div>", unsafe_allow_html=True)
        
    st.markdown("### Recent Activity Feed")
    if not st.session_state.activity_feed:
        st.info("No recent activity.")
    else:
        for activity in reversed(st.session_state.activity_feed[-5:]):
            st.markdown(f"<div class='glass-card'>{activity}</div>", unsafe_allow_html=True)


# --- PAGE 2: CASE DIAGNOSIS ---
elif page == "Case Diagnosis":
    st.markdown('<p class="hero-title">Case Diagnosis</p>', unsafe_allow_html=True)
    
    selected_case_id = st.selectbox("Select Case for Diagnosis", [""] + case_ids, format_func=lambda x: f"{x}" if x else "Choose a case...")
    
    if selected_case_id:
        case_data = get_case(selected_case_id)
        
        # Case Info Card
        st.markdown(f"""
        <div class="glass-card">
            <h3>Case: <span class="highlight">{case_data['case_id']}</span></h3>
            <p><b>Symptom:</b> {case_data['symptom']}</p>
            <p><b>Topology Note:</b> {case_data['topology_note']}</p>
            <div>
                {get_severity_badge(case_data['severity'])}
                <span class="badge badge-layer">{case_data['osi_layer']}</span>
                <span class="badge badge-layer">{case_data['concept_tag']}</span>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        with st.expander("View Raw Show Command Outputs"):
            st.code(case_data['show_outputs'], language="text")
            
        if st.button("Run AI Diagnosis", type="primary"):
            with st.spinner("Analyzing logs and running rule checks..."):
                time.sleep(1) # simulate processing
                diagnosis = diagnose_case(case_data, use_ai=use_ai)
                st.session_state[f"diag_{selected_case_id}"] = diagnosis
                
        if f"diag_{selected_case_id}" in st.session_state:
            diagnosis = st.session_state[f"diag_{selected_case_id}"]
            
            st.markdown("### Analysis Results")
            
            col1, col2 = st.columns([1, 2])
            with col1:
                st.markdown("#### Rule Checker")
                status = diagnosis['checker_results']['status']
                if status == "CLEAN":
                    st.success("✅ CLEAN: No obvious errors detected by static rules.")
                else:
                    st.error("⚠️ ERRORS DETECTED")
                    for err in diagnosis['checker_results'].get('errors', []):
                        st.markdown(f"- **{err['rule']}** [{err['severity']}]: {err['detail']}")
                        
            with col2:
                st.markdown("#### AI Diagnosis")
                ai = diagnosis['ai_diagnosis']
                st.markdown(f"""
                <div class="glass-card">
                    <h4>Root Cause: <span style="color:#00e676;">{ai['root_cause']}</span></h4>
                    <p>{get_confidence_badge(ai['confidence'])} &nbsp; <span class="badge badge-layer">{ai['osi_layer']}</span></p>
                    <p><b>Evidence:</b> {ai['evidence']}</p>
                    <p><b>Recommended Next Command:</b> <code>{ai['next_command']}</code></p>
                    <b>Fix Steps:</b>
                </div>
                """, unsafe_allow_html=True)
                for i, step in enumerate(ai.get('fix_steps', [])):
                    st.markdown(f"{i+1}. {step}")
                    
            # Human Review Gate
            st.markdown("---")
            st.markdown("### 🛑 Human Review Gate")
            
            h_col1, h_col2, h_col3 = st.columns(3)
            
            with h_col1:
                st.markdown("<div class='btn-approve'>", unsafe_allow_html=True)
                if st.button("✅ Approve & Deploy"):
                    log_entry = {
                        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        "case_id": selected_case_id,
                        "action": "Approved",
                        "ai_root_cause": ai['root_cause'],
                        "human_notes": "Approved as is.",
                        "agreed": True
                    }
                    st.session_state.audit_log.append(log_entry)
                    st.session_state.activity_feed.append(f"✅ Approved case {selected_case_id}")
                    st.success("Approved and queued for deployment!")
                st.markdown("</div>", unsafe_allow_html=True)
                
            with h_col2:
                st.markdown("<div class='btn-edit'>", unsafe_allow_html=True)
                if st.button("✏️ Edit Commands"):
                    st.session_state[f"edit_{selected_case_id}"] = True
                st.markdown("</div>", unsafe_allow_html=True)
                
            with h_col3:
                st.markdown("<div class='btn-reject'>", unsafe_allow_html=True)
                if st.button("❌ Reject Diagnosis"):
                    st.session_state[f"reject_{selected_case_id}"] = True
                st.markdown("</div>", unsafe_allow_html=True)
                
            if st.session_state.get(f"edit_{selected_case_id}"):
                with st.form("edit_form"):
                    new_steps = st.text_area("Modify Fix Steps", "\n".join(ai.get('fix_steps', [])))
                    if st.form_submit_button("Save & Deploy"):
                        log_entry = {
                            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                            "case_id": selected_case_id,
                            "action": "Edited",
                            "ai_root_cause": ai['root_cause'],
                            "human_notes": f"Edited steps: {new_steps}",
                            "agreed": True
                        }
                        st.session_state.audit_log.append(log_entry)
                        st.session_state.activity_feed.append(f"✏️ Edited & Approved case {selected_case_id}")
                        st.success("Modifications saved and deployed!")
                        st.session_state[f"edit_{selected_case_id}"] = False
                        
            if st.session_state.get(f"reject_{selected_case_id}"):
                with st.form("reject_form"):
                    reason = st.text_area("Reason for Rejection")
                    if st.form_submit_button("Submit Rejection"):
                        log_entry = {
                            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                            "case_id": selected_case_id,
                            "action": "Rejected",
                            "ai_root_cause": ai['root_cause'],
                            "human_notes": reason,
                            "agreed": False
                        }
                        st.session_state.audit_log.append(log_entry)
                        st.session_state.activity_feed.append(f"❌ Rejected case {selected_case_id}")
                        st.error("Diagnosis rejected and logged.")
                        st.session_state[f"reject_{selected_case_id}"] = False
                        
            st.markdown("---")
            st.info(f"**Expected Fault (Ground Truth):** {case_data['expected_fault']}")


# --- PAGE 3: AUDIT LOG & RESPONSIBLE AI ---
elif page == "Audit Log & Responsible AI":
    st.markdown('<p class="hero-title">Audit Log & Responsible AI</p>', unsafe_allow_html=True)
    
    st.markdown("### Human Review Decisions")
    if st.session_state.audit_log:
        df_audit = pd.DataFrame(st.session_state.audit_log)
        st.dataframe(df_audit, use_container_width=True)
        
        csv = df_audit.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="Download Audit Log (CSV)",
            data=csv,
            file_name='netsage_audit_log.csv',
            mime='text/csv',
        )
    else:
        st.info("No audit logs available for this session.")
        
    st.markdown("---")
    st.markdown("### Responsible AI Principles")
    st.markdown("""
    <div class="glass-card">
        <h4>Our Commitment</h4>
        <ul>
            <li><b>Human-in-the-Loop:</b> No automated config deployment without explicit engineer approval.</li>
            <li><b>Explainability:</b> AI must provide concrete evidence and confidence scores.</li>
            <li><b>Traceability:</b> All decisions (accept/reject/edit) are meticulously logged.</li>
            <li><b>Safe Fails:</b> If confidence is low, fallback to manual CLI investigations.</li>
            <li><b>Bias Mitigation:</b> Multi-layer checks across all vendor and protocol types.</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)


# --- PAGE 4: BATCH ANALYSIS ---
elif page == "Batch Analysis":
    st.markdown('<p class="hero-title">Batch Analysis</p>', unsafe_allow_html=True)
    st.markdown("Run diagnostics on all cases sequentially to evaluate system performance.")
    
    if st.button("Run Batch Diagnosis"):
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        results = []
        total = len(case_ids)
        
        for i, cid in enumerate(case_ids):
            status_text.text(f"Processing case {cid} ({i+1}/{total})...")
            case_data = get_case(cid)
            diagnosis = diagnose_case(case_data, use_ai=use_ai)
            
            results.append({
                "case_id": cid,
                "symptom": case_data["symptom"],
                "ai_root_cause": diagnosis["ai_diagnosis"]["root_cause"],
                "confidence": diagnosis["ai_diagnosis"]["confidence"],
                "checker_status": diagnosis["checker_results"]["status"]
            })
            
            progress_bar.progress((i + 1) / total)
            time.sleep(0.1) # brief pause
            
        status_text.text("Batch processing complete!")
        st.session_state.batch_results = results
        
    if st.session_state.batch_results:
        st.markdown("### Batch Results")
        df_batch = pd.DataFrame(st.session_state.batch_results)
        st.dataframe(df_batch, use_container_width=True)
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Total Processed", len(df_batch))
        with col2:
            high_conf = len(df_batch[df_batch['confidence'].str.lower() == 'high'])
            st.metric("High Confidence Diagnoses", high_conf)

