import pandas as pd
import numpy as np
import os

DATA_DIR = 'datasets'
WEEKLY_PATH = os.path.join(DATA_DIR, 'weekly_demand_aggregated.csv')
ANALYSIS_PATH = os.path.join(DATA_DIR, 'inventory_analysis_snapshot.csv')

def perform_eda():
    if not os.path.exists(WEEKLY_PATH) or not os.path.exists(ANALYSIS_PATH):
        print("Data files not found. Run data_prep.py first.")
        return

    print("Loading data for EDA...")
    weekly = pd.read_csv(WEEKLY_PATH, parse_dates=['Week_Start'])
    analysis = pd.read_csv(ANALYSIS_PATH)

    report_lines = []
    report_lines.append("=== EDA Summary Report ===\n")

    # 1. Demand Overview
    total_demand = weekly['Weekly_Demand'].sum()
    avg_weekly_total = weekly.groupby('Week_Start')['Weekly_Demand'].sum().mean()
    
    report_lines.append(f"Total Demand Records: {len(weekly)}")
    report_lines.append(f"Total Units Sold: {total_demand}")
    report_lines.append(f"Average Weekly Total Demand (System-wide): {avg_weekly_total:.2f}")
    
    # 2. Seasonality / Trend (Simple Check)
    weekly_trend = weekly.groupby('Week_Start')['Weekly_Demand'].sum()
    report_lines.append("\n--- Weekly Demand Trend ---")
    for date, val in weekly_trend.items():
        report_lines.append(f"{date.date()}: {val}")
        
    # 3. Category Performance
    cat_performance = weekly.groupby('Product_Category')['Weekly_Demand'].sum().sort_values(ascending=False)
    report_lines.append("\n--- Top Categories by Demand ---")
    report_lines.append(cat_performance.to_string())

    # 4. Lead Time Stats
    avg_lead_time = weekly['Avg_Lead_Time_Days'].mean()
    report_lines.append(f"\nAverage Lead Time (Days): {avg_lead_time:.2f}")

    # 5. Overstock Analysis (Snapshot)
    # Thresholds
    DOI_THRESHOLD = 60
    
    report_lines.append("\n=== Overstock Analysis (Snapshot) ===")
    overstocked_items = analysis[analysis['DOI'] > DOI_THRESHOLD]
    
    num_skus = len(analysis)
    num_overstocked = len(overstocked_items)
    pct_overstocked = (num_overstocked / num_skus) * 100 if num_skus > 0 else 0
    
    report_lines.append(f"Total Categories (SKU proxies): {num_skus}")
    report_lines.append(f"Overstocked Categories (DOI > {DOI_THRESHOLD}): {num_overstocked} ({pct_overstocked:.1f}%)")
    
    # Calculate Excess Cost (Simplistic: Average Cost per Unit * Excess Units?)
    # Excess Units = Current Stock - (Avg Weekly Demand * (ROI_Weeks?)) 
    # Let's say we want max 8 weeks of stock (approx 60 days).
    # Excess = Stock - (Avg_Daily * 60)
    
    analysis['Excess_Units'] = analysis['Current_Stock_Units'] - (analysis['Avg_Daily_Demand'] * DOI_THRESHOLD)
    analysis['Excess_Units'] = analysis['Excess_Units'].apply(lambda x: max(x, 0))
    
    # Cost
    # We have 'Storage_Cost_per_Unit' in inventory map, but that's storage cost (recurring). 
    # Usually "Holding Cost" is % of value.
    # We do have 'Order_Value_INR' in orders to estimate Unit Price?
    # Let's estimate Unit Price from Orders.
    
    # Est Unit Price
    # We need to compute this from weekly data or orders.
    # Let's use weekly data: Order_Value_INR / Weekly_Demand
    weekly['Avg_Unit_Price'] = weekly['Order_Value_INR'] / weekly['Weekly_Demand']
    unit_prices = weekly.groupby('Product_Category')['Avg_Unit_Price'].mean().reset_index()
    
    analysis = pd.merge(analysis, unit_prices, on='Product_Category', how='left')
    
    # Value of Excess Inventory
    analysis['Excess_Value'] = analysis['Excess_Units'] * analysis['Avg_Unit_Price']
    
    total_excess_value = analysis['Excess_Value'].sum()
    report_lines.append(f"Estimated Value of Excess Inventory: INR {total_excess_value:,.2f}")
    
    # Top Overstock Offenders
    top_overstock = analysis.sort_values(by='Excess_Value', ascending=False).head(5)
    report_lines.append("\nTop 5 Overstock Offenders (by Excess Value):")
    report_lines.append(top_overstock[['Warehouse_ID', 'Product_Category', 'DOI', 'Excess_Value']].to_string())

    # Write Report
    with open(os.path.join(DATA_DIR, 'eda_summary.txt'), 'w') as f:
        f.write('\n'.join(report_lines))
    
    print("\nED Analysis Completed.")
    print('\n'.join(report_lines))

if __name__ == "__main__":
    perform_eda()
