import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# --- PAGE CONFIGURATION ---
st.set_page_config(page_title="Ganesh Puja 2026 Tracker", layout="wide")
st.title("🕉️ Ganesh Puja Budget & Expense Tracker")

# --- ADMIN PASSWORD SETUP ---
ADMIN_PASSWORD = "Pikon@123"

# Sidebar Authentication
st.sidebar.header("🔐 Admin Controls")
input_password = st.sidebar.text_input("Enter Admin Password to Edit", type="password")

is_admin = False
if input_password:
    if input_password == ADMIN_PASSWORD:
        is_admin = True
        st.sidebar.success("✅ Admin Access Granted!")
    else:
        st.sidebar.error("❌ Incorrect Password")

if not is_admin:
    st.sidebar.info("👁️ Viewing in Read-Only mode. Only the organizer with the password can log expenses.")

# --- INITIALIZE DATA (Session State) ---
if 'contributors' not in st.session_state:
    st.session_state.contributors = pd.DataFrame({
        'Name': ['Sayantan', 'Avijit', 'Souvik', 'Soumen', 'Subhragshu', 'Ayan', 'Gaurav Kar'],
        'Committed (₹)': [10000, 10000, 10000, 10000, 5000, 5000, 5000],
        'Paid (₹)': [0, 2000, 0, 6000, 0, 0, 0]
    })

if 'expenses' not in st.session_state:
    st.session_state.expenses = pd.DataFrame({
        'Category': ['Idol', 'Pandal', 'Light', 'Puja & Purohit', 'Food', 'Miscellaneous'],
        'Estimated (₹)': [10000, 15000, 10000, 7000, 12000, 4000],
        'Spent (₹)': [4000, 2000, 2000, 0, 0, 0]
    })

# --- METRICS DASHBOARD ---
st.header("📊 Overview")
col1, col2, col3 = st.columns(3)

total_committed = st.session_state.contributors['Committed (₹)'].sum()
total_collected = st.session_state.contributors['Paid (₹)'].sum()
total_estimated = st.session_state.expenses['Estimated (₹)'].sum()
total_spent = st.session_state.expenses['Spent (₹)'].sum()

col1.metric("Total Estimated Budget", f"₹{total_committed:,}")
col2.metric("Total Spent", f"₹{total_spent:,}")
remaining_budget = total_committed - total_spent
col3.metric("Remaining Budget", f"₹{remaining_budget:,}")



st.divider()

# --- MAIN LAYOUT ---
left_col, right_col = st.columns(2)

with left_col:
    st.subheader("👥 Contributors")
    st.dataframe(st.session_state.contributors, hide_index=True, use_container_width=True)
    
    # EDIT FORM: Visible only if password is correct
    if is_admin:
        with st.expander("➕ Update Payment (Admin Only)", expanded=True):
            name_to_update = st.selectbox("Select Contributor", st.session_state.contributors['Name'])
            amount_paid = st.number_input("Additional Amount Paid (₹)", min_value=0, step=500)
            if st.button("Update Payment"):
                idx = st.session_state.contributors.index[st.session_state.contributors['Name'] == name_to_update].tolist()[0]
                st.session_state.contributors.at[idx, 'Paid (₹)'] += amount_paid
                st.success(f"Added ₹{amount_paid} to {name_to_update}'s contribution!")
                st.rerun()
        
        with st.expander("➖ Deduct Payment (Correct Mistakes)", expanded=False):
            name_to_deduct = st.selectbox("Select Contributor to Deduct", st.session_state.contributors['Name'], key="deduct_name")
            amount_to_deduct = st.number_input("Amount to Deduct (₹)", min_value=0, step=500, key="deduct_amount")
            if st.button("Deduct Payment", key="deduct_btn"):
                idx = st.session_state.contributors.index[st.session_state.contributors['Name'] == name_to_deduct].tolist()[0]
                current_amount = st.session_state.contributors.at[idx, 'Paid (₹)']
                if amount_to_deduct <= current_amount:
                    st.session_state.contributors.at[idx, 'Paid (₹)'] -= amount_to_deduct
                    st.success(f"Deducted ₹{amount_to_deduct} from {name_to_deduct}'s contribution!")
                    st.rerun()
                else:
                    st.error(f"❌ Cannot deduct ₹{amount_to_deduct}. Current amount is only ₹{current_amount}")

