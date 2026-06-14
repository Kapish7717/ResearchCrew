import os
import sys
import time
import re
import queue
import threading
import streamlit as st
from dotenv import load_dotenv

# Load env variables
load_dotenv()

# Ensure the root folder is in the python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import the crew creation function
try:
    from agent import create_research_crew
except ImportError:
    st.error("Could not import crew setup from agent.py. Ensure agent.py is in the same folder.")

# ==========================================
# 1. Page Configuration & Custom CSS
# ==========================================

st.set_page_config(
    page_title="Auto Research Brief - CrewAI",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom premium styling
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Fira+Code:wght@400;500&family=Outfit:wght@300;400;600;800&display=swap');

    /* Global Typography */
    html, body, [class*="css"] {
        font-family: 'Outfit', sans-serif;
    }
    
    code, pre, [class*="code"] {
        font-family: 'Fira Code', monospace !important;
        font-size: 14px !important;
    }

    /* Main Container Styles */
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 1200px;
    }

    /* Title Styling */
    .title-gradient {
        background: linear-gradient(135deg, #00f2fe 0%, #4facfe 50%, #7f00ff 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
        font-size: 3rem;
        margin-bottom: 0.2rem;
        text-align: center;
        letter-spacing: -1px;
    }
    
    .subtitle-text {
        color: #a0aec0;
        font-size: 1.1rem;
        text-align: center;
        margin-bottom: 2.5rem;
        font-weight: 300;
    }

    /* Glassmorphic Cards */
    .glass-card {
        background: rgba(17, 24, 39, 0.45);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        padding: 24px;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.25);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        margin-bottom: 20px;
    }
    
    .glass-card-header {
        color: #00f2fe;
        font-weight: 600;
        font-size: 1.25rem;
        margin-bottom: 15px;
        border-bottom: 1px solid rgba(255, 255, 255, 0.08);
        padding-bottom: 8px;
    }

    /* Log Console Styling */
    .console-container {
        background-color: #0d1117 !important;
        border: 1px solid #30363d;
        border-radius: 8px;
        padding: 10px;
    }
    
    /* Document Display Styling */
    .document-rendered {
        background: rgba(22, 27, 34, 0.7);
        border-radius: 12px;
        border: 1px solid rgba(255, 255, 255, 0.05);
        padding: 30px;
        font-size: 1.05rem;
        line-height: 1.6;
        color: #e6edf3;
    }
    
    .document-rendered h1, .document-rendered h2, .document-rendered h3 {
        color: #00f2fe;
        font-weight: 600;
        margin-top: 1.5em;
        margin-bottom: 0.5em;
    }
    
    .document-rendered h1 {
        border-bottom: 2px solid rgba(0, 242, 254, 0.3);
        padding-bottom: 10px;
        font-size: 2rem;
    }
    
    .document-rendered hr {
        border-color: rgba(255, 255, 255, 0.1);
    }

    /* Agent Step Card Styles */
    .agent-step-card {
        background: rgba(17, 24, 39, 0.65);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 16px;
        border-left: 6px solid #4a5568;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.2);
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        animation: slideIn 0.4s ease-out;
    }
    
    @keyframes slideIn {
        from { transform: translateY(15px); opacity: 0; }
        to { transform: translateY(0); opacity: 1; }
    }
    
    .agent-step-card:hover {
        transform: translateY(-2px);
        border-top: 1px solid rgba(255, 255, 255, 0.1);
        box-shadow: 0 12px 40px rgba(0, 0, 0, 0.3);
    }
    
    .agent-researcher {
        border-left-color: #00f2fe;
        background: linear-gradient(90deg, rgba(0, 242, 254, 0.03) 0%, rgba(17, 24, 39, 0.65) 100%);
    }
    
    .agent-critic {
        border-left-color: #ffb703;
        background: linear-gradient(90deg, rgba(255, 183, 3, 0.03) 0%, rgba(17, 24, 39, 0.65) 100%);
    }
    
    .agent-writer {
        border-left-color: #7f00ff;
        background: linear-gradient(90deg, rgba(127, 0, 255, 0.03) 0%, rgba(17, 24, 39, 0.65) 100%);
    }
    
    .agent-badge {
        font-weight: 700;
        font-size: 0.85rem;
        padding: 4px 12px;
        border-radius: 20px;
        display: inline-block;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    .badge-researcher {
        background: rgba(0, 242, 254, 0.12);
        color: #00f2fe;
        border: 1px solid rgba(0, 242, 254, 0.25);
    }
    
    .badge-critic {
        background: rgba(255, 183, 3, 0.12);
        color: #ffb703;
        border: 1px solid rgba(255, 183, 3, 0.25);
    }
    
    .badge-writer {
        background: rgba(127, 0, 255, 0.12);
        color: #b76eff;
        border: 1px solid rgba(127, 0, 255, 0.25);
    }
    
    .step-type-badge {
        font-size: 0.75rem;
        color: #718096;
        background: rgba(255, 255, 255, 0.05);
        padding: 3px 10px;
        border-radius: 6px;
        border: 1px solid rgba(255, 255, 255, 0.05);
    }
    
    .agent-thought {
        font-size: 0.95rem;
        color: #cbd5e0;
        line-height: 1.6;
        margin-top: 14px;
        white-space: pre-wrap;
    }
    
    .agent-tool-call {
        margin-top: 14px;
        background: rgba(0, 0, 0, 0.35);
        border: 1px dashed rgba(255, 255, 255, 0.08);
        border-radius: 8px;
        padding: 12px 16px;
    }
    
    .tool-title {
        color: #e2e8f0;
        font-size: 0.85rem;
        font-weight: 600;
        margin-bottom: 6px;
    }
    
    .tool-input {
        font-family: 'Fira Code', monospace !important;
        font-size: 0.8rem !important;
        color: #a0aec0;
        word-break: break-all;
    }
    
    /* Keyframes for Pulsing dynamic status indicators */
    @keyframes pulse-cyan {
        0% { box-shadow: 0 0 0 0 rgba(0, 242, 254, 0.5); }
        70% { box-shadow: 0 0 0 10px rgba(0, 242, 254, 0); }
        100% { box-shadow: 0 0 0 0 rgba(0, 242, 254, 0); }
    }
    @keyframes pulse-amber {
        0% { box-shadow: 0 0 0 0 rgba(255, 183, 3, 0.5); }
        70% { box-shadow: 0 0 0 10px rgba(255, 183, 3, 0); }
        100% { box-shadow: 0 0 0 0 rgba(255, 183, 3, 0); }
    }
    @keyframes pulse-purple {
        0% { box-shadow: 0 0 0 0 rgba(127, 0, 255, 0.5); }
        70% { box-shadow: 0 0 0 10px rgba(127, 0, 255, 0); }
        100% { box-shadow: 0 0 0 0 rgba(127, 0, 255, 0); }
    }
    
    .pulse-cyan-indicator {
        animation: pulse-cyan 2s infinite;
        border: 2px solid #00f2fe;
    }
    .pulse-amber-indicator {
        animation: pulse-amber 2s infinite;
        border: 2px solid #ffb703;
    }
    .pulse-purple-indicator {
        animation: pulse-purple 2s infinite;
        border: 2px solid #7f00ff;
    }
</style>
""", unsafe_allow_html=True)

# ==========================================
# 2. Thread-Safe stdout Redirector
# ==========================================

class StreamlitStdoutRedirector:
    """
    Redirects stdout to a queue so it can be streamed to a Streamlit code container.
    Also removes ANSI escape codes (color styling) for clean text rendering.
    """
    def __init__(self, placeholder):
        self.placeholder = placeholder
        self.content = ""
        self.queue = queue.Queue()
        self._old_stdout = sys.stdout
        self.ansi_escape = re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])')
        
    def write(self, text):
        self.queue.put(text)
        self._old_stdout.write(text)
        
    def flush(self):
        self._old_stdout.flush()
        
    def update_ui(self):
        changed = False
        while not self.queue.empty():
            try:
                text = self.queue.get_nowait()
                if text == '\n' and self.content.endswith('\n\n'):
                    continue
                self.content += text
                changed = True
            except queue.Empty:
                break
        if changed:
            clean_content = self.ansi_escape.sub('', self.content)
            self.placeholder.code(clean_content, language="bash")

    def __enter__(self):
        sys.stdout = self
        return self
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        sys.stdout = self._old_stdout

# ==========================================
# 3. Sidebar Configuration Layout
# ==========================================

st.sidebar.markdown("""
<div style="text-align: center; padding: 10px 0;">
    <h2 style="color: #00f2fe; margin-bottom: 5px;">🔧 Engine Control</h2>
    <p style="color: #a0aec0; font-size: 0.9rem;">Configure LLM & API Access</p>
</div>
""", unsafe_allow_html=True)

provider = st.sidebar.selectbox(
    "Select LLM Provider",
    options=["Gemini (Recommended)", "OpenAI", "Groq"],
    index=0
)

if "Gemini" in provider:
    llm_provider = "gemini"
elif "OpenAI" in provider:
    llm_provider = "openai"
else:
    llm_provider = "groq"

if llm_provider == "gemini":
    model_options = [
        "gemini-1.5-flash",
        "gemini-1.5-pro",
        "gemini-2.0-flash"
    ]
    model_name = st.sidebar.selectbox("Select Model", options=model_options, index=0)
    
    env_gemini_key = os.environ.get("GEMINI_API_KEY", "")
    key_placeholder = "Enter GEMINI_API_KEY..." if not env_gemini_key else "Loaded from .env"
    api_key_input = st.sidebar.text_input(
        "Gemini API Key",
        value=env_gemini_key,
        placeholder=key_placeholder,
        type="password"
    )
    api_key = api_key_input if api_key_input else env_gemini_key

elif llm_provider == "openai":
    model_options = [
        "gpt-4o-mini",
        "gpt-4o",
        "gpt-3.5-turbo"
    ]
    model_name = st.sidebar.selectbox("Select Model", options=model_options, index=0)
    
    env_openai_key = os.environ.get("OPENAI_API_KEY", "")
    key_placeholder = "Enter OPENAI_API_KEY..." if not env_openai_key else "Loaded from .env"
    api_key_input = st.sidebar.text_input(
        "OpenAI API Key",
        value=env_openai_key,
        placeholder=key_placeholder,
        type="password"
    )
    api_key = api_key_input if api_key_input else env_openai_key

else:
    model_options = [
        "llama-3.3-70b-versatile",
        "llama3-70b-8192",
        "llama3-8b-8192",
        "mixtral-8x7b-32768"
    ]
    model_name = st.sidebar.selectbox("Select Model", options=model_options, index=0)
    
    env_groq_key = os.environ.get("GROQ_API_KEY", "")
    key_placeholder = "Enter GROQ_API_KEY..." if not env_groq_key else "Loaded from .env"
    api_key_input = st.sidebar.text_input(
        "Groq API Key",
        value=env_groq_key,
        placeholder=key_placeholder,
        type="password"
    )
    api_key = api_key_input if api_key_input else env_groq_key

# --- Tavily Configuration Section ---
st.sidebar.markdown("---")
st.sidebar.markdown("<h4 style='color: #00f2fe; margin-top: 0;'>🔍 Web Search Engine</h4>", unsafe_allow_html=True)
env_tavily_key = os.environ.get("TAVILY_API_KEY", "")
tavily_placeholder = "Using DuckDuckGo (Free)" if not env_tavily_key else "Tavily Loaded from .env"
tavily_key_input = st.sidebar.text_input(
    "Tavily API Key (Optional)",
    value=env_tavily_key,
    placeholder=tavily_placeholder,
    type="password"
)
tavily_api_key = tavily_key_input if tavily_key_input else env_tavily_key
if tavily_api_key:
    os.environ["TAVILY_API_KEY"] = tavily_api_key

st.sidebar.markdown("""
---
<div style="background: rgba(255,255,255,0.02); border-radius: 8px; padding: 15px; border: 1px solid rgba(255,255,255,0.05);">
    <h4 style="color: #00f2fe; margin-top: 0;">🤖 Agent Roles</h4>
    <ul style="padding-left: 18px; font-size: 0.85rem; color: #cbd5e0;">
        <li><b>Researcher:</b> Searches web pages and extracts raw facts & figures.</li>
        <li><b>Critic:</b> Critiques findings, detects contradictions, and performs gap searches.</li>
        <li><b>Writer:</b> Synthesizes sections into a readable markdown report with citations.</li>
    </ul>
    <small style="color: #718096;">*Defaults to DuckDuckGo if no Tavily API Key is set.</small>
</div>
""", unsafe_allow_html=True)

# ==========================================
# 4. Body Content Layout & Dynamic Renderers
# ==========================================

st.markdown('<div class="title-gradient">Auto Research Brief</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle-text">A Multi-Agent CrewAI Pipeline for Exhaustive and Verified Technical Briefs</div>', unsafe_allow_html=True)

col_main, col_visual = st.columns([5, 3])

# Initialize thread safe queues and states
agent_steps_queue = queue.Queue()

if 'agent_steps' not in st.session_state:
    st.session_state['agent_steps'] = []
if 'current_stage' not in st.session_state:
    st.session_state['current_stage'] = 0
if 'running' not in st.session_state:
    st.session_state['running'] = False

# Step tracking callback definition
def crew_step_callback(step_output, agent_name):
    try:
        step_type = type(step_output).__name__
        tool = getattr(step_output, "tool", None)
        tool_input = getattr(step_output, "tool_input", None)
        log = getattr(step_output, "log", "")
        
        # Clean thoughts and remove formatting
        thought = ""
        if log:
            clean_log = re.sub(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])', '', log)
            # Find Thought: section
            thought_match = re.search(r"Thought:\s*(.*?)(?=(?:Action:|Action Input:|$))", clean_log, re.DOTALL | re.IGNORECASE)
            if thought_match:
                thought = thought_match.group(1).strip()
            else:
                thought = clean_log.strip()
        
        step_data = {
            "agent": agent_name,
            "type": step_type,
            "tool": tool,
            "tool_input": str(tool_input) if tool_input else None,
            "thought": thought
        }
        
        # Capture observation output if it exists
        if hasattr(step_output, "return_values"):
            step_data["return_values"] = step_output.return_values
            if "output" in step_output.return_values:
                step_data["output"] = step_output.return_values["output"]
                
        agent_steps_queue.put(step_data)
    except Exception as e:
        agent_steps_queue.put({
            "agent": agent_name,
            "type": "Error",
            "thought": f"Error parsing execution step: {e}"
        })

# Render pipeline status card on the right column
def render_pipeline_status():
    stage = st.session_state.get('current_stage', 0)
    
    def get_step_html(step_num, title, desc, active_stage, pulse_class):
        is_completed = step_num < active_stage
        is_active = step_num == active_stage
        
        if is_completed:
            circle_bg = "background: #48bb78;"
            circle_color = "color: white;"
            circle_border = ""
            icon_content = "✓"
            text_color = "color: #48bb78;"
            pulse_style = ""
        elif is_active:
            circle_bg = "background: #2D3748;"
            circle_color = "color: white;"
            circle_border = f"border: 2px solid {pulse_class['color']};"
            icon_content = str(step_num)
            text_color = "color: white; font-weight: bold;"
            pulse_style = f"animation: {pulse_class['animation']} 2s infinite;"
        else:
            circle_bg = "background: #1a202c;"
            circle_color = "color: #4a5568;"
            circle_border = "border: 1px solid #2d3748;"
            icon_content = str(step_num)
            text_color = "color: #718096;"
            pulse_style = ""
            
        return f"""
        <div style="display: flex; align-items: center; gap: 15px;">
            <div style="{circle_bg} {circle_border} border-radius: 50%; width: 34px; height: 34px; display: flex; align-items: center; justify-content: center; font-weight: bold; {circle_color} {pulse_style}">
                {icon_content}
            </div>
            <div>
                <b style="{text_color}">{title}</b><br>
                <small style="color: #a0aec0;">{desc}</small>
            </div>
        </div>
        """
        
    research_pulse = {"color": "#00f2fe", "animation": "pulse-cyan"}
    critic_pulse = {"color": "#ffb703", "animation": "pulse-amber"}
    writer_pulse = {"color": "#7f00ff", "animation": "pulse-purple"}
    
    def get_line_html(after_step, active_stage):
        is_completed = after_step < active_stage
        color = "#48bb78" if is_completed else "rgba(255,255,255,0.15)"
        style = "solid" if is_completed else "dashed"
        return f'<div style="border-left: 2px {style} {color}; height: 25px; margin-left: 16px; margin-top: 4px; margin-bottom: 4px;"></div>'

    html_content = f"""
    <div style="display: flex; flex-direction: column; gap: 2px; padding: 5px;">
        {get_step_html(1, "Web Research", "Gathering initial facts & links", stage, research_pulse)}
        {get_line_html(1, stage)}
        {get_step_html(2, "Critique & Refinement", "Finding gaps & double-checking data", stage, critic_pulse)}
        {get_line_html(2, stage)}
        {get_step_html(3, "Executive Synthesis", "Generating final Markdown document", stage, writer_pulse)}
    </div>
    """
    
    with pipeline_status_placeholder.container():
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown('<div class="glass-card-header">🔬 Pipeline Status</div>', unsafe_allow_html=True)
        st.markdown(html_content, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

# Render live step list card on the main column
def render_steps_live():
    steps = st.session_state.get('agent_steps', [])
    with steps_area.container():
        if not steps:
            if st.session_state.get('running', False):
                st.markdown("""
                <div style="text-align: center; padding: 40px; color: #718096; border: 1px dashed rgba(255,255,255,0.08); border-radius: 12px; background: rgba(17,24,39,0.25); margin-bottom: 20px;">
                    <div class="pulse-cyan-indicator" style="width: 40px; height: 40px; border-radius: 50%; display: flex; align-items: center; justify-content: center; margin: 0 auto 15px auto;">
                        <span style="color: #00f2fe; font-size: 1.25rem;">⏳</span>
                    </div>
                    <div style="font-weight: 600; color: #e2e8f0; margin-bottom: 5px;">Starting Research Pipeline...</div>
                    <small style="color: #a0aec0;">Agents are initializing their engines and preparing strategies</small>
                </div>
                """, unsafe_allow_html=True)
            return
            
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown('<div class="glass-card-header" style="border: none; margin-bottom: 10px; color: #00f2fe; padding-bottom: 0;">👁️ Live Agent Collaborations</div>', unsafe_allow_html=True)
        for step in steps:
            agent = step.get("agent", "Unknown")
            agent_lower = agent.lower()
            step_type = step.get("type", "AgentAction")
            thought = step.get("thought", "")
            tool = step.get("tool")
            tool_input = step.get("tool_input")
            output = step.get("output")
            
            icon = "🔍"
            if agent_lower == "critic":
                icon = "⚖️"
            elif agent_lower == "writer":
                icon = "✍️"
                
            tool_html = ""
            if tool:
                tool_html = f"""
                <div class="agent-tool-call">
                    <div class="tool-title">🛠️ Invoked Tool: <code style="color:#00f2fe; background:transparent; padding:0; font-family:'Fira Code', monospace; font-size: 0.8rem !important;">{tool}</code></div>
                    <div class="tool-input"><b>Input parameters:</b> <code style="color:#a0aec0; background:transparent; padding:0; font-family:'Fira Code', monospace; font-size: 0.8rem !important;">{tool_input}</code></div>
                </div>
                """
                
            output_html = ""
            if output:
                output_str = str(output)
                if len(output_str) > 400:
                    output_str = output_str[:400] + "\n... [truncated]"
                output_html = f"""
                <div style="margin-top: 10px; padding: 10px; background: rgba(0, 0, 0, 0.25); border-radius: 8px; border-left: 3px solid #48bb78;">
                    <div style="font-size: 0.8rem; font-weight: 600; color: #48bb78; margin-bottom: 4px;">📥 Observation:</div>
                    <pre style="margin: 0; white-space: pre-wrap; font-size: 0.8rem; color: #cbd5e0; background: transparent; padding: 0; border: none; font-family:'Fira Code', monospace;">{output_str}</pre>
                </div>
                """
                
            st.markdown(f"""
            <div class="agent-step-card agent-{agent_lower}">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <span class="agent-badge badge-{agent_lower}">{icon} {agent}</span>
                    <span class="step-type-badge">{step_type}</span>
                </div>
                <div class="agent-thought">
                    {thought}
                </div>
                {tool_html}
                {output_html}
            </div>
            """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

with col_main:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown('<div class="glass-card-header">⚡ Create New Brief</div>', unsafe_allow_html=True)
    
    topic = st.text_input(
        "What topic do you want to research?",
        value="Recent Breakthroughs in Fusion Energy (2025-2026)",
        placeholder="E.g., Quantum Computing hardware breakthroughs, Next.js 15 routing, etc."
    )
    
    run_btn = st.button("🚀 Kickoff Research Crew", use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Live steps location
    steps_area = st.empty()
    render_steps_live()

with col_visual:
    pipeline_status_placeholder = st.empty()
    render_pipeline_status()

# ==========================================
# 5. Core Execution Loop
# ==========================================

if run_btn:
    if not api_key:
        st.error(f"Error: API Key is required for {provider}. Please check the sidebar to configure it.")
    elif not topic:
        st.warning("Please enter a research topic to continue.")
    else:
        # Reset state parameters for a fresh kickoff
        st.session_state['agent_steps'] = []
        st.session_state['current_stage'] = 1
        st.session_state['running'] = True
        st.session_state.pop('brief', None)
        
        render_pipeline_status()
        render_steps_live()
        
        # Collapsible log container for stdout redirect
        log_expander = st.expander("📺 View Raw Execution Console Log", expanded=False)
        with log_expander:
            log_placeholder = st.empty()
            
        redirector = StreamlitStdoutRedirector(log_placeholder)
        result_holder = {}
        
        def execute_pipeline():
            try:
                crew = create_research_crew(
                    topic=topic,
                    llm_provider=llm_provider,
                    model_name=model_name,
                    api_key=api_key,
                    step_callback=crew_step_callback
                )
                result_holder['result'] = crew.kickoff()
                result_holder['status'] = 'success'
            except Exception as ex:
                result_holder['error'] = str(ex)
                result_holder['status'] = 'error'

        crew_thread = threading.Thread(target=execute_pipeline)
        
        with redirector:
            crew_thread.start()
            while crew_thread.is_alive():
                # Read from queue and append steps
                has_updates = False
                while not agent_steps_queue.empty():
                    try:
                        new_step = agent_steps_queue.get_nowait()
                        st.session_state['agent_steps'].append(new_step)
                        
                        # Set stages dynamically
                        agent_name = new_step.get("agent", "")
                        if agent_name == "Researcher":
                            st.session_state['current_stage'] = 1
                        elif agent_name == "Critic":
                            st.session_state['current_stage'] = 2
                        elif agent_name == "Writer":
                            st.session_state['current_stage'] = 3
                        has_updates = True
                    except queue.Empty:
                        break
                
                # Update UI periodically
                redirector.update_ui()
                render_pipeline_status()
                render_steps_live()
                time.sleep(0.3)
            
            # Fetch remaining items after termination
            while not agent_steps_queue.empty():
                try:
                    new_step = agent_steps_queue.get_nowait()
                    st.session_state['agent_steps'].append(new_step)
                    
                    agent_name = new_step.get("agent", "")
                    if agent_name == "Researcher":
                        st.session_state['current_stage'] = 1
                    elif agent_name == "Critic":
                        st.session_state['current_stage'] = 2
                    elif agent_name == "Writer":
                        st.session_state['current_stage'] = 3
                except queue.Empty:
                    break
            
            redirector.update_ui()
            
        st.session_state['running'] = False
        
        if result_holder.get('status') == 'success':
            st.session_state['current_stage'] = 4 # Complete
            render_pipeline_status()
            render_steps_live()
            st.success("Successfully generated research brief!")
            st.session_state['brief'] = result_holder['result']
            st.session_state['topic'] = topic
            try:
                st.rerun()
            except AttributeError:
                st.experimental_rerun()
        else:
            st.session_state['current_stage'] = 0 # Idle/Reset
            render_pipeline_status()
            render_steps_live()
            st.error(f"Execution Error: {result_holder.get('error')}")
            
# ==========================================
# 6. Render Generated Brief Results
# ==========================================

if 'brief' in st.session_state:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown('<div class="glass-card-header">📄 Synthesized Research Brief</div>', unsafe_allow_html=True)
    
    brief_data = str(st.session_state['brief'])
    topic_clean = "".join(c for c in st.session_state['topic'].replace(' ', '_').lower() if c.isalnum() or c == '_')
    filename = f"research_brief_{topic_clean}.md"
    
    st.download_button(
        label="📥 Download Markdown Document",
        data=brief_data,
        file_name=filename,
        mime="text/markdown",
        use_container_width=True
    )
    
    st.markdown("<div class='document-rendered'>", unsafe_allow_html=True)
    st.markdown(brief_data)
    st.markdown("</div>", unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)
