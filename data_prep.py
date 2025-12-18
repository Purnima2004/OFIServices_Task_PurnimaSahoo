import pandas as pd
import numpy as np
import os


DATA_DIR = 'datasets'
ORDERS_PATH = os.path.join(DATA_DIR, 'orders.csv')
INVENTORY_PATH = os.path.join(DATA_DIR, 'warehouse_inventory.csv')
DELIVERY_PATH = os.path.join(DATA_DIR, 'delivery_performance.csv')
COST_PATH = os.path.join(DATA_DIR, 'cost_breakdown.csv')

def load_data():
    """Load all datasets."""
    print("Loading datasets...")
    orders = pd.read_csv(ORDERS_PATH, parse_dates=['Order_Date'])
    inventory = pd.read_csv(INVENTORY_PATH, parse_dates=['Last_Restocked_Date'])
    delivery = pd.read_csv(DELIVERY_PATH)
    cost = pd.read_csv(COST_PATH)
    return orders, inventory, delivery, cost

def clean_and_merge(orders, inventory, delivery, cost):
    """
    Clean and merge datasets.
    
    Assumptions:
    1. Product_Category in orders maps to Product_Category in inventory (treated as SKU).
    2. Origin in orders maps to Location in inventory.
    3. One order row = 1 unit of demand (Qty = 1).
    """
    print("Cleaning and merging data...")

    # Enrich Orders with Delivery and Cost info
    orders_delivery = pd.merge(orders, delivery, on='Order_ID', how='left')
    full_orders = pd.merge(orders_delivery, cost, on='Order_ID', how='left')
    
    # Map Origin to Warehouse ID using inventory locations
    warehouse_map = inventory[['Location', 'Warehouse_ID']].drop_duplicates()
    full_orders = pd.merge(full_orders, warehouse_map, left_on='Origin', right_on='Location', how='left')
    
    # Check for unmapped orders
    unmapped = full_orders[full_orders['Warehouse_ID'].isna()]
    if not unmapped.empty:
        print(f"Warning: {len(unmapped)} orders could not be mapped to a Warehouse_ID based on Origin.")
        print(unmapped['Origin'].unique())
    
    # Filter out unmapped for now or handle them? We'll drop them to be safe
    full_orders = full_orders.dropna(subset=['Warehouse_ID'])
    
    # Add Quantity column (Assumption: 1 order = 1 unit)
    full_orders['Quantity'] = 1
    
    # 3. Aggregate Weekly Demand
    # Group by: Warehouse_ID, Product_Category, Week
    full_orders['Week_Start'] = full_orders['Order_Date'].dt.to_period('W').apply(lambda r: r.start_time)
    
    weekly_demand = full_orders.groupby(['Warehouse_ID', 'Product_Category', 'Week_Start']).agg({
        'Quantity': 'sum',
        'Order_Value_INR': 'sum',
        'Actual_Delivery_Days': 'mean', # Avg lead time for that week
        'Delivery_Cost_INR': 'sum'
    }).reset_index()
    
    weekly_demand.rename(columns={'Quantity': 'Weekly_Demand', 'Actual_Delivery_Days': 'Avg_Lead_Time_Days'}, inplace=True)
    
    # 4. Integrate Current Inventory State
    # Note: Inventory file is a snapshot (Current_Stock_Units). It doesn't have time history.
    # For historical simulation, we might need to assume a starting point or just use this for the "latest" state.
    # However, to build a training set for "Overstock Risk", we usually need historical stock levels.
    # IF we don't have historical stock, we might have to infer it or just use the Demand Forecasting part 
    # and use the ONE snapshot for the "Current" overstock assessment.
    
    # Wait, user plan says: "Label overstock cases... Define overstock event: stock_level > 2x avg demand".
    # Since we only have ONE snapshot of stock, we can only label the CURRENT state as overstock or not.
    # We can't train a "change in overstock risk" easily without historical stock.
    # BUT, we can calculate the *Average Weekly Demand* from the history matching the snapshot.
    
    # Let's clean Inventory dataframe
    inventory_clean = inventory[['Warehouse_ID', 'Product_Category', 'Current_Stock_Units', 
                                 'Reorder_Level', 'Storage_Cost_per_Unit', 'Last_Restocked_Date']].copy()
    
    return weekly_demand, inventory_clean

