import streamlit as st
import ui_components as ui

# Configure page settings
st.set_page_config(
    page_title="NexGen Overstock AI",
    page_icon="🧊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Render Custom Sidebar & CSS
ui.render_sidebar()

# Custom Hero CSS (specific to landing)
st.markdown("""
<style>
    /* Hero Section - Clean & Light */
    .hero {
        padding: 3rem 1rem;
        background: radial-gradient(circle at top left, #f3f4f6 0%, #ffffff 100%);
        border-bottom: 3px solid #10b981; /* Teal Accent */
        margin-bottom: 2rem;
        text-align: center;
        border-radius: 12px;
    }
    .hero h1 {
        font-size: 3rem;
        font-weight: 800;
        margin-bottom: 0.5rem;
        background: -webkit-linear-gradient(45deg, #10b981, #3b82f6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .hero p {
        font-size: 1.25rem;
        font-weight: 400;
    }
    
    .icon-box {
        width: 48px;
        height: 48px;
        background: #ecfdf5;
        border-radius: 10px;
        display: flex;
        align-items: center;
        justify-content: center;
        margin-bottom: 1rem;
        font-size: 1.5rem;
    }
    
    .card-title {
        font-size: 1.125rem;
        font-weight: 700;
        color: #111827;
        margin-bottom: 0.5rem;
    }
    
    .card-desc {
        font-size: 0.875rem;
        line-height: 1.5;
        color: #6b7280;
    }
</style>
""", unsafe_allow_html=True)

# Hero
st.markdown("""
<div class="hero">
    <h1>Inventory Intelligence</h1>
    <p>Predict Demand. Eliminate Overstock. Optimize Value.</p>
</div>
""", unsafe_allow_html=True)

st.markdown("### 🛠 Tools & Modules", unsafe_allow_html=True)

# Layout
c1, c2, c3 = st.columns(3)
c4, c5, c6 = st.columns(3)

# Row 1
with c1:
    st.markdown("""
    <div class="card-container">
        <div class="icon-box">📊</div>
        <div class="card-title">Overview</div>
        <div class="card-desc">Real-time health check of your inventory value and overstock metrics.</div>
    </div>
    """, unsafe_allow_html=True)

with c2:
    st.markdown("""
    <div class="card-container">
        <div class="icon-box">🔍</div>
        <div class="card-title">SKU Explorer</div>
        <div class="card-desc">Granular analysis of individual product categories and warehouses.</div>
    </div>
    """, unsafe_allow_html=True)

with c3:
    st.markdown("""
    <div class="card-container">
        <div class="icon-box">🔮</div>
        <div class="card-title">Smart Forecasts</div>
        <div class="card-desc">AI-powered demand predictions to guide your restocking decisions.</div>
    </div>
    """, unsafe_allow_html=True)

# Row 2
with c4:
    st.markdown("""
    <div class="card-container">
        <div class="icon-box">⚡</div>
        <div class="card-title">Action Center</div>
        <div class="card-desc">Immediate alerts and one-click actions for high-risk items.</div>
    </div>
    """, unsafe_allow_html=True)

with c5:
    st.markdown("""
    <div class="card-container">
        <div class="icon-box">⚙</div>
        <div class="card-title">Policy Sim</div>
        <div class="card-desc">Test new inventory policies and quantify cost savings.</div>
    </div>
    """, unsafe_allow_html=True)

with c6:
    st.info("👈 **Getting Started**\n\nSelect a module from the sidebar to begin your session.")
