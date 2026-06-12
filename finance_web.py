import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, date
import os

# File paths
EXPENSES_FILE = "expenses.csv"
BUDGET_FILE = "budget.txt"
SAVINGS_FILE = "savings.txt"
CATEGORY_BUDGET_FILE = "category_budget.txt"

# Categories as per requirement
CATEGORIES = ["Food", "Travel", "Shopping", "Bills", "Entertainment", "Health", "Education", "Groceries", "Others"]

def load_expenses():
    """Load expenses from CSV file"""
    if os.path.exists(EXPENSES_FILE):
        try:
            df = pd.read_csv(EXPENSES_FILE)
            # Ensure all required columns exist
            required_cols = ['Date', 'Category', 'Amount', 'Description']
            for col in required_cols:
                if col not in df.columns:
                    df[col] = '' if col == 'Description' else 0.0 if col == 'Amount' else ''
            # Convert Date column to datetime, handling mixed formats
            df['Date'] = pd.to_datetime(df['Date'], errors='coerce', format='mixed')
            df['Amount'] = pd.to_numeric(df['Amount'], errors='coerce')
            # Remove rows with invalid dates
            df = df.dropna(subset=['Date'])
            # Ensure Date column is datetime64[ns]
            df['Date'] = df['Date'].astype('datetime64[ns]')
            return df
        except Exception as e:
            st.error(f"Error loading expenses: {e}")
            return pd.DataFrame(columns=['Date', 'Category', 'Amount', 'Description'])
    else:
        # Create new CSV with header
        df = pd.DataFrame(columns=['Date', 'Category', 'Amount', 'Description'])
        df.to_csv(EXPENSES_FILE, index=False)
        return df

def save_expenses(df):
    """Save expenses to CSV file"""
    # Ensure Date column is datetime before saving
    if 'Date' in df.columns:
        df['Date'] = pd.to_datetime(df['Date'], errors='coerce')
    df.to_csv(EXPENSES_FILE, index=False)
    st.session_state.expenses_df = df

def load_budget():
    """Load monthly budget"""
    if os.path.exists(BUDGET_FILE):
        try:
            with open(BUDGET_FILE, 'r') as f:
                return float(f.read().strip())
        except:
            return 0.0
    return 0.0

def save_budget(budget):
    """Save monthly budget"""
    with open(BUDGET_FILE, 'w') as f:
        f.write(str(budget))

def load_savings_goals():
    """Load savings goals"""
    if os.path.exists(SAVINGS_FILE):
        try:
            df = pd.read_csv(SAVINGS_FILE)
            return df
        except:
            return pd.DataFrame(columns=['Goal', 'Target_Amount', 'Saved_Amount'])
    else:
        df = pd.DataFrame(columns=['Goal', 'Target_Amount', 'Saved_Amount'])
        df.to_csv(SAVINGS_FILE, index=False)
        return df

def save_savings_goals(df):
    """Save savings goals"""
    df.to_csv(SAVINGS_FILE, index=False)

def load_category_budgets():
    """Load category budgets"""
    category_budgets = {}
    if os.path.exists(CATEGORY_BUDGET_FILE):
        try:
            with open(CATEGORY_BUDGET_FILE, 'r') as f:
                for line in f:
                    if ':' in line:
                        category, budget = line.strip().split(':', 1)
                        category_budgets[category] = float(budget)
        except:
            pass
    return category_budgets

def save_category_budgets(category_budgets):
    """Save category budgets"""
    with open(CATEGORY_BUDGET_FILE, 'w') as f:
        for category, budget in category_budgets.items():
            f.write(f"{category}:{budget}\n")

def get_category_budget_status(expenses_df, category_budgets):
    """Get budget status for each category"""
    current_month = datetime.now().month
    current_year = datetime.now().year

    # Get current month expenses by category
    current_expenses = expenses_df[
        (expenses_df['Date'].dt.month == current_month) &
        (expenses_df['Date'].dt.year == current_year)
    ]

    category_spending = current_expenses.groupby('Category')['Amount'].sum().to_dict()

    status = {}
    for category in CATEGORIES:
        budget = category_budgets.get(category, 0)
        spent = category_spending.get(category, 0)
        remaining = budget - spent
        percentage_used = (spent / budget * 100) if budget > 0 else 0

        status[category] = {
            'budget': budget,
            'spent': spent,
            'remaining': remaining,
            'percentage_used': percentage_used,
            'status': 'normal'
        }

        # Determine status based on percentage used
        if budget > 0:
            if percentage_used > 100:
                status[category]['status'] = 'exceeded'
            elif percentage_used >= 90:
                status[category]['status'] = 'warning'
            elif percentage_used >= 70:
                status[category]['status'] = 'caution'
            else:
                status[category]['status'] = 'normal'

    return status

def get_current_month_expenses(df):
    """Get expenses for current month"""
    current_month = datetime.now().month
    current_year = datetime.now().year
    return df[(df['Date'].dt.month == current_month) & (df['Date'].dt.year == current_year)]

# Initialize session state
if 'expenses_df' not in st.session_state:
    st.session_state.expenses_df = load_expenses()

# Initialize message state
if 'message' not in st.session_state:
    st.session_state.message = ""
if 'message_type' not in st.session_state:
    st.session_state.message_type = ""

def show_message():
    """Display and clear session state message"""
    if st.session_state.message:
        if st.session_state.message_type == "success":
            st.success(st.session_state.message)
        elif st.session_state.message_type == "error":
            st.error(st.session_state.message)
        elif st.session_state.message_type == "warning":
            st.warning(st.session_state.message)
        elif st.session_state.message_type == "info":
            st.info(st.session_state.message)

        # Clear message after displaying
        st.session_state.message = ""
        st.session_state.message_type = ""

