import pandas as pd

file_path = '/Users/prakashmanusha/Documents/fyp project/MODEL/Prakash.xlsx'
motor_df = pd.read_excel(file_path, sheet_name='Motor')
non_motor_df = pd.read_excel(file_path, sheet_name='Non Motor')

print("--- MOTOR CAUSES ---")
print(motor_df['CAUSE'].unique().tolist())

print("\n--- MOTOR CLASSES (If any) ---")
if 'CLASS' in motor_df.columns:
    print(motor_df['CLASS'].unique().tolist())

print("\n--- NON-MOTOR CAUSES ---")
print(non_motor_df['CAUSE'].unique().tolist())
