import pandas as pd
import numpy as np
import xgboost as xgb
import joblib
import os

DATA_DIR = 'datasets'
FEATURES_PATH = os.path.join(DATA_DIR, 'model_features.csv')
MODELS_DIR = 'models'
ANALYSIS_PATH = os.path.join(DATA_DIR, 'inventory_analysis_snapshot.csv')
SIM_RESULTS_PATH = os.path.join(DATA_DIR, 'simulation_results.csv')

def run_simulation():
    if not os.path.exists(FEATURES_PATH):
        print("Features not found.")
        return
        
    print("Loading data and models for simulation...")
    df = pd.read_csv(FEATURES_PATH)
    analysis_df = pd.read_csv(ANALYSIS_PATH)
    
    # Load Model
    model_path = os.path.join(MODELS_DIR, 'demand_model.pkl')
    if not os.path.exists(model_path):
        print("Model not found. Run model_train.py first.")
        return

    reg = joblib.load(model_path)
    
    split_idx = int(len(df) * 0.8)
    sim_data = df.iloc[split_idx:].copy()
    
    # Get Feature Cols
    features_list_path = os.path.join(MODELS_DIR, 'model_features.pkl')
    if os.path.exists(features_list_path):
        feature_cols = joblib.load(features_list_path)
    else:
        # Fallback to inference (FIXED LOGIC)
        drop_cols = ['Warehouse_ID', 'Product_Category', 'Week_Start', 'Weekly_Demand', 'Order_Value_INR', 
                     'Avg_Lead_Time_Days', 'Delivery_Cost_INR', 'Quantity', 'Unnamed: 0']
        
        # Add parentheses!
        candidates = [c for c in df.columns if c not in drop_cols and ('Lag' in c or 'Roll' in c or 'Month' in c or 'Week' in c)]
        
        # Double check numeric
        feature_cols = df[candidates].select_dtypes(include=[np.number]).columns.tolist()
        print(f"Inferred Feature Cols: {feature_cols}")

    # Predict Demand
    print("Generating Forecasts...")
    # Ensure Test Data matches Feature Cols order/content
    X_sim = sim_data[feature_cols]
    
    # Handle infinite/nan in test set if any
    X_sim = X_sim.replace([np.inf, -np.inf], np.nan).fillna(0)
    
    sim_data['Forecast_Demand'] = reg.predict(X_sim)
    sim_data['Forecast_Demand'] = sim_data['Forecast_Demand'].apply(lambda x: max(0, x))
    
    # Feature calculation context
    SERVICE_LEVEL_Z = 1.65 
    HOLDING_COST_PCT = 0.20 / 52 
    
    if 'Avg_Unit_Price' not in sim_data.columns:
         prices = df.groupby('Product_Category').apply(lambda x: (x['Order_Value_INR'].sum() / x['Weekly_Demand'].sum()) if x['Weekly_Demand'].sum() > 0 else 0).to_dict()
         sim_data['Unit_Price'] = sim_data['Product_Category'].map(prices)
    
    grouped = sim_data.groupby(['Warehouse_ID', 'Product_Category'])
    results = []
    
    print("Running Policy Simulation...")
    
    for (wh, cat), group in grouped:
        group = group.sort_values('Week_Start')
        avg_lt = group['Avg_Lead_Time_Days'].mean() / 7.0 
        if np.isnan(avg_lt): avg_lt = 1.0
        
        std_demand = group['Weekly_Demand'].std()
        if np.isnan(std_demand): std_demand = group['Forecast_Demand'].mean() * 0.5
        
        ss = SERVICE_LEVEL_Z * std_demand * np.sqrt(avg_lt)
        
        group['Optimized_Inv'] = (group['Forecast_Demand'] / 2) + ss
        
        current_stock_row = analysis_df[(analysis_df['Warehouse_ID'] == wh) & (analysis_df['Product_Category'] == cat)]
        if not current_stock_row.empty:
            baseline_inv = current_stock_row.iloc[0]['Current_Stock_Units']
        else:
            baseline_inv = group['Optimized_Inv'].mean() * 2 
            
        unit_price = group['Unit_Price'].mean()
        if pd.isna(unit_price) or unit_price == 0: unit_price = 100 # Fallback
        
        baseline_cost = baseline_inv * unit_price * HOLDING_COST_PCT * len(group)
        optimized_cost = group['Optimized_Inv'].sum() * unit_price * HOLDING_COST_PCT
        
        savings = baseline_cost - optimized_cost
        
        results.append({
            'Warehouse_ID': wh,
            'Product_Category': cat,
            'Baseline_Avg_Inv': baseline_inv,
            'Optimized_Avg_Inv': group['Optimized_Inv'].mean(),
            'Baseline_Holding_Cost': baseline_cost,
            'Optimized_Holding_Cost': optimized_cost,
            'Savings': savings,
            'Forecast_Demand': group['Forecast_Demand'].mean() # Keep stats
        })
        
    results_df = pd.concat([pd.DataFrame([r]) for r in results], ignore_index=True)
    
    print("\n=== Simulation Results (Test Period) ===")
    print(f"Total Baseline Cost: INR {results_df['Baseline_Holding_Cost'].sum():,.0f}")
    print(f"Total Optimized Cost: INR {results_df['Optimized_Holding_Cost'].sum():,.0f}")
    print(f"Total Savings: INR {results_df['Savings'].sum():,.0f}")
    
    results_df.to_csv(SIM_RESULTS_PATH, index=False)
    print(f"Saved {SIM_RESULTS_PATH}")

if __name__ == "__main__":
    run_simulation()