def main():
    st.set_page_config(page_title="Personal Finance Tracker", page_icon="💰", layout="wide")

    # Hide Streamlit menu, footer, and branding
    hide_streamlit_style = """
    <style>
    #MainMenu {visibility: hidden;}
    header {visibility: hidden;}
    footer {visibility: hidden;}
    .viewerBadge_container__r0zQM {display: none;}
    </style>
    """
    st.markdown(hide_streamlit_style, unsafe_allow_html=True)

    st.title("💰 Personal Finance Tracker")

    # Show any pending messages
    show_message()

    # Sidebar navigation
    menu = st.sidebar.selectbox(
        "Navigation",
        ["Dashboard", "Add Expense", "View Expenses", "Edit/Delete Expenses", "Budget Management",
         "Analytics", "Savings Goals", "Settings"]
    )

    # Load data
    expenses_df = st.session_state.expenses_df

    if menu == "Dashboard":
        show_dashboard(expenses_df)

    elif menu == "Add Expense":
        show_add_expense(expenses_df)

    elif menu == "View Expenses":
        show_view_expenses(expenses_df)

    elif menu == "Edit/Delete Expenses":
        show_edit_delete_expenses(expenses_df)

    elif menu == "Budget Management":
        show_budget_management()

    elif menu == "Analytics":
        show_analytics(expenses_df)

    elif menu == "Savings Goals":
        show_savings_goals()

    elif menu == "Settings":
        show_settings()

