##To Host the website
##streamlit run app7.py

import streamlit as st
import numpy as np
import matplotlib.pyplot as plt

# --- Page Config ---
st.set_page_config(page_title="Tool Wear & Tool Life Analysis", layout="wide")

# --- Sidebar Sliders ---
st.sidebar.header("CUTTING PARAMETERS")
v = st.sidebar.slider("Cutting speed v (m/min)", 50, 500, 150)
f = st.sidebar.slider("Feed rate f (mm/rev)", 0.05, 0.50, 0.15)
d = st.sidebar.slider("Depth of cut d (mm)", 0.5, 5.0, 1.5)

st.sidebar.divider()
st.sidebar.header("MATERIAL CONSTANTS")
n = st.sidebar.slider("Taylor exponent n", 0.05, 0.50, 0.25)
a = st.sidebar.slider("Feed exponent m", 0.0, 1.0, 0.5)
b = st.sidebar.slider("Depth exponent p", 0.0, 0.5, 0.2)
C = st.sidebar.slider("Taylor constant C", 100, 1500, 300)

st.sidebar.divider()
vb_max = st.sidebar.slider("Max flank wear VB_max (mm)", 0.1, 1.0, 0.4)
t_machining = st.sidebar.slider("Current machining time (min)", 0, 200, 15)

# --- Math Logic ---
def calc_tool_life(v_val, f_val, d_val):
    denom = (v_val * (f_val**a) * (d_val**b))
    return (C / denom)**(1/n) if denom > 0 else 0

tool_life_T = calc_tool_life(v, f, d)
remaining_time = max(tool_life_T - t_machining, 0)
current_vb = min((t_machining / tool_life_T) * vb_max, vb_max) if tool_life_T > 0 else vb_max
wear_percent = (current_vb / vb_max) * 100

# --- Status & Color Logic ---
# Logic for the Progress Bar Color
if wear_percent >= 100:
    bar_color = "#FF0000" # Red
elif wear_percent >= 80:
    bar_color = "#FFA500" # Orange
else:
    bar_color = "#28a745" # Green

# --- Inject Dynamic CSS for Progress Bar ---
st.markdown(f"""
    <style>
    .stProgress > div > div > div > div {{
        background-color: {bar_color} !important;
    }}
    </style>
    """, unsafe_allow_html=True)

st.title("Tool Wear & Tool Life Analysis")

# --- Results Metrics ---
col1, col2, col3 = st.columns(3)
col1.metric("Tool Life (T)", f"{tool_life_T:.1f} min")
col2.metric("Remaining Time", f"{remaining_time:.1f} min")
col3.metric("Current Wear (VB)", f"{current_vb:.3f} mm")

# --- Progress Bar Section ---
st.write(f"**FLANK WEAR PROGRESS: {wear_percent:.1f}% (Current VB: {current_vb:.3f} mm)**")
st.progress(min(wear_percent / 100, 1.0))

# --- Integrated Alert Status Box ---
# This matches the images provided (Success/Warning/Error boxes)
if wear_percent >= 100:
    st.error(f"🚨 CRITICAL: FLANK WEAR PROGRESS {wear_percent:.1f}% - REPLACE TOOL")
elif wear_percent >= 80:
    st.warning(f"⚠️ WARNING: High Wear Detected ({wear_percent:.1f}%)")
else:
    st.success("✅ Tool Condition Optimal")

# --- Expander for Sensitivity & Engineering Guidance ---
st.divider()
with st.expander("📊 View Mathematical Relations & Engineering Guidance"):
    # Math Calculations
    reduction = (1 - (1/1.1)**(1/n)) * 100
    
    st.write("### 1. Mathematical Relations")
    st.latex(r"T = \left( \frac{C}{v \cdot f^a \cdot d^b} \right)^{1/n}")
    
    col_rel1, col_rel2 = st.columns(2)
    with col_rel1:
        st.write(f"""
        - **Speed Relation:** $T \propto v^{{-{1/n:.2f}}}$
        - **Feed Relation:** $T \propto f^{{-{a/n:.2f}}}$
        - **Depth Relation:** $T \propto d^{{-{b/n:.2f}}}$
        """)
    with col_rel2:
        st.write(f"""
        - **Speed Impact:** A 10% increase in speed reduces life by **{reduction:.1f}%**.
        - **Wear Rate:** Current rate is **{current_vb/max(t_machining, 1):.4f} mm/min**.
        """)

    st.divider()
    
    st.write("### 2. How to find these values?")
    col_guide1, col_guide2 = st.columns(2)
    
    with col_guide1:
        st.write("**Max Flank Wear ($VB_{max}$):**")
        st.write("""
        This is the failure criterion. Typical values:
        - **Roughing:** $0.4 - 0.7$ mm
        - **Finishing:** $0.2 - 0.3$ mm
        - **ISO 3685 Standard:** Often recommends $0.3$ mm for carbide tools.
        """)
        
    with col_guide2:
        st.write("**Current Machining Time ($t$):**")
        st.write("- **CNC Logs:** Check the 'Cycle Time' or 'Tool Life Management' page on your controller (Fanuc/Siemens).")
    
    # Using a raw string (r"") to ensure LaTeX renders correctly
        st.write(r"- **Calculation:** $t = \frac{L}{f \cdot N}$, where $L$ is cut length and $N$ is RPM.")

# --- Graphs ---
plot_col1, plot_col2 = st.columns(2)

with plot_col1:
    st.subheader("Optimization: Tool Life vs. Speed")
    v_range = np.linspace(50, 500, 100)
    t_range = [calc_tool_life(speed, f, d) for speed in v_range]
    fig1, ax1 = plt.subplots()
    ax1.plot(v_range, t_range, color='#28a745', linewidth=2.5)
    ax1.scatter(v, tool_life_T, color='black', s=100, zorder=5)
    ax1.set_xlabel("Speed v (m/min)")
    ax1.set_ylabel("Life T (min)")
    ax1.grid(True, alpha=0.3)
    st.pyplot(fig1)

with plot_col2:
    st.subheader("Progression: Wear vs. Time")
    time_limit = max(tool_life_T * 1.2, 10)
    time_range = np.linspace(0, time_limit, 100)
    wear_range = [min((t / tool_life_T) * vb_max, vb_max) if tool_life_T > 0 else vb_max for t in time_range]
    fig2, ax2 = plt.subplots()
    ax2.plot(time_range, wear_range, color=bar_color, linewidth=2.5)
    ax2.axhline(y=vb_max, color='#FF0000', linestyle='--', label="Limit")
    ax2.scatter(t_machining, current_vb, color='black', s=80, zorder=5)
    ax2.set_xlabel("Time (min)")
    ax2.set_ylabel("VB (mm)")
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    st.pyplot(fig2)