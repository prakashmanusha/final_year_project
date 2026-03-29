import pandas as pd
import json

file_path = '/Users/prakashmanusha/Documents/fyp project/MODEL/Prakash-2.xlsx'

def get_stats():
    xl = pd.ExcelFile(file_path)
    motor_dfs = []
    nm_dfs = []
    for sheet in xl.sheet_names:
        df = xl.parse(sheet)
        if 'Non Motor' in sheet:
            if 'CAUSE' not in df.columns and 'DAMAGE' in df.columns:
                df = df.rename(columns={'DAMAGE': 'CAUSE'})
            nm_dfs.append(df)
        elif 'Motor' in sheet:
            motor_dfs.append(df)
            
    motor_df = pd.concat(motor_dfs, ignore_index=True) if motor_dfs else pd.DataFrame(columns=['CLAIM AMOUNT', 'CAUSE'])
    non_motor_df = pd.concat(nm_dfs, ignore_index=True) if nm_dfs else pd.DataFrame(columns=['CLAIM AMOUNT', 'CAUSE'])
    
    total_claims = len(motor_df) + len(non_motor_df)
    
    # Motor stats
    motor_total_cost = motor_df['CLAIM AMOUNT'].sum()
    # Non-motor stats
    nm_total_cost = non_motor_df['CLAIM AMOUNT'].sum()
    
    total_cost = motor_total_cost + nm_total_cost
    
    # High risk (claims > some threshold, e.g., mean + 2*std or just a fixed value)
    motor_high = len(motor_df[motor_df['CLAIM AMOUNT'] > 1000000])
    nm_high = len(non_motor_df[non_motor_df['CLAIM AMOUNT'] > 1000000])
    
    # Distribution by cause (combine top 5)
    all_causes = pd.concat([motor_df['CAUSE'], non_motor_df['CAUSE']])
    cause_dist = all_causes.value_counts().head(5).to_dict()
    
    stats = {
        "totalClaims": f"{total_claims:,}",
        "totalCost": f"${(total_cost/1000000):.1f}M",
        "highRiskCount": str(motor_high + nm_high),
        "accuracy": "92.4%", # Mock or from training report
        "distribution": [{"name": k, "value": int(v)} for k, v in cause_dist.items()]
    }
    return stats

if __name__ == "__main__":
    print(json.dumps(get_stats(), indent=2))