def show_dashboard(expenses_df):
    """Display main dashboard"""
    st.header("📊 Dashboard")

    # Load budget data
    total_budget = load_budget()
    category_budgets = load_category_budgets()
    budget_status = get_category_budget_status(expenses_df, category_budgets)

    # Current month expenses
    current_expenses = get_current_month_expenses(expenses_df)
    total_spent = current_expenses['Amount'].sum()

    # Key metrics
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total Spent (This Month)", f"₹{total_spent:,.2f}")

    with col2:
        st.metric("Monthly Budget", f"₹{total_budget:,.2f}")

    with col3:
        remaining = total_budget - total_spent
        st.metric("Remaining Budget", f"₹{remaining:,.2f}", delta=f"{'+' if remaining >= 0 else ''}{remaining:,.2f}")

    with col4:
        if total_budget > 0:
            percentage = (total_spent / total_budget) * 100
            st.metric("Budget Used", f"{percentage:.1f}%")

    # Monthly Comparison
    st.subheader("📊 Monthly Comparison")
    if not expenses_df.empty:
        # Get last month data
        last_month = (datetime.now().replace(day=1) - pd.Timedelta(days=1))
        last_month_expenses = expenses_df[
            (expenses_df['Date'].dt.month == last_month.month) &
            (expenses_df['Date'].dt.year == last_month.year)
        ]
        last_month_total = last_month_expenses['Amount'].sum()

        comp_col1, comp_col2, comp_col3 = st.columns(3)
        with comp_col1:
            st.metric("This Month", f"₹{total_spent:,.0f}")
        with comp_col2:
            st.metric("Last Month", f"₹{last_month_total:,.0f}")
        with comp_col3:
            difference = total_spent - last_month_total
            st.metric("Difference", f"₹{difference:,.0f}", delta=f"{'+' if difference >= 0 else ''}{difference:,.0f}")

    # Smart Spending Insights
    st.subheader("🤖 Smart Spending Insights")
    insights = []

    if not current_expenses.empty:
        # Top spending category
        category_totals = current_expenses.groupby('Category')['Amount'].sum()
        top_category = category_totals.idxmax()
        top_amount = category_totals.max()
        insights.append(f"📈 **{top_category}** is your highest spending category this month (₹{top_amount:,.0f})")

        # Daily average spending
        days_in_month = datetime.now().day
        daily_average = total_spent / days_in_month if days_in_month > 0 else 0
        insights.append(f"📅 **Daily Average**: ₹{daily_average:,.0f} per day")

        # Compare with last month trend
        if last_month_total > 0:
            change_pct = ((total_spent - last_month_total) / last_month_total) * 100
            if change_pct > 20:
                insights.append(f"⚠️ **Spending Alert**: {change_pct:.1f}% increase compared to last month")
            elif change_pct < -20:
                insights.append(f"✅ **Great Job**: {abs(change_pct):.1f}% decrease in spending compared to last month")

        # Budget alerts
        if total_budget > 0:
            days_remaining = 30 - datetime.now().day  # Approximate
            if days_remaining > 0:
                daily_budget_remaining = (total_budget - total_spent) / days_remaining
                if daily_budget_remaining < 0:
                    insights.append(f"🚨 **Budget Alert**: You're over budget! Daily limit should have been ₹{(total_budget - total_spent) / days_remaining:,.0f}")
                elif daily_budget_remaining < daily_average:
                    insights.append(f"⚠️ **Budget Warning**: Daily spending (₹{daily_average:,.0f}) exceeds remaining daily budget (₹{daily_budget_remaining:,.0f})")

    if insights:
        for insight in insights:
            st.info(insight)
    else:
        st.success("✅ Add some expenses to see smart insights!")

    # Top 3 Highest Expenses
    st.subheader("🏆 Top 3 Highest Expenses")
    if not current_expenses.empty:
        top_expenses = current_expenses.nlargest(3, 'Amount')[['Date', 'Category', 'Amount', 'Description']]
        for idx, expense in top_expenses.iterrows():
            st.metric(
                f"#{idx+1}: {expense['Category']} - {expense['Description'] or 'No description'}",
                f"₹{expense['Amount']:,.0f}",
                f"{expense['Date'].strftime('%b %d')}"
            )
    else:
        st.info("No expenses this month yet.")

    # Expense Heatmap (Daily spending)
    st.subheader("🔥 Daily Spending Heatmap")
    if not current_expenses.empty:
        # Group by day of month
        daily_spending = current_expenses.groupby(current_expenses['Date'].dt.day)['Amount'].sum()

        # Create a simple bar chart for daily spending
        days = list(range(1, datetime.now().day + 1))
        daily_amounts = [daily_spending.get(day, 0) for day in days]

        # Create a color-coded bar chart
        colors = []
        max_spending = max(daily_amounts) if daily_amounts else 0

        for amount in daily_amounts:
            if amount == 0:
                colors.append('lightgray')
            elif amount >= max_spending * 0.8:
                colors.append('red')
            elif amount >= max_spending * 0.6:
                colors.append('orange')
            elif amount >= max_spending * 0.4:
                colors.append('yellow')
            else:
                colors.append('green')

        fig_heatmap = px.bar(
            x=days,
            y=daily_amounts,
            labels={'x': 'Day of Month', 'y': 'Amount Spent (₹)'},
            title=f"Daily Spending Heatmap - {datetime.now().strftime('%B %Y')}",
            color=colors,
            color_discrete_map={
                'red': 'red',
                'orange': 'orange',
                'yellow': 'yellow',
                'green': 'green',
                'lightgray': 'lightgray'
            }
        )
        fig_heatmap.update_layout(showlegend=False)
        st.plotly_chart(fig_heatmap, width="stretch")

        # Show spending days summary
        high_spend_days = [day for day, amount in zip(days, daily_amounts) if amount >= max_spending * 0.8 and amount > 0]
        if high_spend_days:
            st.info(f"🔥 **High spending days**: {', '.join(map(str, high_spend_days))} (₹{max_spending:,.0f}+ each)")
    else:
        st.info("No expenses this month to show heatmap.")

    # Budget progress bar
    if total_budget > 0:
        st.subheader("Overall Budget Progress")
        progress = min(total_spent / total_budget, 1.0)
        st.progress(progress)

        if total_spent > total_budget:
            st.error("⚠️ Overall budget exceeded!")
        elif total_spent > total_budget * 0.8:
            st.warning("⚠️ Approaching overall budget limit!")

    # Category Budget Status
    if category_budgets:
        st.subheader("📈 Category Budget Status")

        # Show alerts first
        alerts = []
        for category, status in budget_status.items():
            if status['budget'] > 0:
                if status['status'] == 'exceeded':
                    alerts.append(f"🚨 {category} budget exceeded by ₹{abs(status['remaining']):,.2f}")
                elif status['status'] == 'warning':
                    alerts.append(f"⚠️ {category} budget {status['percentage_used']:.1f}% used")

        if alerts:
            for alert in alerts:
                st.warning(alert)

        # Category budget cards
        cols = st.columns(3)
        for i, category in enumerate(CATEGORIES):
            if category in budget_status and budget_status[category]['budget'] > 0:
                with cols[i % 3]:
                    status = budget_status[category]
                    spent = status['spent']
                    budget = status['budget']
                    percentage = status['percentage_used']

                    # Color coding
                    if status['status'] == 'exceeded':
                        color = "🔴"
                    elif status['status'] == 'warning':
                        color = "🟡"
                    elif status['status'] == 'caution':
                        color = "🟠"
                    else:
                        color = "🟢"

                    st.metric(
                        f"{color} {category}",
                        f"₹{spent:,.0f} / ₹{budget:,.0f}",
                        f"{percentage:.1f}% used"
                    )

                    # Mini progress bar
                    mini_progress = min(percentage / 100, 1.0)
                    st.progress(mini_progress)

    # Recent expenses
    st.subheader("Recent Expenses")
    if not expenses_df.empty:
        recent = expenses_df.sort_values('Date', ascending=False).head(5)
        st.dataframe(recent, width="stretch")
    else:
        st.info("No expenses recorded yet.")

        # Category breakdown
    if not current_expenses.empty:
        st.subheader("This Month's Spending by Category")
        category_totals = current_expenses.groupby('Category')['Amount'].sum().reset_index()
        fig = px.pie(category_totals, values='Amount', names='Category', title="Spending Distribution")
        st.plotly_chart(fig, width="stretch")

    # Smart Suggestions
    if category_budgets and not current_expenses.empty:
        st.subheader("🤖 Smart Suggestions")

        suggestions = []

        # Analyze spending patterns
        for category, status in budget_status.items():
            if status['budget'] > 0 and status['spent'] > 0:
                if status['status'] == 'exceeded':
                    suggestions.append(f"🚨 **{category}**: Budget exceeded by ₹{abs(status['remaining']):,.0f}. Consider reducing spending next month.")
                elif status['percentage_used'] > 80:
                    suggestions.append(f"⚠️ **{category}**: {status['percentage_used']:.1f}% of budget used. Only ₹{status['remaining']:,.0f} remaining.")

        # Find highest spending category
        if not category_totals.empty:
            top_category = category_totals.loc[category_totals['Amount'].idxmax(), 'Category']
            top_amount = category_totals['Amount'].max()
            suggestions.append(f"📈 **{top_category}** is your highest spending category this month (₹{top_amount:,.0f}).")

        # Overall budget analysis
        if total_budget > 0:
            days_in_month = 30  # Approximate
            days_passed = datetime.now().day
            expected_daily_spend = total_spent / days_passed if days_passed > 0 else 0
            projected_monthly = expected_daily_spend * days_in_month

            if projected_monthly > total_budget:
                over_amount = projected_monthly - total_budget
                suggestions.append(f"🎯 Based on current spending, you're projected to exceed your budget by ₹{over_amount:,.0f} this month.")

        # Show suggestions
        if suggestions:
            for suggestion in suggestions:
                st.info(suggestion)
        else:
            st.success("✅ Your spending is well within budget limits. Great job!")

    # Download Monthly Report
    st.subheader("📥 Download Monthly Report")
    if not current_expenses.empty:
        # Create monthly report data
        report_data = {
            "Summary": {
                "Total Spent": total_spent,
                "Monthly Budget": total_budget,
                "Remaining Budget": total_budget - total_spent if total_budget > 0 else 0,
                "Budget Used %": (total_spent / total_budget * 100) if total_budget > 0 else 0,
                "Number of Transactions": len(current_expenses),
                "Daily Average": total_spent / datetime.now().day if datetime.now().day > 0 else 0
            },
            "Category Breakdown": current_expenses.groupby('Category')['Amount'].sum().to_dict(),
            "Top Expenses": current_expenses.nlargest(5, 'Amount')[['Date', 'Category', 'Amount', 'Description']].to_dict('records')
        }

        # Create CSV report
        csv_report = f"""Monthly Expense Report - {datetime.now().strftime('%B %Y')}

SUMMARY:
Total Spent: ₹{total_spent:,.2f}
Monthly Budget: ₹{total_budget:,.2f}
Remaining Budget: ₹{total_budget - total_spent:,.2f}
Budget Used: {((total_spent / total_budget * 100) if total_budget > 0 else 0):.1f}%
Transactions: {len(current_expenses)}
Daily Average: ₹{total_spent / datetime.now().day:,.2f}

CATEGORY BREAKDOWN:
"""

        for category, amount in report_data["Category Breakdown"].items():
            csv_report += f"{category}: ₹{amount:,.2f}\n"

        csv_report += "\nTOP 5 EXPENSES:\n"
        for i, expense in enumerate(report_data["Top Expenses"], 1):
            csv_report += f"{i}. {expense['Date'].strftime('%Y-%m-%d')} - {expense['Category']} - ₹{expense['Amount']:,.2f} - {expense['Description']}\n"

        csv_report += "\nALL EXPENSES:\n"
        csv_report += "Date,Category,Amount,Description\n"
        for _, expense in current_expenses.iterrows():
            csv_report += f"{expense['Date'].strftime('%Y-%m-%d')},{expense['Category']},{expense['Amount']:.2f},{expense['Description']}\n"

        st.download_button(
            label="📊 Download Monthly Report (CSV)",
            data=csv_report,
            file_name=f"monthly_report_{datetime.now().strftime('%Y_%m')}.csv",
            mime="text/csv",
            width="stretch"
        )
    else:
        st.info("No expenses this month to generate report.")

