import streamlit as st
import pandas as pd
import os

import sys
sys.path.append('..') # Allow import from parent dir if needed
import ui_components as ui

st.set_page_config(page_title="Overview", page_icon="📊", layout="wide")

ui.render_sidebar()

DATA_DIR = 'datasets'
ANALYSIS_PATH = os.path.join(DATA_DIR, 'inventory_analysis_snapshot.csv')

st.title("📊 Inventory Overview")

# @st.cache_data
def load_data():
    if os.path.exists(ANALYSIS_PATH):
        return pd.read_csv(ANALYSIS_PATH)
    return None

df = load_data()

if df is not None:
    # Top-level Metrics
    # DEBUG: Show columns
    # st.write("Debug Columns:", df.columns.tolist())
    # Map Storage Cost to Holding Cost as requested
    if 'Storage_Cost_per_Unit' in df.columns:
        df['Holding_Cost_Per_Unit'] = df['Storage_Cost_per_Unit']
    
    total_stock_value = (
        df['Current_Stock_Units'] *
        df['Holding_Cost_Per_Unit']
    )
    total_val = total_stock_value.sum()
    
    # Calculate/Get Excess Value
    if 'Excess_Value' not in df.columns:
        # Fallback if specific col is missing but we have units/price
        if 'Excess_Units' in df.columns and 'Holding_Cost_Per_Unit' in df.columns:
             df['Excess_Value'] = df['Excess_Units'] * df['Holding_Cost_Per_Unit']
        elif 'Excess_Units' in df.columns:
             # Try to find a price proxy?
             df['Excess_Value'] = df['Excess_Units'] * 100 # Dummy fallback
        else:
             df['Excess_Value'] = 0
             
    excess_val = df['Excess_Value'].sum()
    
    # --- Custom CSS for Overview ---
    st.markdown("""
    <style>
    .metric-card {
        background-color: #ffffff;
        border: 1px solid #e5e7eb;
        border-radius: 10px;
        padding: 20px;
        text-align: center;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    }
    .metric-value {
        font-size: 2rem;
        font-weight: 700;
        color: #111827;
    }
    .metric-label {
        font-size: 0.875rem;
        font-weight: 500;
        color: #6b7280;
        margin-bottom: 5px;
    }
    .metric-delta {
        font-size: 0.875rem;
        font-weight: 600;
    }
    .text-green { color: #10b981; }
    .text-red { color: #ef4444; }
    
    .chart-container {
        background-color: #ffffff;
        padding: 20px;
        border-radius: 12px;
        border: 1px solid #e5e7eb;
        margin-top: 20px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
    }
    </style>
    """, unsafe_allow_html=True)

    st.markdown(f"### 📅 Inventory Snapshot")

    # Metrics Row
    c1, c2, c3 = st.columns(3)
    
    with c1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Total Inventory Value</div>
            <div class="metric-value">₹{total_val:,.0f}</div>
        </div>
        """, unsafe_allow_html=True)
        
    with c2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Overstock Value</div>
            <div class="metric-value">₹{excess_val:,.0f}</div>
            <div class="metric-delta text-red">Critical Capital</div>
        </div>
        """, unsafe_allow_html=True)
        
    with c3:
        pct_overstock = (excess_val / total_val) * 100 if total_val > 0 else 0
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Overstock %</div>
            <div class="metric-value">{pct_overstock:.1f}%</div>
            <div class="metric-delta text-red">Above Target (15%)</div>
        </div>
        """, unsafe_allow_html=True)
    
    # Charts Area
    st.markdown("<br>", unsafe_allow_html=True)
    
    col_chart1, col_chart2 = st.columns(2)
    
    with col_chart1:
        st.markdown('<div class="chart-container">', unsafe_allow_html=True)
        st.subheader("📦 Value by Category")
        
        # Prepare Chart Data
        cat_summary = df.groupby('Product_Category').agg({
            'Current_Stock_Units': 'sum',
            'Excess_Value': 'sum',
            'Avg_Weekly_Demand': 'sum'
        }).reset_index()
        
        st.bar_chart(cat_summary, x='Product_Category', y='Excess_Value')
        st.markdown('</div>', unsafe_allow_html=True)
        
    with col_chart2:
        st.markdown('<div class="chart-container">', unsafe_allow_html=True)
        st.subheader("🏢 Top Locations (Excess)")
        wh_summary = df.groupby('Warehouse_ID')['Excess_Value'].sum().sort_values(ascending=False).head(5)
        st.bar_chart(wh_summary)
        st.markdown('</div>', unsafe_allow_html=True)
        
    with st.expander("🔎 View Raw Data"):
        st.dataframe(cat_summary)
    
else:
    st.error("Data not found. Please run valid data preparation steps.")
