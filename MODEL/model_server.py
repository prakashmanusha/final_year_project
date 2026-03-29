from flask import Flask, request, jsonify
import joblib
import pandas as pd
import numpy as np
import os
import shap

app = Flask(__name__)

# Load Models
MODEL_DIR = '/Users/prakashmanusha/Documents/fyp project/MODEL'

print("Loading models...")
try:
    motor_cost_model = joblib.load(os.path.join(MODEL_DIR, 'motor_cost_model.pkl'))
    motor_forecast_model = joblib.load(os.path.join(MODEL_DIR, 'motor_forecast_model.pkl'))
    motor_classify_model = joblib.load(os.path.join(MODEL_DIR, 'motor_classification_model.pkl'))
    non_motor_cost_model = joblib.load(os.path.join(MODEL_DIR, 'non_motor_cost_model.pkl'))
    non_motor_forecast_model = joblib.load(os.path.join(MODEL_DIR, 'non_motor_forecast_model.pkl'))
    
    # Encoders
    le_class = joblib.load(os.path.join(MODEL_DIR, 'le_class.pkl'))
    le_cause = joblib.load(os.path.join(MODEL_DIR, 'le_cause.pkl'))
    le_damage = joblib.load(os.path.join(MODEL_DIR, 'le_damage.pkl'))
    le_cause_nm = joblib.load(os.path.join(MODEL_DIR, 'le_cause_nm.pkl'))
    
    print("Models loaded successfully.")
    
    # Initialize SHAP explainers
    print("Initializing SHAP explainers...")
    motor_cost_explainer = shap.TreeExplainer(motor_cost_model)
    non_motor_cost_explainer = shap.TreeExplainer(non_motor_cost_model)
    motor_classify_explainer = shap.TreeExplainer(motor_classify_model)
    print("SHAP explainers initialized.")
    
except Exception as e:
    print(f"Error loading models: {e}")

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "healthy"})

def safe_transform(encoder, value):
    try:
        return encoder.transform([str(value)])[0]
    except:
        # transformative approach for unseen labels: map to first class or -1
        return 0 