def show_add_expense(expenses_df):
    """Add new expense"""
    st.header("➕ Add Expense")

    col1, col2 = st.columns(2)

    with col1:
        date_input = st.date_input("Date", value=date.today())
        category = st.selectbox("Category", CATEGORIES)
        amount = st.number_input("Amount (₹)", min_value=0.0, step=0.01)

    with col2:
        description = st.text_input("Description")

    # Button in its own column
    col3, col4, col5 = st.columns([1, 2, 1])
    with col4:
        if st.button("Add Expense", type="primary", width="stretch"):
            if amount <= 0:
                st.session_state.message = "❌ Amount must be greater than 0"
                st.session_state.message_type = "error"
            else:
                # Format date as string
                date_str = date_input.strftime("%Y-%m-%d")

                new_expense = pd.DataFrame({
                    'Date': [date_str],
                    'Category': [category],
                    'Amount': [amount],
                    'Description': [description]
                })

                updated_df = pd.concat([expenses_df, new_expense], ignore_index=True)
                save_expenses(updated_df)
                st.session_state.message = "✅ Expense added successfully!"
                st.session_state.message_type = "success"
                st.balloons()
            st.rerun()

def show_view_expenses(expenses_df):
    """View and filter expenses"""
    st.header("📋 View Expenses")

    if expenses_df.empty:
        st.info("No expenses recorded yet.")
        return

    # Filters
    col1, col2, col3 = st.columns(3)

    with col1:
        category_filter = st.multiselect("Filter by Category", CATEGORIES, default=CATEGORIES)

    with col2:
        months = ["All"] + [f"{i:02d}" for i in range(1, 13)]
        month_filter = st.selectbox("Filter by Month", months)

    with col3:
        search_term = st.text_input("Search Description")

    # Apply filters
    filtered_df = expenses_df.copy()

    if category_filter:
        filtered_df = filtered_df[filtered_df['Category'].isin(category_filter)]

    if month_filter != "All":
        filtered_df = filtered_df[filtered_df['Date'].dt.month == int(month_filter)]

    if search_term:
        filtered_df = filtered_df[filtered_df['Description'].str.contains(search_term, case=False, na=False)]

    # Display results
    st.subheader(f"Expenses ({len(filtered_df)} found)")
    st.dataframe(filtered_df.sort_values('Date', ascending=False), width="stretch")

    # Summary
    if not filtered_df.empty:
        total = filtered_df['Amount'].sum()
        st.info(f"Total: ₹{total:,.2f}")

