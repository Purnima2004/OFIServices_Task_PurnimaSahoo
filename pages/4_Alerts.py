import streamlit as st
import pandas as pd
import os

import sys
sys.path.append('..')
import ui_components as ui

st.set_page_config(page_title="Alerts", page_icon="🚨", layout="wide")
ui.render_sidebar()
st.title("🚨 Overstock Alerts")

DATA_DIR = 'datasets'
ANALYSIS_PATH = os.path.join(DATA_DIR, 'inventory_analysis_snapshot.csv')

if os.path.exists(ANALYSIS_PATH):
    df = pd.read_csv(ANALYSIS_PATH)
    
    # Filter High Risk
    risk_df = df[df['DOI'] > 60].copy()
    
    # --- CSS for Alerts ---
    st.markdown("""
    <style>
    .alert-card { border-left: 5px solid #ef4444; background: #fff; padding: 15px; border-radius: 5px; margin-bottom: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.05); }
    </style>
    """, unsafe_allow_html=True)

    c1, c2 = st.columns([1, 2])
    with c1:
        st.metric("🚨 High Risk SKUs", len(risk_df))
    with c2:
        st.info("These items have > 60 days of inventory. Immediate action recommended.")

    st.subheader("⚡ Action Center")
    
    for idx, row in risk_df.sort_values('Excess_Value', ascending=False).head(10).iterrows():
        # Custom Label for Expander to make it look like a card header
        label = f"🔴 {row['Product_Category']} @ {row['Warehouse_ID']} | Excess Value: ₹{row['Excess_Value']:,.0f}"
        
        with st.expander(label, expanded=idx==0):
            c_a, c_b = st.columns([2, 1])
            with c_a:
                st.markdown(f"**Diagnostic**")
                st.write(f"- **Current Stock**: {row['Current_Stock_Units']:,.0f} units")
                st.write(f"- **Days of Inventory**: {row['DOI']:.0f} days")
                st.write(f"- **Target DOI**: 60 days")
            with c_b:
                st.markdown("**Take Action**")
                if st.button(f"Initiate Transfer →", key=f"btn_{idx}", type="primary"):
                    st.success(f"Transfer initiated for {row['Product_Category']}!")
                
                if st.button(f"Apply 10% Discount 🏷️", key=f"disc_{idx}"):
                    st.success(f"Discount applied to {row['Product_Category']}!")

else:
    st.error("Analysis data missing.")
