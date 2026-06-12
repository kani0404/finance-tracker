import os
import pandas as pd

# Remove corrupted file
if os.path.exists('expenses.csv'):
    os.remove('expenses.csv')

# Create clean CSV
df = pd.DataFrame({
    'Date': ['2026-03-24', '2026-03-24', '2026-03-24'],
    'Category': ['Food', 'Bills', 'Health'],
    'Amount': [100.0, 100.0, 500.0],
    'Description': ['chappathi dhal', 'chappathi dhal', 'for my sister']
})

df.to_csv('expenses.csv', index=False)
print('CSV recreated successfully')