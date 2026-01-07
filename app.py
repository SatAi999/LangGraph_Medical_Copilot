"""
Streamlit UI for Medical Decision Co-Pilot
===========================================

Interactive web interface with explainability features:
- Timeline visualization
- State inspection
- JSON export
- Session history
"""

import streamlit as st
import json
from datetime import datetime
from pathlib import Path
import sys

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.config import Config
from src.graph import run_medical_reasoning, get_graph_visualization
from src.state import RecommendationType, SeverityLevel

# ============= PAGE CONFIG =============

st.set_page_config(
    page_title="MediMind AI | Advanced Medical Intelligence",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============= CUSTOM CSS =============

st.markdown("""
<style>
    /* Google Fonts Import */
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600;700;800&family=Inter:wght@300;400;500;600;700&display=swap');
    
    /* Global Styling */
    .block-container {
        padding-top: 2rem !important;
        padding-bottom: 2rem !important;
    }
    
    /* Stunning Main Header */
    .main-header {
        font-family: 'Poppins', sans-serif;
        font-size: 4rem;
        font-weight: 800;
        text-align: center;
        padding: 2rem 1rem;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 25%, #f093fb 50%, #4facfe 75%, #00f2fe 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        text-shadow: 0 4px 20px rgba(102, 126, 234, 0.3);
        margin-bottom: 1rem;
        animation: gradient 8s ease infinite;
        background-size: 400% 400%;
        letter-spacing: -1px;
    }
    
    @keyframes gradient {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    
    .sub-header {
        font-family: 'Inter', sans-serif;
        font-size: 1.3rem;
        font-weight: 400;
        text-align: center;
        color: #6B7280;
        margin-top: -1rem;
        margin-bottom: 2rem;
        letter-spacing: 0.5px;
    }
    
    .ai-badge {
        display: inline-block;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 0.4rem 1.2rem;
        border-radius: 50px;
        font-size: 0.85rem;
        font-weight: 600;
        margin: 0 0.3rem;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
        animation: pulse 2s ease-in-out infinite;
    }
    
    @keyframes pulse {
        0%, 100% { transform: scale(1); }
        50% { transform: scale(1.05); }
    }
    
    /* Beautiful Disclaimer Box - Enhanced Contrast */
    .disclaimer-box {
        background: linear-gradient(135deg, #fff8e1 0%, #ffecb3 100%);
        border: 3px solid #f57c00;
        border-radius: 15px;
        padding: 1.8rem;
        margin: 1.5rem 0;
        box-shadow: 0 8px 32px rgba(245, 124, 0, 0.2);
        backdrop-filter: blur(10px);
    }
    
    .disclaimer-box h4 {
        color: #e65100;
        font-family: 'Poppins', sans-serif;
        font-weight: 800;
        margin-bottom: 0.8rem;
        font-size: 1.2rem;
    }
    
    .disclaimer-box p {
        color: #4a4a4a;
        font-size: 0.95rem;
        line-height: 1.6;
        font-weight: 500;
    }
    
    .disclaimer-box strong {
        color: #d84315;
        font-weight: 700;
    }
    
    /* Emergency Box - Enhanced */
    .emergency-box {
        background: linear-gradient(135deg, #ffebee 0%, #ffcdd2 100%);
        border: 3px solid #d32f2f;
        border-radius: 15px;
        padding: 1.5rem;
        margin: 1.5rem 0;
        font-weight: 600;
        box-shadow: 0 8px 32px rgba(211, 47, 47, 0.25);
        animation: emergencyPulse 1.5s ease-in-out infinite;
    }
    
    @keyframes emergencyPulse {
        0%, 100% { box-shadow: 0 8px 32px rgba(211, 47, 47, 0.25); }
        50% { box-shadow: 0 8px 48px rgba(211, 47, 47, 0.4); }
    }
    
    /* Success Box - Enhanced */
    .success-box {
        background: linear-gradient(135deg, #e8f5e9 0%, #c8e6c9 100%);
        border-left: 6px solid #4caf50;
        border-radius: 15px;
        padding: 1.5rem;
        margin: 1.5rem 0;
        box-shadow: 0 4px 20px rgba(76, 175, 80, 0.15);
    }
    
    /* Info Box - Enhanced */
    .info-box {
        background: linear-gradient(135deg, #e3f2fd 0%, #bbdefb 100%);
        border-left: 6px solid #2196f3;
        border-radius: 15px;
        padding: 1.5rem;
        margin: 1.5rem 0;
        box-shadow: 0 4px 20px rgba(33, 150, 243, 0.15);
    }
    
    /* Premium Metric Cards */
    .metric-card {
        background: linear-gradient(135deg, #ffffff 0%, #f8f9fa 100%);
        padding: 1.5rem;
        border-radius: 15px;
        border: 2px solid #e0e0e0;
        margin: 0.5rem 0;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
        transition: all 0.3s ease;
    }
    
    .metric-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 8px 30px rgba(102, 126, 234, 0.2);
        border-color: #667eea;
    }
    
    /* Beautiful Timeline */
    .node-timeline {
        display: flex;
        flex-direction: column;
        gap: 0.8rem;
        margin: 1.5rem 0;
        position: relative;
        padding-left: 1.5rem;
    }
    
    .node-timeline::before {
        content: '';
        position: absolute;
        left: 0;
        top: 0;
        bottom: 0;
        width: 3px;
        background: linear-gradient(180deg, #667eea 0%, #764ba2 100%);
        border-radius: 10px;
    }
    
    .node-step {
      Stunning Header
    st.markdown('<h1 class="main-header">🧬 MediMind AI</h1>', unsafe_allow_html=True)
    st.markdown('''
    <p class="sub-header">
        <span class="ai-badge">🚀 AI-Powered</span>
        <span class="ai-badge">🔬 Evidence-Based</span>
        <span class="ai-badge">🛡️ Privacy-First</span>
    </p>
    <p class="sub-header" style="margin-top: -1.5rem;">
        Advanced Medical Intelligence • Explainable Reasoning • Real-Time Analysis
    </p>
    ''', unsafe_allow_html=True)
    
    # Beautiful   border-left: 4px solid #9ca3af;
        transition: all 0.3s ease;
        font-family: 'Inter', sans-serif;
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
    }
    
    .node-step:hover {
        transform: translateX(8px);
        box-shadow: 0 4px 20px rgba(102, 126, 234, 0.15);
    }
    
    .node-step.active {
        background: linear-gradient(135deg, #e0e7ff 0%, #c7d2fe 100%);
        border-left-color: #667eea;
        font-weight: 600;
        box-shadow: 0 4px 20px rgba(102, 126, 234, 0.25);
    }
    
    /* Enhanced Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 0.8rem 2rem !important;
        font-weight: 600 !important;
        font-family: 'Inter', sans-serif !important;
        box-shadow: 0 4px 20px rgba(102, 126, 234, 0.3) !important;
        transition: all 0.3s ease !important;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 30px rgba(102, 126, 234, 0.4) !important;
    }
    
    /* Enhanced Input Areas */
    .stTextArea textarea {
        border-radius: 12px !important;
        border: 2px solid #e0e0e0 !important;
        font-family: 'Inter', sans-serif !important;
        transition: all 0.3s ease !important;
    }
    
    .stTextArea textarea:focus {
        border-color: #667eea !important;
        box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1) !important;
    }
    
    /* Sidebar Enhancement */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #f8f9fa 0%, #e9ecef 100%);
    }
    
    /* Section Headers */
    h2, h3 {
        font-family: 'Poppins', sans-serif !important;
        color: #1f2937 !important;
        font-weight: 700 !important;
    }
    
    /* Expander Enhancement */
    .streamlit-expanderHeader {
        background: linear-gradient(135deg, #f3f4f6 0%, #e5e7eb 100%) !important;
        border-radius: 10px !important;
        font-family: 'Inter', sans-serif !important;
    }
</style>
""", unsafe_allow_html=True)

# ============= SESSION STATE INITIALIZATION =============

if 'conversation_history' not in st.session_state:
    st.session_state.conversation_history = []

if 'last_state' not in st.session_state:
    st.session_state.last_state = None

if 'session_start' not in st.session_state:
    st.session_state.session_start = datetime.now()

# ============= MEDICAL DISCLAIMER =============

MEDICAL_DISCLAIMER = '''This AI system provides <strong>DECISION SUPPORT ONLY</strong> and is meant for <strong>EDUCATIONAL & INFORMATIONAL PURPOSES</strong>. 
It does NOT diagnose medical conditions, prescribe treatments, or replace professional medical advice from qualified healthcare practitioners.<br><br>

<strong>Important:</strong> Always consult registered medical practitioners (MBBS, MD, Ayurveda, Homeopathy) licensed by the 
National Medical Commission (NMC) or State Medical Councils before making any health decisions. 
In case of medical emergency, seek immediate professional help.<br><br>

<span style="font-size: 0.85rem;">This tool is not approved as a medical device under the Medical Devices Rules, 2017. 
Not affiliated with any Indian government health authority or medical institution.</span>'''

# ============= HELPER FUNCTIONS =============

def get_confidence_color(confidence: float) -> str:
    """Get color based on confidence level."""
    if confidence >= 0.7:
        return "green"
    elif confidence >= 0.4:
        return "orange"
    else:
        return "red"


def get_severity_color(severity: str) -> str:
    """Get color based on severity."""
    severity_colors = {
        "mild": "green",
        "moderate": "orange",
        "severe": "red",
        "critical": "darkred",
        "unknown": "gray"
    }
    return severity_colors.get(severity.lower(), "gray")


def export_to_json(state: dict) -> str:
    """Export state to JSON string."""
    # Clean state for export
    export_state = {
        "timestamp": state.get("timestamp"),
        "user_input": state.get("user_input"),
        "extracted_symptoms": state.get("extracted_symptoms"),
        "symptom_duration": state.get("symptom_duration"),
        "severity_level": state.get("severity_level"),
        "red_flags": state.get("red_flags"),
        "is_emergency": state.get("is_emergency"),
        "possible_conditions": state.get("possible_conditions"),
        "confidence_score": state.get("confidence_score"),
        "recommendation": state.get("recommendation"),
        "recommendation_type": state.get("recommendation_type"),
        "reasoning_trace": state.get("reasoning_trace"),
        "node_execution_order": state.get("node_execution_order"),
    }
    
    return json.dumps(export_state, indent=2, default=str)


def display_timeline(nodes: list):
    """Display node execution timeline."""
    st.markdown("### 🔄 Reasoning Timeline")
    
    for i, node in enumerate(nodes, 1):
        # Format node name
        node_display = node.replace("_", " ").title()
        
        # Create timeline step
        st.markdown(f"""
        <div class="node-step {'active' if i == len(nodes) else ''}">
            <strong>Step {i}:</strong> {node_display}
        </div>
        """, unsafe_allow_html=True)


def display_state_inspector(state: dict):
    """Display complete state for debugging/explainability."""
    st.markdown("### 🔍 State Inspector")
    
    with st.expander("View Complete Reasoning State", expanded=False):
        st.json(json.loads(export_to_json(state)))


# ============= MAIN UI =============

def main():
    # Stunning Header
    st.markdown('<h1 class="main-header">🧬 MediMind AI</h1>', unsafe_allow_html=True)
    st.markdown('''
    <p class="sub-header">
        <span class="ai-badge">🚀 AI-Powered</span>
        <span class="ai-badge">🔬 Evidence-Based</span>
        <span class="ai-badge">🛡️ Privacy-First</span>
    </p>
    <p class="sub-header" style="margin-top: -1.5rem;">
        Advanced Medical Intelligence • Explainable Reasoning • Real-Time Analysis
    </p>
    ''', unsafe_allow_html=True)
    
    # Enhanced Sidebar
    with st.sidebar:
        st.markdown("## ⚙️ System Control")
        
        # Connection status with premium styling
        ollama_status = Config.validate_ollama_connection()
        if ollama_status:
            st.markdown(f"""
            <div style="background: linear-gradient(135deg, #d4edda 0%, #c3e6cb 100%); 
                        padding: 1rem; border-radius: 10px; border-left: 4px solid #28a745;
                        box-shadow: 0 2px 10px rgba(40, 167, 69, 0.15);">
                <strong style="color: #155724;">✓ AI Engine Active</strong><br>
                <small style="color: #155724;">Model: <code>{Config.OLLAMA_MODEL}</code></small>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div style="background: linear-gradient(135deg, #f8d7da 0%, #f5c6cb 100%); 
                        padding: 1rem; border-radius: 10px; border-left: 4px solid #dc3545;
                        box-shadow: 0 2px 10px rgba(220, 53, 69, 0.15);">
                <strong style="color: #721c24;">❌ Connection Failed</strong><br>
                <small style="color: #721c24;">Check: <code>{Config.OLLAMA_BASE_URL}</code></small>
            </div>
            """, unsafe_allow_html=True)
            st.info("💡 Please ensure Ollama is running and the model is pulled.")
        
        st.markdown("---")
        
        # Options with icons
        st.markdown("### 🎛️ Display Options")
        show_trace = st.checkbox("🧩 Reasoning Trace", value=True)
        show_timeline = st.checkbox("🔄 Execution Timeline", value=True)
        show_state = st.checkbox("🔍 State Inspector", value=False)
        
        st.markdown("---")
        
        # Session info with premium cards
        st.markdown("### 📊 Session Analytics")
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #e3f2fd 0%, #bbdefb 100%); 
                    padding: 1rem; border-radius: 10px; margin: 0.5rem 0;
                    box-shadow: 0 2px 10px rgba(33, 150, 243, 0.1);">
            <strong>💬 Exchanges:</strong> {len(st.session_state.conversation_history)}<br>
            <strong>⏱️ Started:</strong> {st.session_state.session_start.strftime('%H:%M:%S')}
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("🗑️ Clear History", use_container_width=True):
            st.session_state.conversation_history = []
            st.session_state.last_state = None
            st.session_state.session_start = datetime.now()
            st.rerun()
        
        st.markdown("---")
        
        # Graph visualization
        with st.expander("📊 View Workflow Graph"):
            st.code(get_graph_visualization(), language="text")
            st.code(get_graph_visualization(), language="text")
    
    # Main content area
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("## 💬 Conversation")
        
        # Display conversation history
        if st.session_state.conversation_history:
            st.markdown("### 📝 Chat History")
            for msg in st.session_state.conversation_history[-5:]:  # Show last 5 messages
                role_icon = "👤" if msg["role"] == "user" else "🤖"
                timestamp = datetime.fromisoformat(msg["timestamp"]).strftime("%H:%M")
                st.markdown(f"""
                <div style="background: {'linear-gradient(135deg, #e3f2fd 0%, #bbdefb 100%)' if msg['role'] == 'user' else 'linear-gradient(135deg, #f3e5f5 0%, #e1bee7 100%)'}; 
                            padding: 0.8rem 1rem; border-radius: 12px; margin: 0.5rem 0;
                            border-left: 4px solid {'#2196f3' if msg['role'] == 'user' else '#9c27b0'};">
                    <small style="color: #666; font-size: 0.75rem;">{role_icon} {timestamp}</small><br>
                    <span style="color: #333;">{msg['content']}</span>
                </div>
                """, unsafe_allow_html=True)
            st.markdown("---")
        
        # Input area
        user_input = st.text_area(
            "Enter your symptoms or answer follow-up questions:",
            height=100,
            placeholder="Example: I have a headache and mild fever for 2 days",
            key="symptom_input"
        )
        
        col_btn1, col_btn2 = st.columns([1, 4])
        
        with col_btn1:
            analyze_button = st.button("🔍 Analyze", type="primary", use_container_width=True)
        
        with col_btn2:
            if st.session_state.last_state:
                if st.download_button(
                    label="💾 Export JSON",
                    data=export_to_json(st.session_state.last_state),
                    file_name=f"medical_reasoning_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                    mime="application/json",
                    use_container_width=True
                ):
                    st.success("✓ Exported!")
        
        # Process input
        if analyze_button and user_input.strip():
            if not ollama_status:
                st.error("❌ Cannot connect to Ollama. Please check the connection in the sidebar.")
            else:
                with st.spinner("⚙️ Analyzing symptoms..."):
                    try:
                        # Run reasoning
                        state = run_medical_reasoning(user_input, st.session_state.conversation_history)
                        
                        # Store state
                        st.session_state.last_state = state
                        
                        # Update history
                        st.session_state.conversation_history.append({
                            "role": "user",
                            "content": user_input,
                            "timestamp": datetime.now().isoformat()
                        })
                        
                        st.success("✓ Analysis complete!")
                        
                    except Exception as e:
                        st.error(f"❌ Error during analysis: {str(e)}")
                        st.exception(e)
        
        # Display results
        if st.session_state.last_state:
            state = st.session_state.last_state
            
            st.markdown("---")
            st.markdown("## 📋 Results")
            
            # Debug information (collapsible)
            with st.expander("🔍 Debug Info - View State Details"):
                st.json({
                    "confidence_score": state.get("confidence_score"),
                    "possible_conditions": state.get("possible_conditions", []),
                    "node_execution_order": state.get("node_execution_order", [])
                })
            
            # Emergency check
            if state.get("is_emergency") or state.get("red_flags"):
                st.markdown("""
                <div class="emergency-box">
                    <h3>🚨 MEDICAL EMERGENCY DETECTED</h3>
                    <p>IMMEDIATE ACTION REQUIRED - See recommendation below</p>
                </div>
                """, unsafe_allow_html=True)
            
            # Symptoms
            symptoms = state.get("extracted_symptoms", [])
            if symptoms:
                st.markdown("### 🧾 Observed Symptoms")
                cols = st.columns(min(len(symptoms), 3))
                for i, symptom in enumerate(symptoms):
                    with cols[i % 3]:
                        st.markdown(f"""
                        <div style="background: linear-gradient(135deg, #e3f2fd 0%, #bbdefb 100%); 
                                    padding: 0.8rem; border-radius: 10px; border-left: 4px solid #2196f3;
                                    color: #1565c0; font-weight: 500;">
                            • {symptom}
                        </div>
                        """, unsafe_allow_html=True)
            
            # Metrics row with enhanced styling
            st.markdown("### 📊 Key Metrics")
            metric_col1, metric_col2, metric_col3 = st.columns(3)
            
            with metric_col1:
                duration = state.get("symptom_duration", "unknown")
                st.markdown(f"""
                <div style="background: linear-gradient(135deg, #fff3e0 0%, #ffe0b2 100%); 
                            padding: 1.2rem; border-radius: 12px; text-align: center;
                            border: 2px solid #ff9800; box-shadow: 0 2px 8px rgba(255, 152, 0, 0.15);">
                    <div style="font-size: 0.9rem; color: #e65100; font-weight: 600;">⏱️ Duration</div>
                    <div style="font-size: 1.5rem; color: #e65100; font-weight: 700; margin-top: 0.5rem;">{duration}</div>
                </div>
                """, unsafe_allow_html=True)
            
            with metric_col2:
                severity = state.get("severity_level", "unknown")
                severity_str = severity if isinstance(severity, str) else severity.value
                st.markdown(f"""
                <div style="background: linear-gradient(135deg, #f3e5f5 0%, #e1bee7 100%); 
                            padding: 1.2rem; border-radius: 12px; text-align: center;
                            border: 2px solid #9c27b0; box-shadow: 0 2px 8px rgba(156, 39, 176, 0.15);">
                    <div style="font-size: 0.9rem; color: #6a1b9a; font-weight: 600;">📊 Severity</div>
                    <div style="font-size: 1.5rem; color: #6a1b9a; font-weight: 700; margin-top: 0.5rem;">{severity_str.title()}</div>
                </div>
                """, unsafe_allow_html=True)
            
            with metric_col3:
                # Try to get confidence from multiple sources
                confidence = state.get("confidence_score", 0.0)
                
                # If no global confidence, try to get from first condition
                if confidence == 0.0 or confidence is None:
                    conditions = state.get("possible_conditions", [])
                    if conditions and len(conditions) > 0:
                        confidence = conditions[0].get('confidence', 0.0)
                
                confidence_pct = int(confidence * 100) if confidence and confidence > 0 else 0
                confidence_color = "#2e7d32" if confidence >= 0.7 else "#f57c00" if confidence >= 0.4 else "#d32f2f"
                
                st.markdown(f"""
                <div style="background: linear-gradient(135deg, #e8f5e9 0%, #c8e6c9 100%); 
                            padding: 1.2rem; border-radius: 12px; text-align: center;
                            border: 2px solid {confidence_color}; box-shadow: 0 2px 8px rgba(46, 125, 50, 0.15);">
                    <div style="font-size: 0.9rem; color: {confidence_color}; font-weight: 600;">📈 Confidence</div>
                    <div style="font-size: 1.5rem; color: {confidence_color}; font-weight: 700; margin-top: 0.5rem;">{confidence_pct}%</div>
                </div>
                """, unsafe_allow_html=True)
            
            # Red flags
            red_flags = state.get("red_flags", [])
            if red_flags:
                st.markdown("### ⚠️ Red Flags")
                for flag in red_flags:
                    st.error(f"🚨 {flag}")
            
            # Follow-up questions
            followup = state.get("followup_questions", [])
            if followup:
                st.markdown("### ❓ I need more information")
                st.markdown(f"""
                <div style="background: linear-gradient(135deg, #fff3e0 0%, #ffe0b2 100%); 
                            padding: 1.5rem; border-radius: 15px; border-left: 4px solid #ff9800;
                            box-shadow: 0 4px 20px rgba(255, 152, 0, 0.15);">
                    <p style="color: #e65100; font-size: 1.05rem; font-weight: 500; margin-bottom: 1rem;">
                        To provide better assessment, please answer:
                    </p>
                """, unsafe_allow_html=True)
                for i, question in enumerate(followup, 1):
                    st.markdown(f"**{i}.** {question}")
                st.markdown('</div>', unsafe_allow_html=True)
                st.info("💡 Type your answers in the conversation box above and click Analyze again.")
                
                # Don't show conditions if we're asking for more info
                return
            
            # Possible conditions
            conditions = state.get("possible_conditions", [])
            if conditions:
                st.markdown("### 🧠 Possible Conditions")
                st.caption("*These are hypotheses, NOT diagnoses*")
                
                for i, cond in enumerate(conditions, 1):
                    with st.expander(f"{i}. {cond['condition_name']} - {int(cond['confidence']*100)}%"):
                        st.progress(cond['confidence'])
                        st.markdown(f"**Reasoning:** {cond['reasoning']}")
                        st.markdown(f"**Supporting Symptoms:** {', '.join(cond['supporting_symptoms'])}")
                        st.markdown(f"**Typical Duration:** {cond.get('typical_duration', 'Varies')}")
            
            # Recommendation with enhanced styling
            recommendation = state.get("recommendation", "")
            rec_type = state.get("recommendation_type", RecommendationType.MONITOR)
            
            st.markdown("### 🩺 Recommended Next Step")
            
            if rec_type == RecommendationType.EMERGENCY:
                st.markdown(f"""
                <div style="background: linear-gradient(135deg, #ffebee 0%, #ffcdd2 100%); 
                            border: 3px solid #d32f2f; border-radius: 15px; padding: 1.5rem;
                            color: #b71c1c; font-weight: 600; font-size: 1.05rem;
                            box-shadow: 0 8px 32px rgba(211, 47, 47, 0.25);">
                    {recommendation}
                </div>
                """, unsafe_allow_html=True)
            elif rec_type == RecommendationType.URGENT_CARE:
                st.markdown(f"""
                <div style="background: linear-gradient(135deg, #fff3e0 0%, #ffe0b2 100%); 
                            border: 3px solid #f57c00; border-radius: 15px; padding: 1.5rem;
                            color: #e65100; font-weight: 500; font-size: 1.05rem;
                            box-shadow: 0 4px 20px rgba(245, 124, 0, 0.2);">
                    {recommendation}
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div style="background: linear-gradient(135deg, #e8f5e9 0%, #c8e6c9 100%); 
                            border: 3px solid #388e3c; border-radius: 15px; padding: 1.5rem;
                            color: #1b5e20; font-weight: 500; font-size: 1.05rem;
                            box-shadow: 0 4px 20px rgba(56, 142, 60, 0.15);">
                    {recommendation}
                </div>
                """, unsafe_allow_html=True)
            
            # Timeline
            if show_timeline:
                nodes = state.get("node_execution_order", [])
                if nodes:
                    display_timeline(nodes)
            
            # Reasoning trace
            if show_trace:
                trace = state.get("reasoning_trace", [])
                if trace:
                    st.markdown("### 🧩 Reasoning Trace")
                    with st.expander("View detailed reasoning steps"):
                        for i, step in enumerate(trace, 1):
                            st.markdown(f"**{i}.** {step}")
            
            # State inspector
            if show_state:
                display_state_inspector(state)
    
    with col2:
        st.markdown("## 📜 Conversation History")
        
        if st.session_state.conversation_history:
            for i, exchange in enumerate(reversed(st.session_state.conversation_history[-10:])):
                role = exchange.get("role", "user")
                content = exchange.get("content", "")
                timestamp = exchange.get("timestamp", "")
                
                if role == "user":
                    st.markdown(f"**You** ({timestamp[11:19] if timestamp else ''}):")
                    st.info(content[:200] + "..." if len(content) > 200 else content)
                else:
                    st.markdown(f"**Assistant** ({timestamp[11:19] if timestamp else ''}):")
                    st.success(content[:200] + "..." if len(content) > 200 else content)
                
                st.markdown("---")
        else:
            st.info("No conversation history yet. Describe your symptoms above to begin.")
    
    # Premium Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; padding: 2rem; background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%); 
                border-radius: 15px; margin-top: 2rem;">
        <p style="font-family: 'Poppins', sans-serif; font-size: 1.1rem; color: #1f2937; font-weight: 600; margin-bottom: 0.5rem;">
            🧬 MediMind AI - Next-Generation Medical Intelligence
        </p>
        <p style="color: #6b7280; font-size: 0.9rem; margin-top: 0.5rem;">
            Powered by <strong>LangGraph</strong> &bull; <strong>Local LLM</strong> &bull; <strong>Advanced Reasoning</strong>
        </p>
        <p style="color: #9ca3af; font-size: 0.85rem; margin-top: 1rem;">
            ⚠️ For educational and demonstration purposes only &bull; Not a medical device<br>
            Built with &hearts; by AI Research Team
        </p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
