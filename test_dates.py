import pandas as pd
import os

# Test loading the CSV
df = pd.read_csv('expenses.csv')
print('Raw dates:')
print(df['Date'].tolist())

# Test conversion
df['Date'] = pd.to_datetime(df['Date'], errors='coerce', format='mixed')
print('Converted dates:')
print(df['Date'].tolist())
print('Dtype:', df['Date'].dtype)

# Test .dt accessor
try:
    months = df['Date'].dt.month
    print('Months:', months.tolist())
    print('SUCCESS: .dt accessor works!')
except Exception as e:
    print('ERROR:', e)