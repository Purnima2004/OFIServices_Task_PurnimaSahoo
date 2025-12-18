import pandas as pd
import numpy as np
import os

DATA_DIR = 'datasets'
WEEKLY_PATH = os.path.join(DATA_DIR, 'weekly_demand_aggregated.csv')
FEATURES_PATH = os.path.join(DATA_DIR, 'model_features.csv')

def create_features():
    if not os.path.exists(WEEKLY_PATH):
        print("Weekly demand data not found. Run data_prep.py first.")
        return

    print("Loading weekly data for feature engineering...")
    df = pd.read_csv(WEEKLY_PATH, parse_dates=['Week_Start'])
    
    # Sort is important for rolling
    df = df.sort_values(by=['Warehouse_ID', 'Product_Category', 'Week_Start'])
    
    print("Generating features...")
    
    # 1. Date Features
    df['Month'] = df['Week_Start'].dt.month
    df['Week_Of_Year'] = df['Week_Start'].dt.isocalendar().week
    df['Year'] = df['Week_Start'].dt.year
    
    # 2. Demand Lags & Rolling Features
    # Shift logic: To predict Demand at T, we strictly use info available at T-1.
    # Group object
    grouped = df.groupby(['Warehouse_ID', 'Product_Category'])
    
    # Use transform to maintain index alignment
    # Lag 1: Value of previous week
    df['Demand_Lag_1'] = grouped['Weekly_Demand'].shift(1)
    df['Demand_Lag_4'] = grouped['Weekly_Demand'].shift(4)
    
    # Rolling Calculations on Demand_Lag_1 (so effectively T-1, T-2...)
    # We use transform + lambda to apply rolling within groups
    df['Roll_Mean_4w'] = grouped['Demand_Lag_1'].transform(lambda x: x.rolling(window=4, min_periods=1).mean())
    df['Roll_Std_4w'] = grouped['Demand_Lag_1'].transform(lambda x: x.rolling(window=4, min_periods=1).std())
    df['Roll_Mean_12w'] = grouped['Demand_Lag_1'].transform(lambda x: x.rolling(window=12, min_periods=1).mean())
    
    # Demand Volatility
    df['Demand_Volatility_4w'] = df['Roll_Std_4w'] / (df['Roll_Mean_4w'].replace(0, np.nan))
    df['Demand_Volatility_4w'] = df['Demand_Volatility_4w'].fillna(0)
    
    # 3. Supply/Lead Time Features
    df['Lead_Time_Lag_1'] = grouped['Avg_Lead_Time_Days'].shift(1)
    df['Roll_Lead_Time_Mean_4w'] = grouped['Lead_Time_Lag_1'].transform(lambda x: x.rolling(window=4, min_periods=1).mean())
    df['Roll_Lead_Time_Std_4w'] = grouped['Lead_Time_Lag_1'].transform(lambda x: x.rolling(window=4, min_periods=1).std())
    
    # 4. Pricing / Cost proxy
    df['Value_Lag_1'] = grouped['Order_Value_INR'].shift(1)
    
    # 5. Clean up
    # Drop rows where we don't have enough history for the longest lag/rolling window?
    # Or just drop rows with NaNs in critical features.
    # Lag 1 is essential. 
    df_clean = df.dropna(subset=['Demand_Lag_1'])
    
    # Fill remaining NaNs (e.g. std of single value is Nan) with 0
    df_clean = df_clean.fillna(0)
    
    print(f"Features created. Rows: {len(df)} -> {len(df_clean)}")
    print(df_clean.head())
    
    df_clean.to_csv(FEATURES_PATH, index=False)
    print(f"Saved features to {FEATURES_PATH}")

if __name__ == "__main__":
    create_features()
