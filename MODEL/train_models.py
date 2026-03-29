import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier, GradientBoostingRegressor
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import mean_squared_error, accuracy_score, classification_report
import joblib
import warnings

warnings.filterwarnings('ignore')

excel_path = '/Users/prakashmanusha/Documents/fyp project/MODEL/Prakash-2.xlsx'
output_report = '/Users/prakashmanusha/Documents/fyp project/MODEL/training_report.txt'

def train_motor_models(df):
    results = "\n=== MOTOR CLAIMS MODEL TRAINING ===\n"
    
    # Preprocessing
    df['LOSS_DATE'] = pd.to_datetime(df['LOSS_DATE'])
    # Drop irrelevant
    df_clean = df.drop(columns=['No.', 'NAME_OF_INSURED'], errors='ignore')
    
    # 1. FORECASTING (Monthly Volume)
    df_clean['MonthYear'] = df_clean['LOSS_DATE'].dt.to_period('M')
    monthly_counts = df_clean.groupby('MonthYear').size().reset_index(name='Count')
    monthly_counts['MonthIndex'] = range(len(monthly_counts))
    
    # Train Forecasting Model (Simple Regression on Time)
    X_f = monthly_counts[['MonthIndex']]
    y_f = monthly_counts['Count']
    if len(X_f) > 5: # Only if enough data
        model_forecast = LinearRegression()
        model_forecast.fit(X_f, y_f)
        forecast_pred = model_forecast.predict(X_f)
        mse_f = mean_squared_error(y_f, forecast_pred)
        results += f"\n[Forecasting] Monthly Claim Volume Model trained. MSE: {mse_f:.2f}\n"
    else:
        results += "\n[Forecasting] Not enough data points specific for robust time-series forecasting.\n"

    # 2. COST ESTIMATION (Regression)
    # Encode Categoricals
    le_class = LabelEncoder()
    le_cause = LabelEncoder()
    le_damage = LabelEncoder()
    
    # Handle missing
    df_clean['CLASS'] = df_clean['CLASS'].fillna('Unknown')
    df_clean['CAUSE'] = df_clean['CAUSE'].fillna('Unknown')
    df_clean['DAMAGE'] = df_clean['DAMAGE'].fillna('Unknown')
    df_clean['CLAIM AMOUNT'] = df_clean['CLAIM AMOUNT'].fillna(df_clean['CLAIM AMOUNT'].mean())

    df_clean['CLASS_Code'] = le_class.fit_transform(df_clean['CLASS'].astype(str))
    df_clean['CAUSE_Code'] = le_cause.fit_transform(df_clean['CAUSE'].astype(str))
    df_clean['DAMAGE_Code'] = le_damage.fit_transform(df_clean['DAMAGE'].astype(str))
    
    X_cost = df_clean[['CLASS_Code', 'CAUSE_Code', 'DAMAGE_Code']]
    y_cost = df_clean['CLAIM AMOUNT']
    
    X_train_c, X_test_c, y_train_c, y_test_c = train_test_split(X_cost, y_cost, test_size=0.2, random_state=42)
    
    # Use GradientBoostingRegressor instead of XGBoost
    model_cost = GradientBoostingRegressor(n_estimators=100, random_state=42)
    model_cost.fit(X_train_c, y_train_c)
    
    y_pred_c = model_cost.predict(X_test_c)
    rmse_c = np.sqrt(mean_squared_error(y_test_c, y_pred_c))
    results += f"[Cost Estimation] Gradient Boosting RMSE: {rmse_c:.2f}\n"
    
    # 3. CLASSIFICATION (Predicting Damage Type based on Cause/Class)
    # Let's predict 'DAMAGE' based on Cause and Class
    X_cls = df_clean[['CLASS_Code', 'CAUSE_Code', 'CLAIM AMOUNT']]
    y_cls = df_clean['DAMAGE_Code']
    
    X_train_cl, X_test_cl, y_train_cl, y_test_cl = train_test_split(X_cls, y_cls, test_size=0.2, random_state=42)
    
    model_classify = RandomForestClassifier(n_estimators=100, random_state=42)
    model_classify.fit(X_train_cl, y_train_cl)
    
    y_pred_cl = model_classify.predict(X_test_cl)
    acc_cl = accuracy_score(y_test_cl, y_pred_cl)
    results += f"[Classification] Random Forest Accuracy (Predicting Damage Type): {acc_cl:.2f}\n"
    
    # Feature Importance for Cost
    results += "\n-- Feature Importance (Cost Estimation) --\n"
    importances = model_cost.feature_importances_
    features = ['CLASS', 'CAUSE', 'DAMAGE']
    for i, v in enumerate(importances):
        results += f"{features[i]}: {v:.4f}\n"

    # SAVE MODELS
    joblib.dump(model_forecast, '/Users/prakashmanusha/Documents/fyp project/MODEL/motor_forecast_model.pkl')
    joblib.dump(model_cost, '/Users/prakashmanusha/Documents/fyp project/MODEL/motor_cost_model.pkl')
    joblib.dump(model_classify, '/Users/prakashmanusha/Documents/fyp project/MODEL/motor_classification_model.pkl')
    # Save Encoders
    joblib.dump(le_class, '/Users/prakashmanusha/Documents/fyp project/MODEL/le_class.pkl')
    joblib.dump(le_cause, '/Users/prakashmanusha/Documents/fyp project/MODEL/le_cause.pkl')
    joblib.dump(le_damage, '/Users/prakashmanusha/Documents/fyp project/MODEL/le_damage.pkl')
    
    results += "\n[System] Motor Models and Encoders saved to disk.\n"

    return results

