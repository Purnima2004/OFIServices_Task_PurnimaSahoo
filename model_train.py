import pandas as pd
import numpy as np
import xgboost as xgb
from sklearn.metrics import mean_squared_error, mean_absolute_percentage_error, accuracy_score, f1_score
import joblib
import os

DATA_DIR = 'datasets'
FEATURES_PATH = os.path.join(DATA_DIR, 'model_features.csv')
MODELS_DIR = 'models'

def train_models():
    if not os.path.exists(FEATURES_PATH):
        print("Features not found.")
        return

    print("Loading features...")
    df = pd.read_csv(FEATURES_PATH)
    
    if not os.path.exists(MODELS_DIR):
        os.makedirs(MODELS_DIR)

    target_col = 'Weekly_Demand'
    drop_cols = ['Warehouse_ID', 'Product_Category', 'Week_Start', 'Weekly_Demand', 'Order_Value_INR', 
                 'Avg_Lead_Time_Days', 'Delivery_Cost_INR', 'Quantity', 'Unnamed: 0']
    
    
    # Select Numeric Features (including generated lags/rolls)
    feature_cols = [c for c in df.columns if c not in drop_cols and ('Lag' in c or 'Roll' in c or 'Month' in c or 'Week' in c or 'Volatility' in c)]
    
    
    numeric_df = df[feature_cols].select_dtypes(include=[np.number])
    feature_cols = numeric_df.columns.tolist()
    
    print(f"Selected Numeric Features ({len(feature_cols)}): {feature_cols}")
    
    X = df[feature_cols]
    y = df[target_col]
    
    X = X.replace([np.inf, -np.inf], np.nan)
    
    split_idx = int(len(df) * 0.8)
    X_train, X_test = X.iloc[:split_idx], X.iloc[split_idx:]
    y_train, y_test = y.iloc[:split_idx], y.iloc[split_idx:]
    
    # Train Regressor
    print("\nTraining Regressor...")
    try:
        reg = xgb.XGBRegressor(objective='reg:squarederror', n_estimators=50, max_depth=4)
        reg.fit(X_train, y_train)
        
        preds = reg.predict(X_test)
        rmse = np.sqrt(mean_squared_error(y_test, preds))
        mape = mean_absolute_percentage_error(y_test, preds)
        print(f"Regressor RMSE: {rmse:.4f}, MAPE: {mape:.4f}")
        
        joblib.dump(reg, os.path.join(MODELS_DIR, 'demand_model.pkl'))
        # SAVE FEATURES HERE
        joblib.dump(feature_cols, os.path.join(MODELS_DIR, 'model_features.pkl'))
        print("Regressor and Features saved.")
        
    except Exception as e:
        print(f"Regressor Training Failed: {e}")
        return

    # 3. Train Classifier
    print("\nTraining Classifier...")
    y_class = (df['Weekly_Demand'] == 0).astype(int)
    y_class_train = y_class.iloc[:split_idx]
    y_class_test = y_class.iloc[split_idx:]
    
    try:
        if y_class_train.nunique() < 2:
            print(f"Skipping Classifier: Training data has only {y_class_train.nunique()} class(es).")
        else:
            clf = xgb.XGBClassifier(eval_metric='logloss')
            clf.fit(X_train, y_class_train)
            
            class_preds = clf.predict(X_test)
            acc = accuracy_score(y_class_test, class_preds)
            print(f"Classifier Accuracy: {acc:.4f}")
            
            joblib.dump(clf, os.path.join(MODELS_DIR, 'risk_model.pkl'))
            print("Classifier saved.")
            
    except Exception as e:
        print(f"Classifier Training Failed: {e}")

if __name__ == "__main__":
    train_models()