with right_col:
    st.subheader("💸 Expenses")
    st.dataframe(st.session_state.expenses, hide_index=True, use_container_width=True)
    
    # EDIT FORM: Visible only if password is correct
    if is_admin:
        with st.expander("➕ Log New Expense (Admin Only)", expanded=True):
            cat_to_update = st.selectbox("Select Category", st.session_state.expenses['Category'])
            amount_spent = st.number_input("Amount Spent (₹)", min_value=0, step=500)
            paid_by = st.selectbox("Paid By (Who made the payment?)", st.session_state.contributors['Name'])
            
            if st.button("Log Expense"):
                idx_exp = st.session_state.expenses.index[st.session_state.expenses['Category'] == cat_to_update].tolist()[0]
                st.session_state.expenses.at[idx_exp, 'Spent (₹)'] += amount_spent
                
                idx_cont = st.session_state.contributors.index[st.session_state.contributors['Name'] == paid_by].tolist()[0]
                st.session_state.contributors.at[idx_cont, 'Paid (₹)'] += amount_spent
                
                st.success(f"Logged ₹{amount_spent} for {cat_to_update} (Paid by {paid_by})")
                st.rerun()
        
        with st.expander("➖ Deduct Expense (Correct Mistakes)", expanded=False):
            cat_to_deduct = st.selectbox("Select Category to Deduct", st.session_state.expenses['Category'], key="deduct_cat")
            amount_to_deduct_exp = st.number_input("Amount to Deduct (₹)", min_value=0, step=500, key="deduct_exp_amount")
            paid_by_deduct = st.selectbox("Who paid this amount? (To deduct from their payment)", st.session_state.contributors['Name'], key="deduct_paid_by")
            
            if st.button("Deduct Expense", key="deduct_exp_btn"):
                idx_exp = st.session_state.expenses.index[st.session_state.expenses['Category'] == cat_to_deduct].tolist()[0]
                current_exp = st.session_state.expenses.at[idx_exp, 'Spent (₹)']
                
                if amount_to_deduct_exp <= current_exp:
                    st.session_state.expenses.at[idx_exp, 'Spent (₹)'] -= amount_to_deduct_exp
                    
                    idx_cont = st.session_state.contributors.index[st.session_state.contributors['Name'] == paid_by_deduct].tolist()[0]
                    st.session_state.contributors.at[idx_cont, 'Paid (₹)'] -= amount_to_deduct_exp
                    
                    st.success(f"Deducted ₹{amount_to_deduct_exp} from {cat_to_deduct}!")
                    st.rerun()
                else:
                    st.error(f"❌ Cannot deduct ₹{amount_to_deduct_exp}. Current amount is only ₹{current_exp}")

st.divider()

# --- VISUALIZATIONS ---
st.header("📈 Visualizations")
viz_col1, viz_col2 = st.columns(2)

with viz_col1:
    st.subheader("Budget vs Actual Expenses")
    fig_exp = go.Figure(data=[
        go.Bar(name='Estimated', x=st.session_state.expenses['Category'], y=st.session_state.expenses['Estimated (₹)']),
        go.Bar(name='Spent', x=st.session_state.expenses['Category'], y=st.session_state.expenses['Spent (₹)'])
    ])
    fig_exp.update_layout(barmode='group')
    st.plotly_chart(fig_exp, use_container_width=True)

with viz_col2:
    st.subheader("Fund Collection Status")
    remaining_to_collect = max(0, total_committed - total_collected)
    
    fig_col = px.pie(
        values=[total_collected, remaining_to_collect], 
        names=['Collected', 'Pending'],
        hole=0.4,
        color_discrete_sequence=['#2ecc71', '#e74c3c']
    )
    st.plotly_chart(fig_col, use_container_width=True)

st.subheader("Individual Contribution Breakdown")
fig_cont = go.Figure(data=[
    go.Bar(name='Committed', x=st.session_state.contributors['Name'], y=st.session_state.contributors['Committed (₹)']),
    go.Bar(name='Paid', x=st.session_state.contributors['Name'], y=st.session_state.contributors['Paid (₹)'])
])
fig_cont.update_layout(barmode='group')
st.plotly_chart(fig_cont, use_container_width=True)