def train_non_motor_models(df):
    results = "\n=== NON-MOTOR CLAIMS MODEL TRAINING ===\n"
    
    df['LOSS_DATE'] = pd.to_datetime(df['LOSS_DATE'])
    df_clean = df.drop(columns=['No.', 'NAME_OF_INSURED'], errors='ignore')
    
    # Cost Estimation
    le_cause_nm = LabelEncoder()
    df_clean['CAUSE'] = df_clean['CAUSE'].fillna('Unknown')
    df_clean['CLAIM AMOUNT'] = df_clean['CLAIM AMOUNT'].fillna(df_clean['CLAIM AMOUNT'].mean())
    df_clean['CAUSE_Code'] = le_cause_nm.fit_transform(df_clean['CAUSE'].astype(str))
    
    X_cost = df_clean[['CAUSE_Code']]
    y_cost = df_clean['CLAIM AMOUNT']
    
    X_train, X_test, y_train, y_test = train_test_split(X_cost, y_cost, test_size=0.2, random_state=42)
    model_cost_nm = RandomForestRegressor(n_estimators=100, random_state=42)
    model_cost_nm.fit(X_train, y_train)
    
    y_pred = model_cost_nm.predict(X_test)
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))
    results += f"[Cost Estimation] Random Forest RMSE: {rmse:.2f}\n"
    
    # NEW: FORECASTING (Monthly Volume)
    df_clean['MonthYear'] = df_clean['LOSS_DATE'].dt.to_period('M')
    monthly_counts = df_clean.groupby('MonthYear').size().reset_index(name='Count')
    monthly_counts['MonthIndex'] = range(len(monthly_counts))
    
    X_f = monthly_counts[['MonthIndex']]
    y_f = monthly_counts['Count']
    model_forecast_nm = LinearRegression()
    model_forecast_nm.fit(X_f, y_f)
    results += f"[Forecasting] Non-Motor Linear Regression Volume Model trained.\n"

    # Save Non-Motor Models
    joblib.dump(model_cost_nm, '/Users/prakashmanusha/Documents/fyp project/MODEL/non_motor_cost_model.pkl')
    joblib.dump(model_forecast_nm, '/Users/prakashmanusha/Documents/fyp project/MODEL/non_motor_forecast_model.pkl')
    joblib.dump(le_cause_nm, '/Users/prakashmanusha/Documents/fyp project/MODEL/le_cause_nm.pkl')
    results += "[System] Non-Motor Models (Cost + Forecast) saved to disk.\n"
    
    return results

if __name__ == "__main__":
    final_report = "AI MODEL TRAINING REPORT\n========================\n"
    
    try:
        xl = pd.ExcelFile(excel_path)
        
        motor_dfs = []
        non_motor_dfs = []
        
        for sheet in xl.sheet_names:
            df = xl.parse(sheet)
            if 'Non Motor' in sheet:
                # Fix the missing CAUSE column issue in 2024 sheet
                if 'CAUSE' not in df.columns and 'DAMAGE' in df.columns:
                    df = df.rename(columns={'DAMAGE': 'CAUSE'})
                non_motor_dfs.append(df)
            elif 'Motor' in sheet:
                motor_dfs.append(df)
                
        if motor_dfs:
            df_motor = pd.concat(motor_dfs, ignore_index=True)
            final_report += train_motor_models(df_motor)
            
        if non_motor_dfs:
            df_non_motor = pd.concat(non_motor_dfs, ignore_index=True)
            final_report += train_non_motor_models(df_non_motor)
            
    except Exception as e:
        final_report += f"\nCRITICAL ERROR: {str(e)}\n"
        
    print(final_report)
    
    with open(output_report, 'w') as f:
        f.write(final_report)