def prepare_analysis_data(weekly_demand, inventory_clean):
    """
    Prepare the final dataset for Analysis.
    We'll summarize the demand history (e.g., Average Weekly Demand over the last N weeks)
    and merge it with the static inventory snapshot to determine Status.
    """
    print("Preparing analysis dataset...")
    
    # Calculate Average Weekly Demand (Global or recent window?)
    # Let's take the last 8 weeks average for 'Current' assessment
    # Find max date
    max_date = weekly_demand['Week_Start'].max()
    cutoff_date = max_date - pd.Timedelta(weeks=8)
    
    recent_demand = weekly_demand[weekly_demand['Week_Start'] >= cutoff_date]
    
    avg_demand_stats = recent_demand.groupby(['Warehouse_ID', 'Product_Category']).agg({
        'Weekly_Demand': ['mean', 'std', 'sum']
    }).reset_index()
    
    avg_demand_stats.columns = ['Warehouse_ID', 'Product_Category', 'Avg_Weekly_Demand', 'Std_Weekly_Demand', 'Total_Demand_8W']
    
    # Merge with Inventory Snapshot
    # Using 'inner' to match only items we have both stock and demand info for
    analysis_df = pd.merge(inventory_clean, avg_demand_stats, on=['Warehouse_ID', 'Product_Category'], how='left')
    
    # Fill NaN demand (no sales in last 8 weeks) with 0
    analysis_df['Avg_Weekly_Demand'] = analysis_df['Avg_Weekly_Demand'].fillna(0)
    analysis_df['Std_Weekly_Demand'] = analysis_df['Std_Weekly_Demand'].fillna(0)
    
    # Calculate DOI (Days of Inventory)
    # DOI = Current Stock / (Avg Daily Demand) -> Avg Weekly / 7
    analysis_df['Avg_Daily_Demand'] = analysis_df['Avg_Weekly_Demand'] / 7.0
    
    # Avoid division by zero
    analysis_df['DOI'] = np.where(analysis_df['Avg_Daily_Demand'] > 0, 
                                  analysis_df['Current_Stock_Units'] / analysis_df['Avg_Daily_Demand'], 
                                  999) # 999 indicates infinite days of stock (no demand)

    # --- NEW: Cost & Excess Calculation ---
    # Calculate Unit Price per Category (Weighted Average)
    total_sales = weekly_demand.groupby('Product_Category').agg({'Order_Value_INR': 'sum', 'Weekly_Demand': 'sum'}).reset_index()
    total_sales['Avg_Unit_Price'] = total_sales['Order_Value_INR'] / total_sales['Weekly_Demand']
    
    # Merge price into analysis_df
    analysis_df = pd.merge(analysis_df, total_sales[['Product_Category', 'Avg_Unit_Price']], on='Product_Category', how='left')
    analysis_df['Avg_Unit_Price'] = analysis_df['Avg_Unit_Price'].fillna(0)
    
    # Calculate Excess Units (Threshold: 60 Days)
    DOI_THRESHOLD = 60
    analysis_df['Excess_Units'] = analysis_df['Current_Stock_Units'] - (analysis_df['Avg_Daily_Demand'] * DOI_THRESHOLD)
    analysis_df['Excess_Units'] = analysis_df['Excess_Units'].apply(lambda x: max(0, x))
    
    # Calculate Excess Value
    analysis_df['Excess_Value'] = analysis_df['Excess_Units'] * analysis_df['Avg_Unit_Price']
    
    return analysis_df

if __name__ == "__main__":
    orders, inv, delivery, cost = load_data()
    weekly, inv_clean = clean_and_merge(orders, inv, delivery, cost)
    
    # Save processed weekly demand for Time Series Forecasting
    weekly.to_csv(os.path.join(DATA_DIR, 'weekly_demand_aggregated.csv'), index=False)
    print("Saved weekly_demand_aggregated.csv")
    
    # Prepare and save snapshot analysis
    analysis_df = prepare_analysis_data(weekly, inv_clean)
    analysis_df.to_csv(os.path.join(DATA_DIR, 'inventory_analysis_snapshot.csv'), index=False)
    print("Saved inventory_analysis_snapshot.csv")
    
    # Display sample
    print("\nSample Analysis Data:")
    print(analysis_df.head())