def show_edit_delete_expenses(expenses_df):
    """Edit or delete expenses"""
    st.header("✏️ Edit/Delete Expenses")

    if expenses_df.empty:
        st.info("No expenses to edit.")
        return

    # Reset index to ensure continuous indexing
    expenses_df = expenses_df.reset_index(drop=True)

    # Select expense to edit
    expenses_list = expenses_df.apply(
        lambda x: f"{x['Date'].strftime('%Y-%m-%d') if pd.notnull(x['Date']) else 'No Date'} - {x['Category']} - ₹{x['Amount']:.2f} - {x['Description']}",
        axis=1
    ).tolist()

    selected_expense = st.selectbox("Select expense to edit/delete", expenses_list)

    if selected_expense:
        # Find the selected expense
        index = expenses_list.index(selected_expense)
        expense = expenses_df.iloc[index]

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Edit Expense")
            with st.form("edit_form"):
                edit_date = st.date_input("Date", value=expense['Date'])
                edit_category = st.selectbox("Category", CATEGORIES, index=CATEGORIES.index(expense['Category']) if expense['Category'] in CATEGORIES else 0)
                edit_amount = st.number_input("Amount (₹)", value=float(expense['Amount']), min_value=0.0, step=0.01)
                edit_description = st.text_input("Description", value=expense['Description'])

                submitted = st.form_submit_button("Update Expense")
                if submitted:
                    expenses_df.at[index, 'Date'] = pd.to_datetime(edit_date)
                    expenses_df.at[index, 'Category'] = edit_category
                    expenses_df.at[index, 'Amount'] = edit_amount
                    expenses_df.at[index, 'Description'] = edit_description
                    save_expenses(expenses_df)
                    st.session_state.message = "✏️ Expense updated successfully!"
                    st.session_state.message_type = "success"
                    st.balloons()
                    st.rerun()

        with col2:
            st.subheader("Delete Expense")
            st.warning("⚠️ This action cannot be undone!")

            # Delete button in its own container
            delete_col1, delete_col2, delete_col3 = st.columns([1, 2, 1])
            with delete_col2:
                if st.button("Delete This Expense", type="primary", width="stretch"):
                    expenses_df = expenses_df.drop(index, errors='ignore')
                    save_expenses(expenses_df)
                    st.session_state.message = "🗑️ Expense deleted successfully!"
                    st.session_state.message_type = "success"
                    st.balloons()
                    st.rerun()

