import streamlit as st
import pandas as pd
import os
import matplotlib.pyplot as plt

import sys
sys.path.append('..')
import ui_components as ui

st.set_page_config(page_title="SKU Explorer", page_icon="🔍", layout="wide")

ui.render_sidebar()

DATA_DIR = 'datasets'
WEEKLY_PATH = os.path.join(DATA_DIR, 'weekly_demand_aggregated.csv')
ANALYSIS_PATH = os.path.join(DATA_DIR, 'inventory_analysis_snapshot.csv')

st.title("🔍 SKU Explorer")

@st.cache_data
def load_data():
    weekly = pd.read_csv(WEEKLY_PATH, parse_dates=['Week_Start']) if os.path.exists(WEEKLY_PATH) else None
    analysis = pd.read_csv(ANALYSIS_PATH) if os.path.exists(ANALYSIS_PATH) else None
    return weekly, analysis

weekly, analysis = load_data()

if weekly is not None and analysis is not None:
    # --- CSS ---
    st.markdown("""
    <style>

    .sku-card {
        background-color: white;
        padding: 24px;
        border-radius: 12px;
        border: 1px solid #e5e7eb;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    }
    .status-badge {
        padding: 4px 12px;
        border-radius: 9999px;
        font-weight: 600;
        font-size: 0.875rem;
    }
    .bg-red { background-color: #fee2e2; color: #991b1b; }
    .bg-green { background-color: #d1fae5; color: #065f46; }
    
    .big-stat { font-size: 1.5rem; font-weight: 700; color: #111827; }
    .small-label { color: #6b7280; font-size: 0.875rem; text-transform: uppercase; letter-spacing: 0.05em;}
    </style>
    """, unsafe_allow_html=True)

    # Control Panel
    # st.markdown('<div class="control-panel">', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        wh = st.selectbox("Select Warehouse", weekly['Warehouse_ID'].unique())
    with c2:
        cats = weekly[weekly['Warehouse_ID'] == wh]['Product_Category'].unique()
        cat = st.selectbox("Select Category", cats)
    # st.markdown('</div>', unsafe_allow_html=True)
        
    # Get Data
    sku_history = weekly[(weekly['Warehouse_ID'] == wh) & (weekly['Product_Category'] == cat)].sort_values('Week_Start')
    sku_status = analysis[(analysis['Warehouse_ID'] == wh) & (analysis['Product_Category'] == cat)]
    
    # Detailed Card
    if not sku_status.empty:
        row = sku_status.iloc[0]
        is_risk = row['DOI'] > 60
        badge_class = "bg-red" if is_risk else "bg-green"
        status_text = "OVERSTOCK RISK" if is_risk else "HEALTHY"
        
        st.markdown(f"""
        <div class="sku-card">
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom: 20px;">
                <h3 style="margin:0;">📦 {cat}</h3>
                <span class="status-badge {badge_class}">{status_text}</span>
            </div>
            <div style="display: grid; grid-template-columns: repeat(4, 1fr); gap: 20px;">
                <div>
                    <div class="small-label">Current Stock</div>
                    <div class="big-stat">{row['Current_Stock_Units']:,.0f}</div>
                </div>
                <div>
                    <div class="small-label">Avg Wkly Demand</div>
                    <div class="big-stat">{row['Avg_Weekly_Demand']:.1f}</div>
                </div>
                <div>
                    <div class="small-label">Days of Inv</div>
                    <div class="big-stat">{row['DOI']:.0f}</div>
                </div>
                <div>
                    <div class="small-label">Excess Value</div>
                    <div class="big-stat text-red">₹{row['Excess_Value']:,.0f}</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        if is_risk:
            st.warning(f"⚠️ Recommendation: Promote or Transfer. Excess Units: {row['Excess_Units']:.0f}")

    # Chart
    st.markdown("### 📉 Demand Trend")
    st.markdown('<div class="sku-card">', unsafe_allow_html=True)
    fig, ax = plt.subplots(figsize=(10, 3))
    ax.plot(sku_history['Week_Start'], sku_history['Weekly_Demand'], marker='o', color='#3b82f6', linewidth=2)
    ax.fill_between(sku_history['Week_Start'], sku_history['Weekly_Demand'], color='#3b82f6', alpha=0.1)
    ax.set_title("Weekly Demand History", fontsize=10, color='#6b7280', loc='left')
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.grid(color='#f3f4f6')
    st.pyplot(fig)
    st.markdown('</div>', unsafe_allow_html=True)
    
else:
    st.error("Data missing.")
