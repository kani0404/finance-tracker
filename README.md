# Personal Finance Tracker

A comprehensive personal finance management application built with Python and Streamlit.

## Features

- **Expense Management**: Add, view, edit, and delete expenses
- **Budget Tracking**: Set monthly budgets with progress visualization
- **Analytics Dashboard**: Interactive charts and spending insights
- **Savings Goals**: Track progress towards financial goals
- **Category Management**: Organize expenses into 9 predefined categories
- **Filtering & Search**: Filter by category, month, and search descriptions

## Installation

1. Clone or download the project files
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

Run the application:
```bash
streamlit run app.py
```

The application will open in your default web browser.

## Project Structure

```
finance-tracker/
├── app.py              # Main Streamlit application
├── finance_tracker.py  # CLI version (legacy)
├── expenses.csv        # Expense data storage
├── budget.txt          # Monthly budget storage
├── savings.txt         # Savings goals storage
├── requirements.txt    # Python dependencies
└── README.md          # This file
```

## Categories

The application uses these 9 expense categories:
- Food
- Travel
- Shopping
- Bills
- Entertainment
- Health
- Education
- Groceries
- Others

## Data Storage

- **expenses.csv**: Stores all expense records with columns: Date, Category, Amount, Description
- **budget.txt**: Stores the monthly budget amount
- **savings.txt**: Stores savings goals and progress

## Features Overview

### Dashboard
- Overview of current month's spending
- Budget progress bar with warnings
- Recent expenses table
- Category spending distribution

### Add Expense
- Date picker for expense date
- Dropdown selection for categories
- Amount input with validation
- Description field

### View Expenses
- Filter by category and month
- Search by description
- Sortable expense table
- Total amount summary

### Edit/Delete Expenses
- Select expense from dropdown
- Edit all fields
- Delete confirmation

### Budget Management
- Set monthly budget
- View current budget
- Budget progress tracking

### Analytics
- Pie chart for category distribution
- Bar chart for category comparison
- Line chart for monthly spending trends
- Summary statistics

### Savings Goals
- Add new savings goals
- Track progress with visual indicators
- Update saved amounts
- Delete goals

## Requirements

- Python 3.8+
- Streamlit
- Pandas
- Plotly
- Matplotlib

## License

This project is open source and available under the MIT License.