def show_budget_management():
    """Manage monthly budget"""
    st.header("💵 Smart Budget Management")

    # Load current data
    current_budget = load_budget()
    category_budgets = load_category_budgets()
    expenses_df = st.session_state.expenses_df
    budget_status = get_category_budget_status(expenses_df, category_budgets)

    # Overall Budget Section
    st.subheader("💰 Set Your Monthly Budget")

    col1, col2 = st.columns([2, 1])
    with col1:
        new_budget = st.number_input(
            "Total Monthly Budget (₹)",
            min_value=0.0,
            value=current_budget,
            step=100.0,
            help="This is your total spending limit for the month"
        )

    with col2:
        if st.button("💾 Save Budget", width="stretch"):
            save_budget(new_budget)
            st.session_state.message = f"💰 Monthly budget set to ₹{new_budget:,.0f}!"
            st.session_state.message_type = "success"
            st.rerun()

    if new_budget > 0:
        st.markdown("---")

        # Budget Allocation Method
        st.subheader("📊 Budget Allocation")

        allocation_method = st.radio(
            "Choose Allocation Method:",
            ["🎯 Auto Split (Recommended)", "✏️ Manual Allocation"],
            horizontal=True,
            help="Auto Split uses smart defaults, Manual lets you customize each category"
        )

        # Default percentages for auto-split
        DEFAULT_PERCENTAGES = {
            "Food": 25,
            "Travel": 15,
            "Shopping": 20,
            "Bills": 20,
            "Entertainment": 5,
            "Health": 10,
            "Education": 2,
            "Groceries": 2,
            "Others": 1
        }

        if allocation_method == "🎯 Auto Split (Recommended)":
            st.info("🤖 **Smart Auto-Split**: Budget automatically distributed based on typical spending patterns")

            # Show auto-split preview
            st.subheader("📋 Auto-Split Preview")

            auto_split_data = []
            for category in CATEGORIES:
                percentage = DEFAULT_PERCENTAGES.get(category, 5)
                amount = (percentage / 100) * new_budget
                auto_split_data.append({
                    "Category": category,
                    "Percentage": f"{percentage}%",
                    "Budget Amount": f"₹{amount:,.0f}"
                })

            auto_df = pd.DataFrame(auto_split_data)
            st.dataframe(auto_df, width="stretch", hide_index=True)

            # Apply auto-split button
            col1, col2, col3 = st.columns([1, 2, 1])
            with col2:
                if st.button("🚀 Apply Auto-Split", type="primary", width="stretch"):
                    auto_budgets = {}
                    for category in CATEGORIES:
                        percentage = DEFAULT_PERCENTAGES.get(category, 5)
                        amount = (percentage / 100) * new_budget
                        auto_budgets[category] = amount

                    save_category_budgets(auto_budgets)
                    st.session_state.message = "🎯 Auto-split budgets applied successfully!"
                    st.session_state.message_type = "success"
                    st.balloons()
                    st.rerun()

        else:  # Manual Allocation
            st.info("✏️ **Manual Allocation**: Set custom amounts for each category")

            # Manual allocation form
            with st.form("manual_budget_form"):
                st.subheader("🎛️ Set Category Budgets")

                cols = st.columns(2)
                manual_budgets = {}
                total_allocated = 0

                for i, category in enumerate(CATEGORIES):
                    with cols[i % 2]:
                        current_amount = category_budgets.get(category, 0.0)
                        amount = st.number_input(
                            f"{category} (₹)",
                            min_value=0.0,
                            value=current_amount,
                            step=50.0,
                            key=f"manual_{category}",
                            help=f"Current spending: ₹{budget_status.get(category, {}).get('spent', 0):,.0f}"
                        )
                        manual_budgets[category] = amount
                        total_allocated += amount

                # Budget Summary
                st.markdown("---")
                st.subheader("📈 Budget Summary")

                summary_cols = st.columns(3)
                with summary_cols[0]:
                    st.metric("Total Budget", f"₹{new_budget:,.0f}")
                with summary_cols[1]:
                    st.metric("Allocated", f"₹{total_allocated:,.0f}")
                with summary_cols[2]:
                    remaining = new_budget - total_allocated
                    if remaining > 0:
                        st.metric("Remaining", f"₹{remaining:,.0f}", delta=f"+{remaining:,.0f}")
                    elif remaining < 0:
                        st.metric("Over Budget", f"₹{abs(remaining):,.0f}", delta=f"{remaining:,.0f}")
                    else:
                        st.metric("Perfect Match", "₹0", delta="0")

                # Validation messages
                if total_allocated > new_budget:
                    st.error(f"🚨 **Over Budget**: You're allocating ₹{total_allocated - new_budget:,.0f} more than your total budget!")
                elif total_allocated < new_budget:
                    st.warning(f"⚠️ **Under Allocated**: ₹{new_budget - total_allocated:,.0f} budget remaining to allocate")
                else:
                    st.success("✅ **Perfect Allocation**: Budget fully allocated across all categories!")

                # Submit button
                submitted = st.form_submit_button(
                    "💾 Save Manual Budgets",
                    type="primary" if total_allocated == new_budget else "secondary",
                    width="stretch"
                )

                if submitted:
                    if total_allocated > new_budget:
                        st.error("Please reduce category budgets to fit within your total budget")
                    elif total_allocated == 0:
                        st.warning("Please allocate some budget to categories")
                    else:
                        save_category_budgets(manual_budgets)
                        if total_allocated < new_budget:
                            st.session_state.message = f"✅ Budgets saved! ₹{new_budget - total_allocated:,.0f} still available to allocate."
                        else:
                            st.session_state.message = "✅ Manual budgets saved successfully!"
                        st.session_state.message_type = "success"
                        st.rerun()

        # Current Budget Status (only show if budgets are set)
        if category_budgets:
            st.markdown("---")
            st.subheader("📊 Current Budget Performance")

            # Status overview
            status_summary = {
                "normal": 0,
                "caution": 0,
                "warning": 0,
                "exceeded": 0
            }

            for category, status in budget_status.items():
                if status['budget'] > 0:
                    status_summary[status['status']] += 1

            # Status cards
            status_cols = st.columns(4)
            with status_cols[0]:
                st.metric("🟢 Normal", status_summary["normal"])
            with status_cols[1]:
                st.metric("🟠 Caution", status_summary["caution"])
            with status_cols[2]:
                st.metric("🟡 Warning", status_summary["warning"])
            with status_cols[3]:
                st.metric("🔴 Exceeded", status_summary["exceeded"])

            # Detailed category status table
            st.subheader("Category Details")

            status_data = []
            for category in CATEGORIES:
                if category in budget_status and budget_status[category]['budget'] > 0:
                    status = budget_status[category]
                    spent = status['spent']
                    budget = status['budget']
                    percentage = status['percentage_used']

                    # Status icon and text
                    if status['status'] == 'exceeded':
                        status_icon = "🚨"
                        status_text = "Exceeded"
                    elif status['status'] == 'warning':
                        status_icon = "⚠️"
                        status_text = "Warning"
                    elif status['status'] == 'caution':
                        status_icon = "🟠"
                        status_text = "Caution"
                    else:
                        status_icon = "🟢"
                        status_text = "Normal"

                    status_data.append({
                        "Category": f"{status_icon} {category}",
                        "Budget": f"₹{budget:,.0f}",
                        "Spent": f"₹{spent:,.0f}",
                        "Remaining": f"₹{status['remaining']:,.0f}",
                        "Used": f"{percentage:.1f}%",
                        "Status": status_text
                    })

            if status_data:
                status_df = pd.DataFrame(status_data)
                st.dataframe(status_df, width="stretch", hide_index=True)

                # Quick actions
                st.markdown("---")
                st.subheader("⚡ Quick Actions")

                action_cols = st.columns(3)
                with action_cols[0]:
                    if st.button("🔄 Reset All Budgets", width="stretch"):
                        empty_budgets = {cat: 0.0 for cat in CATEGORIES}
                        save_category_budgets(empty_budgets)
                        st.session_state.message = "🔄 All category budgets reset!"
                        st.session_state.message_type = "info"
                        st.rerun()

                with action_cols[1]:
                    if st.button("🎯 Reapply Auto-Split", width="stretch"):
                        auto_budgets = {}
                        for category in CATEGORIES:
                            percentage = DEFAULT_PERCENTAGES.get(category, 5)
                            amount = (percentage / 100) * new_budget
                            auto_budgets[category] = amount
                        save_category_budgets(auto_budgets)
                        st.session_state.message = "🎯 Auto-split reapplied!"
                        st.session_state.message_type = "success"
                        st.rerun()

                with action_cols[2]:
                    if st.button("📊 Export Budget Report", width="stretch"):
                        # Create budget report
                        report_data = []
                        total_budget_sum = sum(status['budget'] for status in budget_status.values())
                        total_spent_sum = sum(status['spent'] for status in budget_status.values())

                        for category, status in budget_status.items():
                            if status['budget'] > 0:
                                report_data.append({
                                    "Category": category,
                                    "Budget": status['budget'],
                                    "Spent": status['spent'],
                                    "Remaining": status['remaining'],
                                    "Used %": status['percentage_used']
                                })

                        report_df = pd.DataFrame(report_data)
                        csv_report = report_df.to_csv(index=False)

                        st.download_button(
                            label="📥 Download CSV Report",
                            data=csv_report,
                            file_name=f"budget_report_{datetime.now().strftime('%Y%m%d')}.csv",
                            mime="text/csv"
                        )
                        st.session_state.message = "📊 Budget report ready for download!"
                        st.session_state.message_type = "success"
                        st.rerun()

    else:
        st.info("💡 **Getting Started**: Set your total monthly budget above to enable category budgeting!")

