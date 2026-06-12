import pandas as pd
import os

EXPENSES_FILE = 'expenses.csv'

if os.path.exists(EXPENSES_FILE):
    df = pd.read_csv(EXPENSES_FILE)
    print('Before conversion:')
    print(df['Date'].head())
    df['Date'] = pd.to_datetime(df['Date'], errors='coerce')
    print('After conversion:')
    print(df['Date'].head())
    df.to_csv(EXPENSES_FILE, index=False)
    print('CSV cleaned up')