import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from finance_analyzer import FinanceAnalyzer
from datetime import date

st.set_page_config(page_title="💰 Finance Dashboard", layout="wide")

@st.cache_data
def load_analyzer():
    return FinanceAnalyzer()

analyzer = load_analyzer()

st.title("🏦 Personal Finance Dashboard")
st.markdown("---")

# === METRICS ===
col1, col2, col3, col4 = st.columns(4)
summary = analyzer.monthly_summary()

col1.metric("💵 Income", f"${summary['income']:,.0f}")
col2.metric("💸 Expenses", f"${summary['expenses']:,.0f}")
col3.metric("💰 Net Cashflow", f"${summary['net']:,.0f}")
col4.metric("📊 Savings Rate", f"{summary['savings_rate']:.1f}%")

# === SIDEBAR ACTIONS ===
st.sidebar.header("⚡ Quick Actions")
if st.sidebar.button("➕ Add Sample Data", use_container_width=True):
    analyzer.add_transaction(date="2024-01-01", description="Salary", 
                           amount=5000, category="salary", type="income")
    analyzer.add_transaction(date="2024-01-02", description="Rent", 
                           amount=1200, category="rent", type="expense")
    analyzer.add_transaction(date="2024-01-03", description="Groceries", 
                           amount=350, category="groceries", type="expense")
    st.sidebar.success("✅ Sample data added!")
    st.cache_data.clear()
    st.rerun()

# === CHARTS ===
col1, col2 = st.columns(2)

with col1:
    df = analyzer.get_df()
    if not df.empty:
        # FIX: Convert Period to string
        df['month_year'] = df['date'].dt.strftime('%Y-%m')
        monthly = df.groupby(['month_year', 'type'])['amount'].sum().reset_index()
        
        fig = px.line(monthly, x='month_year', y='amount', color='type',
                     title="💹 Monthly Income vs Expenses")
        fig.update_layout(xaxis_title="Month", yaxis_title="Amount ($)")
        st.plotly_chart(fig, use_container_width=True)

with col2:
    expenses = df[df['type'] == 'expense'].copy()
    if not expenses.empty:
        cat_summary = expenses.groupby('category')['amount'].sum().reset_index()
        fig = px.pie(cat_summary, values='amount', names='category',
                    title="🍕 Expense Breakdown")
        st.plotly_chart(fig, use_container_width=True)

# === ADD TRANSACTION FORM ===
st.markdown("---")
st.header("📝 Add New Transaction")

with st.form("transaction_form", clear_on_submit=True):
    col1, col2, col3 = st.columns(3)
    with col1:
        trans_date = st.date_input("📅 Date", value=date.today())
    with col2:
        description = st.text_input("📝 Description", "Coffee")
    with col3:
        amount = st.number_input("💰 Amount", min_value=0.01, value=5.00, format="%.2f")
    
    col1, col2 = st.columns(2)
    with col1:
        category = st.selectbox("🏷️ Category", 
            ['salary', 'rent', 'groceries', 'dining', 'entertainment', 
             'utilities', 'transportation', 'shopping', 'freelance'])
    with col2:
        trans_type = st.radio("📊 Type", ['expense', 'income'])
    
    submitted = st.form_submit_button("➕ Add Transaction", use_container_width=True)
    if submitted:
        analyzer.add_transaction(
            date=str(trans_date),
            description=description,
            amount=amount,
            category=category,
            type=trans_type
        )
        st.success(f"✅ Added ${amount} {trans_type}!")
        st.cache_data.clear()
        st.rerun()

# === DATA TABLE ===
st.markdown("---")
st.subheader("📋 Recent Transactions")
df_display = analyzer.get_df()[['date', 'description', 'category', 'amount', 'type']].tail(10)
st.dataframe(df_display, use_container_width=True, hide_index=True)

# === FOOTER ===
st.markdown("---")
col1, col2, col3 = st.columns(3)
with col1:
    st.info(f"💾 **{len(analyzer.transactions)}** total transactions")
with col2:
    if st.button("📤 Download CSV"):
        analyzer.export_csv("my-finances.csv")
        st.success("✅ Saved to `finance_data/my-finances.csv`")
with col3:
    st.info("👆 **Add data above → watch charts update live!**")