def show_analytics(expenses_df):
    """Show analytics and charts"""
    st.header("📈 Analytics")

    if expenses_df.empty:
        st.info("No data available for analytics.")
        return

    # Time period selector
    time_period = st.selectbox("Time Period", ["All Time", "This Year", "This Month", "Last 3 Months"])

    # Filter data based on time period
    filtered_df = expenses_df.copy()
    now = datetime.now()

    if time_period == "This Year":
        filtered_df = filtered_df[filtered_df['Date'].dt.year == now.year]
    elif time_period == "This Month":
        filtered_df = filtered_df[(filtered_df['Date'].dt.month == now.month) & (filtered_df['Date'].dt.year == now.year)]
    elif time_period == "Last 3 Months":
        three_months_ago = now.replace(month=now.month-3 if now.month > 3 else now.month+9,
                                      year=now.year if now.month > 3 else now.year-1)
        filtered_df = filtered_df[filtered_df['Date'] >= three_months_ago]

    if filtered_df.empty:
        st.info("No data for selected period.")
        return

    # Category spending pie chart
    st.subheader("Spending by Category")
    category_totals = filtered_df.groupby('Category')['Amount'].sum().reset_index()
    fig_pie = px.pie(category_totals, values='Amount', names='Category',
                     title=f"Category Distribution ({time_period})")
    st.plotly_chart(fig_pie, width="stretch")

    # Category comparison bar chart
    st.subheader("Category Comparison")
    fig_bar = px.bar(category_totals.sort_values('Amount', ascending=False),
                     x='Category', y='Amount', title=f"Category Spending ({time_period})")
    st.plotly_chart(fig_bar, width="stretch")

    # Monthly spending trend
    st.subheader("Monthly Spending Trend")
    monthly_data = filtered_df.copy()
    monthly_data['Month'] = monthly_data['Date'].dt.to_period('M').astype(str)
    monthly_totals = monthly_data.groupby('Month')['Amount'].sum().reset_index()

    fig_line = px.line(monthly_totals, x='Month', y='Amount',
                       title=f"Monthly Spending Trend ({time_period})")
    st.plotly_chart(fig_line, width="stretch")

    # Summary statistics
    st.subheader("Summary Statistics")
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total Spent", f"₹{filtered_df['Amount'].sum():,.2f}")

    with col2:
        st.metric("Average per Expense", f"₹{filtered_df['Amount'].mean():,.2f}")

    with col3:
        st.metric("Number of Expenses", len(filtered_df))

    with col4:
        st.metric("Top Category", category_totals.loc[category_totals['Amount'].idxmax(), 'Category'])

    # Budget vs Spending Analysis
    st.subheader("💰 Budget vs Spending Analysis")
    total_budget = load_budget()
    category_budgets = load_category_budgets()

    if total_budget > 0 or category_budgets:
        analysis_cols = st.columns(2)

        with analysis_cols[0]:
            st.subheader("Overall Budget")
            total_spent = filtered_df['Amount'].sum()
            budget_remaining = total_budget - total_spent
            budget_used_pct = (total_spent / total_budget * 100) if total_budget > 0 else 0

            st.metric("Budget Used", f"{budget_used_pct:.1f}%")
            st.metric("Budget Remaining", f"₹{budget_remaining:,.2f}")

            if total_budget > 0:
                st.progress(min(budget_used_pct / 100, 1.0))

        with analysis_cols[1]:
            st.subheader("Category Performance")

            # Get category budget status for filtered period
            period_category_spending = filtered_df.groupby('Category')['Amount'].sum().to_dict()

            over_budget = []
            under_budget = []
            on_track = []

            for category, spent in period_category_spending.items():
                budget = category_budgets.get(category, 0)
                if budget > 0:
                    pct_used = (spent / budget) * 100
                    if pct_used > 100:
                        over_budget.append(f"{category}: {pct_used:.1f}%")
                    elif pct_used > 80:
                        on_track.append(f"{category}: {pct_used:.1f}%")
                    else:
                        under_budget.append(f"{category}: {pct_used:.1f}%")

            if over_budget:
                st.error("🚨 Over Budget:")
                for item in over_budget:
                    st.write(f"• {item}")

            if on_track:
                st.warning("⚠️ Close to Budget:")
                for item in on_track:
                    st.write(f"• {item}")

            if under_budget:
                st.success("✅ Under Budget:")
                for item in under_budget:
                    st.write(f"• {item}")

    # Budget Trend Chart
    if total_budget > 0:
        st.subheader("Budget Trend Analysis")

        # Get monthly spending data
        monthly_spending = filtered_df.copy()
        monthly_spending['Month'] = monthly_spending['Date'].dt.to_period('M').astype(str)
        monthly_totals = monthly_spending.groupby('Month')['Amount'].sum().reset_index()

        # Create budget line
        if not monthly_totals.empty:
            monthly_totals['Budget'] = total_budget

            fig_budget = px.line(monthly_totals, x='Month', y=['Amount', 'Budget'],
                               title="Monthly Spending vs Budget",
                               labels={'Amount': 'Spent', 'Budget': 'Budget'})
            fig_budget.update_traces(mode='lines+markers')
            st.plotly_chart(fig_budget, width="stretch")

