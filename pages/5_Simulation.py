import streamlit as st
import pandas as pd
import os

import sys
sys.path.append('..')
import ui_components as ui

st.set_page_config(page_title="Simulation", page_icon="🧪", layout="wide")
ui.render_sidebar()
st.title("🧪 Policy Simulation Analysis")

DATA_DIR = 'datasets'
SIM_PATH = os.path.join(DATA_DIR, 'simulation_results.csv')

if os.path.exists(SIM_PATH):
    df = pd.read_csv(SIM_PATH)
    
    # --- CSS ---
    st.markdown("""
    <style>
    .result-card {
        background: white; padding: 20px; border-radius: 12px; border: 1px solid #e5e7eb; text-align: center;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    }
    .savings-text { font-size: 2.5rem; font-weight: 800; color: #10b981; }
    </style>
    """, unsafe_allow_html=True)

    total_baseline = df['Baseline_Holding_Cost'].sum()
    total_opt = df['Optimized_Holding_Cost'].sum()
    savings = df['Savings'].sum()
    pct = (savings / total_baseline) * 100 if total_baseline > 0 else 0
    
    st.markdown("### 🧪 Policy Impact Analysis")
    
    # Hero Result
    st.markdown(f"""
    <div style="background: linear-gradient(135deg, #065f46 0%, #10b981 100%); padding: 30px; border-radius: 15px; color: white; text-align: center; margin-bottom: 30px;">
        <div style="font-size: 1.1rem; opacity: 0.9; margin-bottom: 5px;">POTENTIAL ANNUAL SAVINGS</div>
        <div style="font-size: 4rem; font-weight: 800;">₹{savings:,.0f}</div>
        <div style="font-size: 1.2rem; background: rgba(255,255,255,0.2); display: inline-block; padding: 5px 15px; border-radius: 20px;">
            Inventory Cost Reduced by {pct:.1f}%
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f"""
        <div class="result-card">
            <h4>🔴 Baseline Scenario</h4>
            <p>Current Holding Cost</p>
            <div style="font-size: 2rem; font-weight: 700;">₹{total_baseline:,.0f}</div>
        </div>
        """, unsafe_allow_html=True)
        
    with col2:
        st.markdown(f"""
        <div class="result-card" style="border-color: #10b981;">
            <h4>🟢 Optimized Policy</h4>
            <p>Target Holding Cost</p>
            <div style="font-size: 2rem; font-weight: 700; color: #10b981;">₹{total_opt:,.0f}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.subheader("Impact Visualization")
    
    st.subheader("Detailed Impact per SKU")
    st.dataframe(df)

else:
    st.info("Simulation results not found. Run simulation to see impact.")
    if st.button("Run Simulation Now"):
        # We can't easily run the training script from here in this environment setup without shell,
        # but in a real app we might trigger a job.
        st.warning("Please run simulation.py from the backend.")