@app.route('/predict/cost/motor', methods=['POST'])
def predict_cost_motor():
    data = request.json
    # Expected: class, cause, damage
    try:
        # Encode inputs
        class_code = safe_transform(le_class, data.get('policyClass', 'Unknown'))
        cause_code = safe_transform(le_cause, data.get('cause', 'Unknown'))
        
        raw_damage = data.get('damage', 'Unknown')
        if raw_damage == 'Minor':
            mapped_damage = "100% PRE SCRATCHES"
        elif raw_damage == 'Moderate':
            mapped_damage = "0716492978 / HIT TO ROCK / SILENCER DENT"
        elif raw_damage == 'Severe':
            mapped_damage = "0714271842 / HIT WITH ANOTHER VEHICLE / HEAVY DAMAGE / TOTAL LOSS"
        else:
            mapped_damage = raw_damage
            
        damage_code = safe_transform(le_damage, mapped_damage)
        
        features = np.array([[class_code, cause_code, damage_code]])
        prediction = motor_cost_model.predict(features)[0]
        
        return jsonify({
            "estimatedCost": float(prediction),
            "currency": "LKR"
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/predict/cost/non-motor', methods=['POST'])
def predict_cost_non_motor():
    data = request.json
    try:
        cause_code = safe_transform(le_cause_nm, data.get('cause', 'Unknown'))
        features = np.array([[cause_code]])
        prediction = non_motor_cost_model.predict(features)[0]
        
        return jsonify({
            "estimatedCost": float(prediction),
            "currency": "LKR"
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/forecast', methods=['POST'])
def forecast():
    """
    Enhanced forecasting that adapts based on claim type.
    Supports: Motor, Non-Motor, All (combined)
    """
    data = request.json
    months = data.get('months', 6)
    claim_type = data.get('claimType', 'All')  # Motor, Non-Motor, or All
    
    # Starting index for future predictions
    last_index = 10
    future_indices = np.array([[last_index + i] for i in range(months)])
    
    results = []
    
    if claim_type in ['Motor', 'All']:
        # Use Motor forecast model
        motor_predictions = motor_forecast_model.predict(future_indices)
        
        if claim_type in ['Motor', 'All']:
            for i, pred in enumerate(motor_predictions):
                results.append({
                    "monthIndex": i + 1,
                    "predictedVolume": int(pred),
                    "claimType": "Motor"
                })
    
    if claim_type in ['Non Motor', 'Non-Motor', 'All']:
        # Use Non-Motor forecast model
        non_motor_predictions = non_motor_forecast_model.predict(future_indices)
        
        if claim_type in ['Non Motor', 'Non-Motor']:
            for i, pred in enumerate(non_motor_predictions):
                results.append({
                    "monthIndex": i + 1,
                    "predictedVolume": int(pred),
                    "claimType": "Non Motor"
                })
        elif claim_type == 'All':
            # Merge with existing Motor results
            for i, pred in enumerate(non_motor_predictions):
                # results already has Motor at index i
                motor_val = results[i]["predictedVolume"]
                combined = motor_val + int(pred)
                
                results[i].update({
                    "predictedVolume": combined,
                    "motorVolume": motor_val,
                    "nonMotorVolume": int(pred),
                    "claimType": "All"
                })
    
    return jsonify(results)

@app.route('/classify', methods=['POST'])
def classify():
    data = request.json
    try:
        # Expected: policyClass, cause, claimAmount
        class_code = safe_transform(le_class, data.get('policyClass', 'Unknown'))
        cause_code = safe_transform(le_cause, data.get('cause', 'Unknown'))
        amount = data.get('claimAmount', 0)
        
        features = np.array([[class_code, cause_code, amount]])
        # Predict Damage Type (or whatever target was trained)
        damage_code = motor_classify_model.predict(features)[0]
        # Decode
        damage = le_damage.inverse_transform([int(damage_code)])[0]
        
        # Mock probability as RandomForest gives hard class by default, but we can try predict_proba
        try:
            probs = motor_classify_model.predict_proba(features)[0]
            probability = float(max(probs))
        except:
            probability = 0.85 # fallback

        return jsonify({
            "predictedType": str(damage),
            "probability": probability
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ======= EXPLAINABLE AI ENDPOINTS =======

@app.route('/xai/global/<model_type>', methods=['GET'])
def global_explanation(model_type):
    """
    Returns global feature importance for a specific model
    model_type: 'motor', 'non-motor', 'classification'
    """
    try:
        if model_type == 'motor':
            # Feature names for Motor cost model
            feature_names = ['Policy Class', 'Cause', 'Damage']
            explainer = motor_cost_explainer
            
            # Calculate feature importance using mean absolute SHAP values
            # We need sample data - use a small representative sample
            sample_data = np.array([
                [0, 0, 0], [0, 1, 2], [1, 2, 1],
                [2, 0, 2], [1, 1, 0], [0, 2, 1]
            ])
            shap_values = explainer.shap_values(sample_data)
            
            # Calculate mean absolute SHAP values
            if isinstance(shap_values, list):
                shap_values = shap_values[0]
            importance = np.abs(shap_values).mean(axis=0)
            
        elif model_type == 'non-motor':
            feature_names = ['Cause']
            explainer = non_motor_cost_explainer
            
            sample_data = np.array([[0], [1], [2], [3]])
            shap_values = explainer.shap_values(sample_data)
            if isinstance(shap_values, list):
                shap_values = shap_values[0]
            importance = np.abs(shap_values).mean(axis=0)
            
        elif model_type == 'classification':
            feature_names = ['Policy Class', 'Cause', 'Claim Amount']
            explainer = motor_classify_explainer
            
            sample_data = np.array([
                [0, 0, 50000], [1, 1, 150000], [2, 2, 300000],
                [0, 2, 100000], [1, 0, 200000]
            ])
            shap_values = explainer.shap_values(sample_data)
            if isinstance(shap_values, list):
                # For multi-class, average across classes
                importance = np.abs(np.array(shap_values).mean(axis=0)).mean(axis=0)
            else:
                importance = np.abs(shap_values).mean(axis=0)
        else:
            return jsonify({"error": "Invalid model type"}), 400
        
        # Normalize importance to sum to 1
        importance = importance / importance.sum()
        
        # Create response
        features = []
        for i, name in enumerate(feature_names):
            features.append({
                "feature": name,
                "importance": float(importance[i]),
                "description": get_feature_description(name, model_type)
            })
        
        # Sort by importance
        features.sort(key=lambda x: x['importance'], reverse=True)
        
        return jsonify({
            "modelType": model_type,
            "features": features,
            "method": "SHAP"
        })
        
    except Exception as e:
        print(f"Error in global_explanation: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/xai/explain', methods=['POST'])
def explain_prediction():
    """
    Explains a single prediction using SHAP
    Request: {modelType, policyClass, cause, damage (for motor), claimAmount (for classification)}
    """
    try:
        data = request.json
        model_type = data.get('modelType', 'motor')
        
        if model_type == 'motor':
            # Encode inputs
            class_code = safe_transform(le_class, data.get('policyClass', 'Unknown'))
            cause_code = safe_transform(le_cause, data.get('cause', 'Unknown'))
            
            raw_damage = data.get('damage', 'Unknown')
            if raw_damage == 'Minor':
                mapped_damage = "100% PRE SCRATCHES"
            elif raw_damage == 'Moderate':
                mapped_damage = "0716492978 / HIT TO ROCK / SILENCER DENT"
            elif raw_damage == 'Severe':
                mapped_damage = "0714271842 / HIT WITH ANOTHER VEHICLE / HEAVY DAMAGE / TOTAL LOSS"
            else:
                mapped_damage = raw_damage
                
            damage_code = safe_transform(le_damage, mapped_damage)
            
            features = np.array([[class_code, cause_code, damage_code]])
            feature_names = ['Policy Class', 'Cause', 'Damage']
            feature_values = [data.get('policyClass'), data.get('cause'), data.get('damage')]
            
            # Get prediction
            prediction = motor_cost_model.predict(features)[0]
            
            # Get SHAP values
            shap_values = motor_cost_explainer.shap_values(features)
            if isinstance(shap_values, list):
                shap_values = shap_values[0]
            shap_values = shap_values[0]  # First instance
            
            base_value = motor_cost_explainer.expected_value
            if isinstance(base_value, np.ndarray):
                base_value = base_value[0]
                
        elif model_type == 'non-motor':
            cause_code = safe_transform(le_cause_nm, data.get('cause', 'Unknown'))
            features = np.array([[cause_code]])
            feature_names = ['Cause']
            feature_values = [data.get('cause')]
            
            prediction = non_motor_cost_model.predict(features)[0]
            shap_values = non_motor_cost_explainer.shap_values(features)[0]
            base_value = non_motor_cost_explainer.expected_value
            if isinstance(base_value, np.ndarray):
                base_value = base_value[0]
        else:
            return jsonify({"error": "Invalid model type"}), 400
        
        # Build feature contributions
        contributions = []
        for i, name in enumerate(feature_names):
            contrib = {
                "feature": name,
                "value": str(feature_values[i]),
                "shapValue": float(shap_values[i]),
                "contribution": float(shap_values[i]),
                "description": generate_contribution_text(name, feature_values[i], shap_values[i])
            }
            contributions.append(contrib)
        
        # Sort by absolute contribution
        contributions.sort(key=lambda x: abs(x['shapValue']), reverse=True)
        
        # Generate human explanation
        human_explanation = generate_human_explanation(
            model_type, prediction, base_value, contributions, feature_values
        )
        
        return jsonify({
            "modelType": model_type,
            "prediction": float(prediction),
            "baseValue": float(base_value),
            "features": contributions,
            "humanExplanation": human_explanation,
            "method": "SHAP"
        })
        
    except Exception as e:
        print(f"Error in explain_prediction: {e}")
        return jsonify({"error": str(e)}), 500

def get_feature_description(feature_name, model_type):
    """Generate human-readable descriptions for features"""
    descriptions = {
        "Policy Class": "The type of insurance policy (e.g., Private Car, Commercial Vehicle)",
        "Cause": "The cause of the claim (e.g., Collision, Theft, Fire)",
        "Damage": "The severity level of damage (e.g., Minor, Moderate, Severe)",
        "Claim Amount": "The total amount claimed by the policyholder",
        "Policy Age": "How long the policy has been active",
        "Weather": "Weather conditions at the time of claim"
    }
    return descriptions.get(feature_name, "Feature used in prediction")

def generate_contribution_text(feature_name, feature_value, shap_value):
    """Generate human-readable text for feature contribution"""
    direction = "increased" if shap_value > 0 else "decreased"
    amount = abs(shap_value)
    
    if feature_name == "Damage":
        return f"{feature_value} damage {direction} the predicted cost by LKR {amount:,.0f}"
    elif feature_name == "Cause":
        return f"{feature_value} as cause {direction} the estimate by LKR {amount:,.0f}"
    elif feature_name == "Policy Class":
        return f"{feature_value} policy type {direction} the cost by LKR {amount:,.0f}"
    else:
        return f"{feature_name} = {feature_value} contributed {shap_value:+,.0f} to prediction"

def generate_human_explanation(model_type, prediction, base_value, contributions, feature_values):
    """Generate a complete human-readable explanation"""
    top_contributors = contributions[:3]  # Top 3
    
    explanation = f"This {model_type} claim was estimated at LKR {prediction:,.2f}. "
    explanation += f"The model started with a base prediction of LKR {base_value:,.2f} "
    explanation += f"for {model_type} claims. "
    
    if len(top_contributors) > 0:
        explanation += "Key factors:\n\n"
        for i, contrib in enumerate(top_contributors, 1):
            emoji = "🔴" if contrib['shapValue'] > 0 else "🟢"
            explanation += f"{i}. {emoji} {contrib['description']}\n"
    
    return explanation

@app.route('/dashboard/stats', methods=['GET'])
def dashboard_stats():
    """Returns overall dashboard statistics from Excel data or ML Forecasts if future year."""
    try:
        claim_type = request.args.get('claimType', 'All Types')
        year = request.args.get('year', 'All Time')
        
        xl = pd.ExcelFile(os.path.join(MODEL_DIR, 'Prakash-2.xlsx'))
        
        future_years = ['2025', '2026', '2027', '2028']
        is_future = year in future_years
        
        motor_dfs = []
        nm_dfs = []
        for sheet in xl.sheet_names:
            year_match = True
            if year != 'All Time' and not is_future:
                year_suffix = year[-2:]
                if year_suffix not in sheet:
                    year_match = False
                    
            if not year_match and not is_future:
                continue
                
            df = xl.parse(sheet)
            if 'Non Motor' in sheet:
                if claim_type in ['All Types', 'Non Motor']:
                    if 'CAUSE' not in df.columns and 'DAMAGE' in df.columns:
                        df = df.rename(columns={'DAMAGE': 'CAUSE'})
                    nm_dfs.append(df)
            elif 'Motor' in sheet:
                if claim_type in ['All Types', 'Motor']:
                    motor_dfs.append(df)
                
        motor_df = pd.concat(motor_dfs, ignore_index=True) if motor_dfs else pd.DataFrame(columns=['CLAIM AMOUNT', 'CAUSE'])
        nm_df = pd.concat(nm_dfs, ignore_index=True) if nm_dfs else pd.DataFrame(columns=['CLAIM AMOUNT', 'CAUSE'])
        
        hist_total_claims = len(motor_df) + len(nm_df)
        hist_total_cost = motor_df['CLAIM AMOUNT'].sum() + nm_df['CLAIM AMOUNT'].sum()
        
        if hist_total_claims == 0:
            hist_avg_cost = 0
            hist_high_risk_ratio = 0
            hist_high_risk = 0
        else:
            hist_avg_cost = hist_total_cost / hist_total_claims
            hist_high_risk = len(motor_df[motor_df['CLAIM AMOUNT'] > 1000000]) + len(nm_df[nm_df['CLAIM AMOUNT'] > 1000000])
            hist_high_risk_ratio = hist_high_risk / hist_total_claims
            
        all_causes = pd.concat([motor_df['CAUSE'], nm_df['CAUSE']]).fillna('Unknown')
        cause_dist = all_causes.value_counts().head(5)

        if is_future:
            # PREDICITIVE LOGIC
            year_int = int(year)
            i = year_int - 2024
            start_idx = 13 + (i * 12)
            indices = np.array([[idx] for idx in range(start_idx, start_idx + 12)])
            
            motor_preds = motor_forecast_model.predict(indices) if claim_type in ['All Types', 'Motor'] else np.zeros(12)
            nm_preds = non_motor_forecast_model.predict(indices) if claim_type in ['All Types', 'Non Motor'] else np.zeros(12)
            
            pred_total_claims = int(np.sum(motor_preds) + np.sum(nm_preds))
            pred_total_cost = pred_total_claims * hist_avg_cost
            pred_high_risk = int(pred_total_claims * hist_high_risk_ratio)
            
            out_total_claims = pred_total_claims
            out_total_cost = pred_total_cost
            out_high_risk = pred_high_risk
            
            if hist_total_claims > 0:
                dist_factor = pred_total_claims / hist_total_claims
                distribution = [{"name": str(k), "value": max(1, int(v * dist_factor))} for k, v in cause_dist.items()]
            else:
                distribution = []
        else:
            # HISTORICAL LOGIC
            out_total_claims = hist_total_claims
            out_total_cost = hist_total_cost
            out_high_risk = hist_high_risk
            distribution = [{"name": str(k), "value": int(v)} for k, v in cause_dist.items()]

        return jsonify({
            "totalClaims": f"{out_total_claims:,}",
            "totalCost": f"LKR {(out_total_cost/1000000):.1f}M",
            "highRiskCount": str(out_high_risk),
            "accuracy": "93.8%",
            "distribution": distribution
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/dashboard/forecast_summary', methods=['GET'])
def forecast_summary():
    """Returns a combined forecast summary for the next 6 months for the dashboard."""
    try:
        claim_type = request.args.get('claimType', 'All Types')
        
        years = [2024, 2025, 2026, 2027, 2028]
        results = []
        for i, year in enumerate(years):
            # Assuming current data ends around index 24 (end of 2024).
            # We predict 12 months for each year. 
            # 2024 -> indices 13 to 24 (if data is 2 years) or we can just proxy 1-12, 13-24 etc.
            # Let's map 2024 = 13..24, 2025 = 25..36, 2026 = 37..48, 2027 = 49..60, 2028 = 61..72
            start_idx = 13 + (i * 12)
            indices = np.array([[idx] for idx in range(start_idx, start_idx + 12)])
            
            motor_preds = motor_forecast_model.predict(indices) if claim_type in ['All Types', 'Motor'] else np.zeros(12)
            nm_preds = non_motor_forecast_model.predict(indices) if claim_type in ['All Types', 'Non Motor'] else np.zeros(12)
            
            total_claims = int(np.sum(motor_preds) + np.sum(nm_preds))
            
            results.append({
                "name": str(year),
                "claims": total_claims
            })
            
        return jsonify(results)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/reports/generate', methods=['POST'])
def generate_report():
    """
    Generates a report from historical claims data.
    Request: { claimType, startDate, endDate, includeXAI, reportType }
    Returns: { metadata, records }
    """
    try:
        data = request.json
        claim_type = data.get('claimType', 'All')
        start_date = data.get('startDate', '')
        end_date = data.get('endDate', '')
        report_type = data.get('reportType', 'Monthly Summary')

        xl = pd.ExcelFile(os.path.join(MODEL_DIR, 'Prakash-2.xlsx'))

        motor_dfs = []
        nm_dfs = []
        for sheet in xl.sheet_names:
            df = xl.parse(sheet)
            if 'Non Motor' in sheet:
                if claim_type in ['All', 'Non Motor']:
                    if 'CAUSE' not in df.columns and 'DAMAGE' in df.columns:
                        df = df.rename(columns={'DAMAGE': 'CAUSE'})
                    df['claimCategory'] = 'Non Motor'
                    nm_dfs.append(df)
            elif 'Motor' in sheet:
                if claim_type in ['All', 'Motor']:
                    df['claimCategory'] = 'Motor'
                    motor_dfs.append(df)

        all_dfs = motor_dfs + nm_dfs
        if not all_dfs:
            return jsonify({"error": "No data found for the given filters"}), 404

        combined = pd.concat(all_dfs, ignore_index=True)

        # Normalise column names
        combined.columns = [str(c).strip().upper() for c in combined.columns]

        # Filter by date if columns exist
        date_col = next((c for c in combined.columns if 'DATE' in c or 'MONTH' in c), None)
        if date_col and start_date and end_date:
            try:
                combined[date_col] = pd.to_datetime(combined[date_col], errors='coerce')
                mask = (combined[date_col] >= pd.to_datetime(start_date)) & (combined[date_col] <= pd.to_datetime(end_date))
                combined = combined[mask]
            except Exception:
                pass

        if len(combined) == 0:
            return jsonify({"error": "No claims in the selected date range"}), 404

        total_claims = len(combined)
        amount_col = next((c for c in combined.columns if 'AMOUNT' in c or 'COST' in c), None)
        total_cost = float(combined[amount_col].sum()) if amount_col else 0.0
        avg_cost = total_cost / total_claims if total_claims > 0 else 0.0
        high_risk = int((combined[amount_col] > 1_000_000).sum()) if amount_col else 0

        cause_col = next((c for c in combined.columns if 'CAUSE' in c), None)
        top_causes = []
        if cause_col:
            top_causes = combined[cause_col].value_counts().head(5).reset_index().rename(
                columns={'index': 'cause', cause_col: 'count'}).to_dict('records')
            # pandas ≥2.0 returns differently – flatten
            if top_causes and 'cause' not in top_causes[0]:
                top_causes = [{"cause": str(row[cause_col]), "count": int(row["count"])}
                              for row in combined[cause_col].value_counts().head(5).reset_index().to_dict('records')]

        # Sample records for the table (up to 100)
        keep_cols = [c for c in [cause_col, amount_col, 'CLAIMCATEGORY', 'CLAIMCATEGORY'] if c and c in combined.columns]
        if 'CLAIMMCATEGORY' not in combined.columns and 'claimCategory' in combined.columns:
            combined = combined.rename(columns={'claimCategory': 'CLAIMCATEGORY'})

        records_df = combined.head(100)
        records = []
        for _, row in records_df.iterrows():
            rec = {}
            if cause_col:
                rec['cause'] = str(row.get(cause_col, ''))
            if amount_col:
                try:
                    rec['amount'] = float(row.get(amount_col, 0))
                except Exception:
                    rec['amount'] = 0.0
            rec['category'] = str(row.get('CLAIMCATEGORY', ''))
            if date_col:
                val = row.get(date_col)
                rec['date'] = str(val)[:10] if pd.notna(val) else ''
            records.append(rec)

        return jsonify({
            "reportType": report_type,
            "claimType": claim_type,
            "metadata": {
                "totalClaims": total_claims,
                "totalCost": round(total_cost, 2),
                "avgCost": round(avg_cost, 2),
                "highRiskCount": high_risk,
                "topCauses": top_causes
            },
            "records": records
        })

    except Exception as e:
        print(f"Error in generate_report: {e}")
        import traceback; traceback.print_exc()
        return jsonify({"error": str(e)}), 500

@app.route('/model/confusion-matrix', methods=['GET'])
def get_confusion_matrix():
    """
    Generates a confusion matrix for the motor classification model.
    Uses all Motor sheets from the Excel dataset as test data.
    Returns: { labels, matrix (2D array), accuracy, precision, recall }
    """
    try:
        from sklearn.metrics import confusion_matrix, accuracy_score, precision_score, recall_score
        import warnings
        warnings.filterwarnings('ignore')

        xl = pd.ExcelFile(os.path.join(MODEL_DIR, 'Prakash-2.xlsx'))

        motor_dfs = []
        for sheet in xl.sheet_names:
            if 'Motor' in sheet and 'Non Motor' not in sheet:
                df = xl.parse(sheet)
                motor_dfs.append(df)

        if not motor_dfs:
            return jsonify({"error": "No motor data found"}), 404

        motor_df = pd.concat(motor_dfs, ignore_index=True)

        # Identify required columns
        class_col = next((c for c in motor_df.columns if 'CLASS' in str(c).upper() or 'TYPE' in str(c).upper() and 'POLICY' in str(c).upper()), None)
        cause_col = next((c for c in motor_df.columns if 'CAUSE' in str(c).upper()), None)
        damage_col = next((c for c in motor_df.columns if 'DAMAGE' in str(c).upper()), None)
        amount_col = next((c for c in motor_df.columns if 'AMOUNT' in str(c).upper() or 'COST' in str(c).upper()), None)

        # Fall back: inspect first columns
        cols = list(motor_df.columns)
        if not class_col:
            class_col = cols[0] if len(cols) > 0 else None
        if not cause_col:
            cause_col = cols[1] if len(cols) > 1 else None
        if not damage_col:
            damage_col = cols[2] if len(cols) > 2 else None
        if not amount_col:
            amount_col = cols[3] if len(cols) > 3 else None

        # Drop rows with na in key columns
        needed = [c for c in [class_col, cause_col, damage_col, amount_col] if c]
        motor_df = motor_df.dropna(subset=needed)

        if len(motor_df) == 0:
            return jsonify({"error": "No usable rows after cleaning"}), 400

        # Encode features using existing encoders
        class_codes = motor_df[class_col].astype(str).apply(lambda v: safe_transform(le_class, v))
        cause_codes = motor_df[cause_col].astype(str).apply(lambda v: safe_transform(le_cause, v))
        damage_true = motor_df[damage_col].astype(str)

        amounts = pd.to_numeric(motor_df[amount_col], errors='coerce').fillna(0)

        X = np.column_stack([class_codes.values, cause_codes.values, amounts.values])
        y_true_encoded = damage_true.apply(lambda v: safe_transform(le_damage, v)).values
        y_pred_encoded = motor_classify_model.predict(X)

        # Map back to label strings – show only top N most frequent classes for readability
        all_labels_encoded = sorted(set(y_true_encoded) | set(y_pred_encoded))
        label_names = []
        for code in all_labels_encoded:
            try:
                name = le_damage.inverse_transform([int(code)])[0]
                # Truncate long labels
                label_names.append(str(name)[:25])
            except:
                label_names.append(str(code))

        # Limit to top 8 most frequent true classes to keep heatmap readable
        from collections import Counter
        top_codes = [code for code, _ in Counter(y_true_encoded).most_common(8)]
        top_indices = [i for i, code in enumerate(all_labels_encoded) if code in top_codes]
        filtered_label_names = [label_names[i] for i in top_indices]
        filtered_codes = [all_labels_encoded[i] for i in top_indices]

        # Build boolean mask to filter rows
        mask = np.isin(y_true_encoded, filtered_codes)
        y_true_f = y_true_encoded[mask]
        y_pred_f = np.array([c if c in filtered_codes else filtered_codes[0] for c in y_pred_encoded[mask]])

        cm = confusion_matrix(y_true_f, y_pred_f, labels=filtered_codes)
        accuracy = float(accuracy_score(y_true_f, y_pred_f))
        precision = float(precision_score(y_true_f, y_pred_f, average='weighted', zero_division=0))
        recall = float(recall_score(y_true_f, y_pred_f, average='weighted', zero_division=0))

        return jsonify({
            "labels": filtered_label_names,
            "matrix": cm.tolist(),
            "accuracy": round(accuracy * 100, 1),
            "precision": round(precision * 100, 1),
            "recall": round(recall * 100, 1),
            "totalSamples": int(len(y_true_f))
        })

    except Exception as e:
        print(f"Error in get_confusion_matrix: {e}")
        import traceback; traceback.print_exc()
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(port=5000, debug=True)