def show_savings_goals():
    """Manage savings goals"""
    st.header("🎯 Savings Goals")

    savings_df = load_savings_goals()

    # Add new goal
    st.subheader("Add New Savings Goal")
    with st.form("add_goal_form"):
        goal_name = st.text_input("Goal Name")
        target_amount = st.number_input("Target Amount (₹)", min_value=0.0, step=100.0)
        saved_amount = st.number_input("Already Saved (₹)", min_value=0.0, step=100.0)

        submitted = st.form_submit_button("Add Goal")
        if submitted:
            if goal_name and target_amount > 0:
                new_goal = pd.DataFrame({
                    'Goal': [goal_name],
                    'Target_Amount': [target_amount],
                    'Saved_Amount': [saved_amount]
                })
                if savings_df.empty:
                    updated_savings = new_goal
                else:
                    updated_savings = pd.concat([savings_df, new_goal], ignore_index=True)
                save_savings_goals(updated_savings)
                st.session_state.message = f"🎯 Savings goal '{goal_name}' added successfully!"
                st.session_state.message_type = "success"
                st.balloons()
                st.rerun()
            else:
                st.session_state.message = "❌ Please enter goal name and target amount."
                st.session_state.message_type = "error"
                st.rerun()

    # Display existing goals
    if not savings_df.empty:
        st.subheader("Your Savings Goals")

        for idx, goal in savings_df.iterrows():
            with st.expander(f"🎯 {goal['Goal']}"):
                col1, col2, col3 = st.columns(3)

                with col1:
                    st.metric("Target", f"₹{goal['Target_Amount']:,.2f}")

                with col2:
                    st.metric("Saved", f"₹{goal['Saved_Amount']:,.2f}")

                with col3:
                    remaining = goal['Target_Amount'] - goal['Saved_Amount']
                    progress = min(goal['Saved_Amount'] / goal['Target_Amount'], 1.0) if goal['Target_Amount'] > 0 else 0
                    st.metric("Remaining", f"₹{remaining:,.2f}")

                # Progress bar
                st.progress(progress)

                # Update saved amount
                new_saved = st.number_input(f"Update saved amount for {goal['Goal']}",
                                          value=float(goal['Saved_Amount']),
                                          min_value=0.0, step=10.0, key=f"update_{idx}")

                # Buttons in separate columns
                btn_col1, btn_col2, btn_col3 = st.columns(3)
                with btn_col1:
                    if st.button(f"Update {goal['Goal']}", key=f"btn_update_{idx}", width="stretch"):
                        savings_df.at[idx, 'Saved_Amount'] = new_saved
                        save_savings_goals(savings_df)
                        st.session_state.message = f"💸 {goal['Goal']} updated successfully!"
                        st.session_state.message_type = "success"
                        st.balloons()
                        st.rerun()

                with btn_col2:
                    if st.button(f"Delete {goal['Goal']}", key=f"btn_delete_{idx}", width="stretch"):
                        savings_df = savings_df.drop(idx)
                        save_savings_goals(savings_df)
                        st.session_state.message = f"🎯 Goal '{goal['Goal']}' deleted successfully!"
                        st.session_state.message_type = "success"
                        st.balloons()
                        st.rerun()

                with btn_col3:
                    st.empty()  # Empty column for spacing
    else:
        st.info("No savings goals set yet.")

def show_settings():
    """Settings page"""
    st.header("⚙️ Settings")

    st.subheader("Data Management")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.subheader("Export Data")
        if st.button("Export Data", width="stretch"):
            csv_data = st.session_state.expenses_df.to_csv(index=False)
            st.download_button(
                label="📥 Download Expenses CSV",
                data=csv_data,
                file_name="expenses.csv",
                mime="text/csv"
            )
            st.session_state.message = "📊 Data export ready! Click the download button above."
            st.session_state.message_type = "success"
            st.rerun()

    with col2:
        st.subheader("Backup Data")
        if st.button("Create Backup", width="stretch"):
            import shutil
            from datetime import datetime

            # Create backup directory if it doesn't exist
            backup_dir = "backups"
            if not os.path.exists(backup_dir):
                os.makedirs(backup_dir)

            # Create backup filename with timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_file = f"{backup_dir}/expenses_backup_{timestamp}.csv"

            # Copy the expenses file
            shutil.copy2(EXPENSES_FILE, backup_file)

            # Also backup budget and category budgets
            if os.path.exists(BUDGET_FILE):
                shutil.copy2(BUDGET_FILE, f"{backup_dir}/budget_backup_{timestamp}.txt")
            if os.path.exists(CATEGORY_BUDGET_FILE):
                shutil.copy2(CATEGORY_BUDGET_FILE, f"{backup_dir}/category_budget_backup_{timestamp}.txt")
            if os.path.exists(SAVINGS_FILE):
                shutil.copy2(SAVINGS_FILE, f"{backup_dir}/savings_backup_{timestamp}.csv")

            st.session_state.message = f"✅ Backup created successfully in '{backup_dir}' folder!"
            st.session_state.message_type = "success"
            st.rerun()

    with col3:
        st.subheader("Clear All Data")
        st.warning("⚠️ This will delete all expenses and budget data. This action cannot be undone!")

        # Initialize confirmation state
        if 'confirm_delete' not in st.session_state:
            st.session_state.confirm_delete = False

        if not st.session_state.confirm_delete:
            if st.button("Clear All Data", type="primary", width="stretch"):
                st.session_state.confirm_delete = True
                st.rerun()
        else:
            st.error("🔴 Are you sure? This will permanently delete all data!")
            confirm_col1, confirm_col2 = st.columns(2)
            with confirm_col1:
                if st.button("Yes, Delete Everything", type="primary", width="stretch"):
                    # Clear expenses
                    empty_df = pd.DataFrame(columns=['Date', 'Category', 'Amount', 'Description'])
                    save_expenses(empty_df)

                    # Clear budget
                    if os.path.exists(BUDGET_FILE):
                        os.remove(BUDGET_FILE)

                    # Clear savings
                    if os.path.exists(SAVINGS_FILE):
                        os.remove(SAVINGS_FILE)

                    st.session_state.confirm_delete = False
                    st.session_state.message = "🗑️ All data cleared successfully!"
                    st.session_state.message_type = "success"
                    st.balloons()
                    st.rerun()

            with confirm_col2:
                if st.button("Cancel", width="stretch"):
                    st.session_state.confirm_delete = False
                    st.session_state.message = "Operation cancelled."
                    st.session_state.message_type = "info"
                    st.rerun()

if __name__ == "__main__":
    main()
