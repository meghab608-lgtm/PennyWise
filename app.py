
import streamlit as st
import pandas as pd
import plotly.express as px
import sqlite3

from datetime import date
from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

from database import (
    init_db,
    register_user,
    login_user,
    add_transaction,
    get_transactions,
    delete_transaction,
    set_monthly_budget,
    get_monthly_budget,
    add_savings_goal,
    get_savings_goals,
    update_savings_goal,
    delete_savings_goal,
    add_recurring_transaction,
    get_recurring_transactions,
    set_recurring_transaction_status,
    delete_recurring_transaction,
)

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="PennyWise | Personal Finance",
    page_icon="💸",
    layout="wide",
    initial_sidebar_state="expanded",
)

init_db()

# ==========================================
# CUSTOM STYLING
# ==========================================

st.markdown("""
<style>
.stApp {
    background-color: #0B1120 !important;
    color: #F8FAFC !important;
}

h1, h2, h3, h4 {
    color: #F8FAFC !important;
}

.stApp p,
.stApp label,
.stApp [data-testid="stMarkdownContainer"] {
    color: #F8FAFC !important;
}

/* LOGIN AND SIGNUP */

[data-testid="stTabs"] {
    background-color: transparent !important;
}

[data-testid="stTabs"] button,
[data-testid="stTabs"] button p {
    color: #FFFFFF !important;
}

[data-testid="stForm"] {
    background-color: #111C2D !important;
    border: 1px solid #263B50 !important;
    border-radius: 14px !important;
    padding: 24px !important;
}

[data-testid="stForm"] label,
[data-testid="stForm"] label p,
[data-testid="stForm"] [data-testid="stWidgetLabel"],
[data-testid="stForm"] [data-testid="stWidgetLabel"] p {
    color: #FFFFFF !important;
}

[data-testid="stForm"] [data-baseweb="input"],
[data-testid="stForm"] [data-baseweb="textarea"] {
    background-color: #FFFFFF !important;
    border: 1px solid #CBD5E1 !important;
    border-radius: 7px !important;
}

[data-testid="stForm"] [data-baseweb="input"] > div,
[data-testid="stForm"] [data-baseweb="textarea"] > div {
    background-color: #FFFFFF !important;
}

[data-testid="stForm"] input,
[data-testid="stForm"] textarea {
    background-color: #FFFFFF !important;
    color: #1E293B !important;
    -webkit-text-fill-color: #1E293B !important;
    caret-color: #1E293B !important;
    opacity: 1 !important;
}

[data-testid="stForm"] input::placeholder,
[data-testid="stForm"] textarea::placeholder {
    color: #64748B !important;
    -webkit-text-fill-color: #64748B !important;
    opacity: 1 !important;
}

[data-testid="stForm"] [data-baseweb="input"] button {
    background-color: #FFFFFF !important;
    color: #1E293B !important;
}

[data-testid="stFormSubmitButton"],
[data-testid="stFormSubmitButton"] button,
[data-testid="stForm"] button[kind="secondaryFormSubmit"],
[data-testid="stForm"] button[kind="primary"],
[data-testid="stForm"] button[kind="secondary"] {
    background: #059669 !important;
    background-color: #059669 !important;
    color: #FFFFFF !important;
    border: 1px solid #059669 !important;
    border-radius: 8px !important;
    min-height: 42px !important;
    opacity: 1 !important;
    visibility: visible !important;
}

[data-testid="stFormSubmitButton"] *,
[data-testid="stForm"] button[kind="secondaryFormSubmit"] *,
[data-testid="stForm"] button[kind="primary"] *,
[data-testid="stForm"] button[kind="secondary"] * {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    visibility: visible !important;
    opacity: 1 !important;
}

/* SIDEBAR */

[data-testid="stSidebar"] {
    background-color: #111827 !important;
    border-right: 1px solid #263244;
}

[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] strong,
[data-testid="stSidebar"] small,
[data-testid="stSidebar"] div[data-testid="stMarkdownContainer"] {
    color: #FFFFFF !important;
}

[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p,
[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {
    color: #FFFFFF !important;
}

[data-testid="stSidebar"] [role="radiogroup"] label {
    color: #FFFFFF !important;
    background-color: transparent;
    border-radius: 8px;
    padding: 8px;
}

[data-testid="stSidebar"] [role="radiogroup"] label p,
[data-testid="stSidebar"] [role="radiogroup"] label span {
    color: #FFFFFF !important;
}

[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
    background-color: #059669 !important;
    color: #FFFFFF !important;
}

[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) * {
    color: #FFFFFF !important;
}

[data-testid="stSidebar"] button {
    background-color: #059669 !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 8px;
}

[data-testid="stSidebar"] button p,
[data-testid="stSidebar"] button span {
    color: #FFFFFF !important;
}

/* METRICS */

[data-testid="stMetric"] {
    background: linear-gradient(135deg, #172338, #111C2D);
    padding: 20px;
    border: 1px solid #263B50;
    border-radius: 14px;
}

[data-testid="stMetricValue"] {
    color: #10B981 !important;
}

[data-testid="stMetricLabel"] {
    color: #CBD5E1 !important;
}

/* HERO */

.hero {
    background: linear-gradient(120deg, #14243A, #123B37);
    padding: 28px;
    border-radius: 18px;
    border: 1px solid #285B53;
    margin-bottom: 24px;
}

.hero h1 {
    margin-bottom: 5px;
    color: #FFFFFF !important;
}

.hero p {
    color: #CBD5E1 !important;
    margin-bottom: 0;
}

/* SECTION CARDS */

.section-card {
    background: #111C2D;
    border: 1px solid #263B50;
    padding: 20px;
    border-radius: 14px;
    margin-bottom: 15px;
}

/* BUTTONS */

div.stButton > button[kind="primary"] {
    background-color: #059669 !important;
    border: none !important;
    color: #FFFFFF !important;
}

/* PROGRESS */

.stProgress > div > div > div > div {
    background-color: #10B981;
}

/* CHART TEXT */

.js-plotly-plot .plotly text {
    fill: #FFFFFF !important;
}

/* FOOTER */

footer {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def money(value):
    return f"₹{float(value):,.2f}"


def safe_number(value):
    try:
        return float(value)
    except (ValueError, TypeError):
        return 0.0


def current_month_key():
    return date.today().strftime("%Y-%m")


def month_transactions(df, month_key):
    if df.empty:
        return df.copy()

    dates = pd.to_datetime(
        df["transaction_date"],
        errors="coerce"
    )

    return df.loc[
        dates.dt.strftime("%Y-%m") == month_key
    ].copy()


def financial_totals(df):
    if df.empty:
        return 0.0, 0.0, 0.0

    types = df["type"].astype(str).str.strip().str.casefold()

    income = safe_number(
        df.loc[types == "income", "amount"].sum()
    )

    expenses = safe_number(
        df.loc[types == "expense", "amount"].sum()
    )

    return income, expenses, income - expenses


def budget_alert_status(spent, budget):
    if budget <= 0:
        return "no_budget", 0.0

    progress = spent / budget

    if progress >= 1:
        return "exceeded", progress
    elif progress >= 0.8:
        return "warning", progress
    else:
        return "safe", progress


def forecast_monthly_expenses(df, months_to_use=6):
    if df.empty:
        return None, pd.DataFrame()

    expenses_df = df[
        df["type"].astype(str).str.strip().str.casefold()
        == "expense"
    ].copy()

    if expenses_df.empty:
        return None, pd.DataFrame()

    expenses_df["month"] = (
        expenses_df["transaction_date"].dt.to_period("M")
    )

    monthly_expenses = (
        expenses_df.groupby("month")["amount"]
        .sum()
        .reset_index()
        .sort_values("month")
    )

    latest_month = pd.Period(date.today(), freq="M")

    month_range = pd.period_range(
        end=latest_month,
        periods=months_to_use,
        freq="M"
    )

    monthly_expenses = (
        monthly_expenses.set_index("month")
        .reindex(month_range, fill_value=0)
        .rename_axis("month")
        .reset_index()
    )

    monthly_expenses["month_label"] = (
        monthly_expenses["month"].astype(str)
    )

    forecast = monthly_expenses["amount"].mean()

    return forecast, monthly_expenses


def styled_chart(fig):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#111C2D",
        plot_bgcolor="#111C2D",
        font=dict(color="#FFFFFF", size=13),
        margin=dict(l=15, r=15, t=45, b=15),
        legend_title_text="",
    )

    return fig


# ==========================================
# PDF FINANCIAL REPORT GENERATOR
# ==========================================

def generate_financial_pdf(report_df, report_period):

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=15 * mm,
        leftMargin=15 * mm,
        topMargin=15 * mm,
        bottomMargin=15 * mm,
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        fontSize=22,
        textColor=colors.HexColor("#047857"),
        alignment=TA_CENTER,
        spaceAfter=8,
    )

    heading_style = ParagraphStyle(
        "ReportHeading",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#047857"),
        spaceBefore=12,
        spaceAfter=8,
    )

    normal_style = styles["Normal"]

    story = []

    story.append(
        Paragraph("PennyWise Financial Report", title_style)
    )

    story.append(
        Paragraph(
            f"Report Period: {escape(str(report_period))}",
            ParagraphStyle(
                "Period",
                parent=normal_style,
                alignment=TA_CENTER
            )
        )
    )

    story.append(Spacer(1, 15))

    # FINANCIAL SUMMARY

    income, expenses, balance = financial_totals(report_df)

    story.append(
        Paragraph("Financial Summary", heading_style)
    )

    summary_data = [
        ["Financial Metric", "Amount"],
        ["Total Income", money(income)],
        ["Total Expenses", money(expenses)],
        ["Net Balance", money(balance)],
    ]

    summary_table = Table(
        summary_data,
        colWidths=[85 * mm, 65 * mm]
    )

    summary_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#047857")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F0FDF4")),
            ("PADDING", (0, 0), (-1, -1), 8),
        ])
    )

    story.append(summary_table)
    story.append(Spacer(1, 15))

    # EXPENSE CATEGORY BREAKDOWN

    story.append(
        Paragraph("Expense Breakdown by Category", heading_style)
    )

    if not report_df.empty:
        expense_data = report_df[
            report_df["type"].astype(str).str.strip().str.casefold()
            == "expense"
        ]
    else:
        expense_data = pd.DataFrame()

    if not expense_data.empty:

        category_summary = (
            expense_data.groupby("category")["amount"]
            .sum()
            .reset_index()
            .sort_values("amount", ascending=False)
        )

        category_data = [["Category", "Amount"]]

        for _, row in category_summary.iterrows():
            category_data.append([
                escape(str(row["category"])),
                money(row["amount"])
            ])

        category_table = Table(
            category_data,
            colWidths=[85 * mm, 65 * mm],
            repeatRows=1
        )

        category_table.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#047857")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("PADDING", (0, 0), (-1, -1), 7),
            ])
        )

        story.append(category_table)

    else:
        story.append(
            Paragraph(
                "No expenses recorded for this period.",
                normal_style
            )
        )

    story.append(Spacer(1, 15))

    # TRANSACTION HISTORY

    story.append(
        Paragraph("Transaction History", heading_style)
    )

    if not report_df.empty:

        transaction_data = [[
            "Date",
            "Type",
            "Category",
            "Amount",
            "Description"
        ]]

        for _, row in report_df.sort_values(
            "transaction_date",
            ascending=False
        ).iterrows():

            transaction_date = row["transaction_date"].strftime("%d %b %Y")

            transaction_data.append([
                transaction_date,
                escape(str(row["type"])),
                escape(str(row["category"])),
                money(row["amount"]),
                escape(str(row.get("description", "") or "")),
            ])

        transaction_table = Table(
            transaction_data,
            colWidths=[24 * mm, 22 * mm, 32 * mm, 27 * mm, 55 * mm],
            repeatRows=1
        )

        transaction_table.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#047857")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("PADDING", (0, 0), (-1, -1), 5),
            ])
        )

        story.append(transaction_table)

    else:
        story.append(
            Paragraph(
                "No transactions recorded for this period.",
                normal_style
            )
        )

    story.append(Spacer(1, 20))

    story.append(
        Paragraph(
            "Generated by PennyWise | Personal Finance Management",
            ParagraphStyle(
                "Footer",
                parent=normal_style,
                alignment=TA_CENTER,
                textColor=colors.grey,
                fontSize=8
            )
        )
    )

    document.build(story)

    buffer.seek(0)

    return buffer.getvalue()


# ==========================================
# SESSION STATE
# ==========================================

if "user" not in st.session_state:
    st.session_state.user = None

if "page" not in st.session_state:
    st.session_state.page = "Overview"


# ==========================================
# LOGIN AND REGISTRATION
# ==========================================

if st.session_state.user is None:

    st.markdown("""
    <div class="hero">
        <h1>💸 PennyWise</h1>
        <p>Your personal finance companion. Track, understand and grow your money.</p>
    </div>
    """, unsafe_allow_html=True)

    login_tab, signup_tab = st.tabs(
        ["🔐 Login", "✨ Create Account"]
    )

    with login_tab:
        st.subheader("Welcome back")

        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")

            login_button = st.form_submit_button(
                "Login",
                use_container_width=True
            )

        if login_button:
            if not username.strip() or not password:
                st.error("Please enter your username and password.")
            else:
                user = login_user(username, password)

                if user:
                    st.session_state.user = user
                    st.session_state.page = "Overview"
                    st.rerun()
                else:
                    st.error("Invalid username or password.")

    with signup_tab:
        st.subheader("Create your PennyWise account")

        with st.form("signup_form"):
            new_username = st.text_input("Choose a username")
            new_password = st.text_input(
                "Create a password",
                type="password"
            )
            confirm_password = st.text_input(
                "Confirm password",
                type="password"
            )

            signup_button = st.form_submit_button(
                "Create Account",
                use_container_width=True
            )

        if signup_button:
            if not new_username.strip():
                st.error("Please choose a username.")
            elif not new_password:
                st.error("Please create a password.")
            elif new_password != confirm_password:
                st.error("Passwords do not match.")
            else:
                success, message = register_user(
                    new_username,
                    new_password
                )

                if success:
                    st.success(message)
                    st.info("You can now log in.")
                else:
                    st.error(message)

    st.stop()


# ==========================================
# AUTHENTICATED USER DATA
# ==========================================

user = st.session_state.user
user_id = user["id"]
username = user.get("username") or user.get("name") or "User"

df = get_transactions(user_id)

if not df.empty:
    df["amount"] = pd.to_numeric(
        df["amount"],
        errors="coerce"
    ).fillna(0)

    df["transaction_date"] = pd.to_datetime(
        df["transaction_date"],
        errors="coerce"
    )

    df = df.dropna(subset=["transaction_date"])


# ==========================================
# SIDEBAR NAVIGATION
# ==========================================

with st.sidebar:

    st.markdown("# 💸 PennyWise")
    st.caption("PERSONAL FINANCE DASHBOARD")

    st.divider()

    st.write(f"👋 Welcome, **{username}**")

    pages = [
        "Overview",
        "Transactions",
        "Budgets",
        "Savings Goals",
        "Recurring Transactions",
        "Analytics",
        "Expense Forecasting",
        "PDF Financial Reports",
    ]

    selected_page = st.radio(
        "NAVIGATION",
        pages,
        index=pages.index(st.session_state.page)
        if st.session_state.page in pages else 0
    )

    st.session_state.page = selected_page

    st.divider()

    st.caption("Manage your personal finances with confidence.")

    if st.button("🚪 Logout", use_container_width=True):
        st.session_state.user = None
        st.session_state.page = "Overview"
        st.rerun()


# ==========================================
# HEADER
# ==========================================

st.markdown("""
<div class="hero">
    <h1>💸 PennyWise</h1>
    <p>Understand your spending. Build better habits. Grow your savings.</p>
</div>
""", unsafe_allow_html=True)

today = date.today()
current_month = today.strftime("%Y-%m")
current_month_name = today.strftime("%B %Y")

current_df = month_transactions(df, current_month)

income, expenses, balance = financial_totals(df)
month_income, month_expenses, month_balance = financial_totals(current_df)

savings_rate = (
    ((month_income - month_expenses) / month_income) * 100
    if month_income > 0 else 0
)


# ==========================================
# OVERVIEW
# ==========================================

if st.session_state.page == "Overview":

    st.subheader("📊 Financial Overview")
    st.caption(f"Your financial snapshot for {current_month_name}")

    overview_budget = get_monthly_budget(user_id, current_month)

    st.subheader("🔔 Monthly Budget Alert")

    if overview_budget > 0:

        alert_status, alert_progress = budget_alert_status(
            month_expenses,
            overview_budget
        )

        remaining = overview_budget - month_expenses

        if alert_status == "exceeded":
            st.error(
                f"🚨 Budget exceeded! You have spent "
                f"{alert_progress * 100:.1f}% of your budget. "
                f"Exceeded by {money(abs(remaining))}."
            )

        elif alert_status == "warning":
            st.warning(
                f"⚠️ Budget alert! You have used "
                f"{alert_progress * 100:.1f}% of your monthly budget. "
                f"Remaining: {money(remaining)}."
            )

        else:
            st.success(
                f"✅ You're within budget! "
                f"You have used {alert_progress * 100:.1f}% of your budget. "
                f"Remaining: {money(remaining)}."
            )

        st.progress(min(alert_progress, 1.0))

    else:
        st.info("Set a monthly budget on the Budgets page to activate alerts.")

    st.divider()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Income", money(income))
    col2.metric("Total Expenses", money(expenses))
    col3.metric("Current Balance", money(balance))
    col4.metric("Savings Rate", f"{savings_rate:.1f}%")

    st.divider()

    st.subheader("This Month")

    col1, col2, col3 = st.columns(3)

    col1.metric("Income", money(month_income))
    col2.metric("Expenses", money(month_expenses))
    col3.metric("Net Savings", money(month_balance))

    st.divider()

    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        st.subheader("Spending by Category")

        if not current_df.empty:

            expense_data = current_df[
                current_df["type"].astype(str).str.casefold()
                == "expense"
            ]

            if not expense_data.empty:

                category_data = (
                    expense_data.groupby("category")["amount"]
                    .sum()
                    .reset_index()
                )

                fig = px.pie(
                    category_data,
                    names="category",
                    values="amount",
                    hole=0.55,
                    title="Monthly Expense Distribution"
                )

                st.plotly_chart(
                    styled_chart(fig),
                    use_container_width=True
                )

            else:
                st.info("No expenses recorded this month.")

        else:
            st.info("Add transactions to see your spending chart.")

    with chart_col2:
        st.subheader("Income vs Expenses")

        if not df.empty:

            monthly_data = df.copy()

            monthly_data["month"] = (
                monthly_data["transaction_date"]
                .dt.to_period("M")
                .astype(str)
            )

            monthly_data["type"] = (
                monthly_data["type"].astype(str).str.title()
            )

            trend = (
                monthly_data.groupby(["month", "type"])["amount"]
                .sum()
                .reset_index()
            )

            fig = px.bar(
                trend,
                x="month",
                y="amount",
                color="type",
                barmode="group",
                title="Monthly Financial Trend",
                color_discrete_map={
                    "Income": "#10B981",
                    "Expense": "#F87171"
                }
            )

            st.plotly_chart(
                styled_chart(fig),
                use_container_width=True
            )

        else:
            st.info("Your monthly trend will appear here.")

    st.divider()

    st.subheader("Recent Transactions")

    if not df.empty:

        recent = df.sort_values(
            "transaction_date",
            ascending=False
        ).head(5).copy()

        recent["transaction_date"] = (
            recent["transaction_date"].dt.strftime("%d %b %Y")
        )

        st.dataframe(
            recent[
                ["transaction_date", "type", "category", "amount", "description"]
            ],
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No transactions yet. Start by adding your first transaction.")


# ==========================================
# TRANSACTIONS
# ==========================================

elif st.session_state.page == "Transactions":

    st.subheader("💳 Transaction Management")
    st.caption("Record and manage your income and expenses.")

    with st.expander("➕ Add New Transaction", expanded=True):

        with st.form("add_transaction_form"):

            col1, col2 = st.columns(2)

            with col1:
                transaction_type = st.selectbox(
                    "Transaction Type",
                    ["Expense", "Income"]
                )

                amount = st.number_input(
                    "Amount (₹)",
                    min_value=0.0,
                    step=100.0,
                    format="%.2f"
                )

                transaction_date = st.date_input(
                    "Date",
                    value=date.today()
                )

            with col2:
                categories = (
                    ["Food", "Transport", "Shopping", "Bills",
                     "Entertainment", "Health", "Education",
                     "Rent", "Other"]
                    if transaction_type == "Expense"
                    else ["Salary", "Business", "Investment",
                          "Freelance", "Gift", "Other"]
                )

                category = st.selectbox("Category", categories)

                description = st.text_input(
                    "Description",
                    placeholder="Optional note"
                )

            submit_transaction = st.form_submit_button(
                "Save Transaction",
                use_container_width=True
            )

        if submit_transaction:

            if amount <= 0:
                st.error("Enter an amount greater than zero.")

            else:
                try:
                    add_transaction(
                        transaction_type,
                        category,
                        amount,
                        transaction_date.isoformat(),
                        description,
                        user_id
                    )

                    st.success("Transaction added successfully!")
                    st.rerun()

                except (ValueError, sqlite3.Error) as error:
                    st.error(f"Could not save transaction: {error}")

    st.divider()

    st.subheader("Transaction History")

    if not df.empty:

        filter_col1, filter_col2 = st.columns(2)

        with filter_col1:
            type_filter = st.selectbox(
                "Filter by type",
                ["All", "Income", "Expense"]
            )

        with filter_col2:
            categories = ["All"] + sorted(
                df["category"].dropna().unique().tolist()
            )

            category_filter = st.selectbox(
                "Filter by category",
                categories
            )

        filtered = df.copy()

        if type_filter != "All":
            filtered = filtered[
                filtered["type"].astype(str).str.casefold()
                == type_filter.casefold()
            ]

        if category_filter != "All":
            filtered = filtered[
                filtered["category"] == category_filter
            ]

        search = st.text_input("🔎 Search descriptions and categories")

        if search.strip():
            mask = (
                filtered["category"].astype(str).str.contains(
                    search,
                    case=False,
                    na=False
                )
                |
                filtered["description"].astype(str).str.contains(
                    search,
                    case=False,
                    na=False
                )
            )

            filtered = filtered[mask]

        display = filtered.copy()

        display["transaction_date"] = (
            display["transaction_date"].dt.strftime("%d %b %Y")
        )

        st.dataframe(
            display[
                ["id", "transaction_date", "type",
                 "category", "amount", "description"]
            ],
            use_container_width=True,
            hide_index=True
        )

        st.caption(f"{len(filtered)} transaction(s) found.")

        with st.expander("🗑️ Delete a Transaction"):

            transaction_ids = filtered["id"].tolist()

            if transaction_ids:

                selected_id = st.selectbox(
                    "Select transaction ID",
                    transaction_ids
                )

                if st.button("Delete Selected Transaction"):
                    delete_transaction(int(selected_id), user_id)
                    st.success("Transaction deleted.")
                    st.rerun()

            else:
                st.info("No matching transactions to delete.")

        csv_data = filtered.to_csv(index=False).encode("utf-8")

        st.download_button(
            "⬇️ Download Filtered Transactions CSV",
            data=csv_data,
            file_name="pennywise_transactions.csv",
            mime="text/csv"
        )

    else:
        st.info("No transactions found. Add your first transaction above.")


# ==========================================
# BUDGETS WITH BUDGET ALERTS
# ==========================================

elif st.session_state.page == "Budgets":

    st.subheader("🎯 Monthly Budget Management")

    budget = get_monthly_budget(user_id, current_month)

    st.write(f"Budget for **{current_month_name}**")

    with st.form("budget_form"):

        new_budget = st.number_input(
            "Monthly Expense Budget (₹)",
            min_value=0.0,
            value=float(budget),
            step=500.0
        )

        save_budget = st.form_submit_button("Save Monthly Budget")

    if save_budget:

        if new_budget <= 0:
            st.error("Budget must be greater than zero.")
        else:
            set_monthly_budget(user_id, current_month, new_budget)
            st.success("Monthly budget saved!")
            st.rerun()

    st.divider()

    st.subheader("📊 Budget Progress")

    if budget > 0:

        alert_status, progress = budget_alert_status(
            month_expenses,
            budget
        )

        remaining = budget - month_expenses

        col1, col2, col3 = st.columns(3)

        col1.metric("Monthly Budget", money(budget))
        col2.metric("Amount Spent", money(month_expenses))
        col3.metric("Remaining Budget", money(max(remaining, 0)))

        st.progress(min(progress, 1.0))

        if alert_status == "exceeded":
            st.error(
                f"🚨 Budget exceeded by {money(abs(remaining))}! "
                f"You have used {progress * 100:.1f}% of your budget."
            )
        elif alert_status == "warning":
            st.warning(
                f"⚠️ You're approaching your budget limit. "
                f"You have used {progress * 100:.1f}%. "
                f"Only {money(remaining)} remains."
            )
        else:
            st.success(
                f"✅ You're doing well! "
                f"You have used {progress * 100:.1f}% of your budget."
            )

        st.divider()

        st.subheader("💳 Spending by Category")

        if not current_df.empty:

            category_expenses = current_df[
                current_df["type"].astype(str).str.strip().str.casefold()
                == "expense"
            ]

            if not category_expenses.empty:

                category_summary = (
                    category_expenses.groupby("category")["amount"]
                    .sum()
                    .reset_index()
                    .sort_values("amount", ascending=False)
                )

                category_summary["Percentage of Budget"] = (
                    category_summary["amount"] / budget * 100
                ).round(1)

                category_summary["amount"] = (
                    category_summary["amount"].apply(money)
                )

                category_summary = category_summary.rename(
                    columns={
                        "category": "Category",
                        "amount": "Amount Spent"
                    }
                )

                st.dataframe(
                    category_summary,
                    use_container_width=True,
                    hide_index=True
                )

            else:
                st.info("No expenses recorded this month.")

        else:
            st.info("No transactions recorded this month.")

    else:
        st.info("Set a monthly budget to start tracking your spending.")


# ==========================================
# SAVINGS GOALS
# ==========================================

elif st.session_state.page == "Savings Goals":

    st.subheader("🏆 Savings Goals")
    st.caption("Set financial goals and track your progress.")

    with st.expander("➕ Create a Savings Goal", expanded=True):

        with st.form("savings_goal_form"):

            goal_name = st.text_input(
                "Goal Name",
                placeholder="Example: Emergency Fund"
            )

            col1, col2 = st.columns(2)

            with col1:
                target_amount = st.number_input(
                    "Target Amount (₹)",
                    min_value=0.0,
                    step=1000.0
                )

                initial_amount = st.number_input(
                    "Already Saved (₹)",
                    min_value=0.0,
                    step=500.0
                )

            with col2:
                target_date = st.date_input(
                    "Target Date",
                    value=date.today()
                )

            create_goal = st.form_submit_button("Create Savings Goal")

        if create_goal:

            if not goal_name.strip():
                st.error("Enter a goal name.")
            elif target_amount <= 0:
                st.error("Target must be greater than zero.")
            elif initial_amount > target_amount:
                st.error("Already saved cannot exceed the target.")
            else:
                try:
                    add_savings_goal(
                        user_id,
                        goal_name,
                        target_amount,
                        initial_amount,
                        target_date.isoformat()
                    )

                    st.success("Savings goal created!")
                    st.rerun()

                except ValueError as error:
                    st.error(str(error))

    st.divider()

    goals = get_savings_goals(user_id)

    if not goals.empty:

        for _, goal in goals.iterrows():

            saved = safe_number(goal["current_amount"])
            target = safe_number(goal["target_amount"])

            progress = saved / target if target > 0 else 0

            with st.container(border=True):

                st.subheader(f"🎯 {goal['goal_name']}")

                col1, col2, col3 = st.columns(3)

                col1.metric("Target", money(target))
                col2.metric("Saved", money(saved))
                col3.metric("Remaining", money(max(target - saved, 0)))

                st.progress(min(progress, 1.0))
                st.caption(f"{progress * 100:.1f}% completed")

                if progress >= 1:
                    st.success("Congratulations! Goal achieved.")

                if goal["target_date"]:
                    st.caption(f"Target date: {goal['target_date']}")

                with st.expander("Update or Delete Goal"):

                    new_saved = st.number_input(
                        "Updated savings amount (₹)",
                        min_value=0.0,
                        max_value=float(target),
                        value=float(saved),
                        key=f"goal_amount_{goal['id']}"
                    )

                    col_a, col_b = st.columns(2)

                    with col_a:
                        if st.button(
                            "Update Progress",
                            key=f"update_goal_{goal['id']}"
                        ):
                            update_savings_goal(
                                int(goal["id"]),
                                user_id,
                                new_saved
                            )

                            st.success("Savings progress updated.")
                            st.rerun()

                    with col_b:
                        if st.button(
                            "Delete Goal",
                            key=f"delete_goal_{goal['id']}"
                        ):
                            delete_savings_goal(
                                int(goal["id"]),
                                user_id
                            )

                            st.success("Goal deleted.")
                            st.rerun()

    else:
        st.info("You haven't created any savings goals yet.")


# ==========================================
# RECURRING TRANSACTIONS
# ==========================================

elif st.session_state.page == "Recurring Transactions":

    st.subheader("🔁 Recurring Transactions")

    st.info(
        "These are schedule reminders only. "
        "PennyWise does not automatically transfer money "
        "or create transactions from these schedules."
    )

    with st.expander("➕ Add Recurring Schedule", expanded=True):

        with st.form("recurring_form"):

            col1, col2 = st.columns(2)

            with col1:
                recurring_type = st.selectbox(
                    "Type",
                    ["Expense", "Income"]
                )

                recurring_amount = st.number_input(
                    "Amount (₹)",
                    min_value=0.0,
                    step=100.0
                )

                recurring_frequency = st.selectbox(
                    "Frequency",
                    ["Daily", "Weekly", "Monthly", "Yearly"]
                )

            with col2:
                recurring_category = st.text_input(
                    "Category",
                    placeholder="Rent, Salary, Subscription..."
                )

                next_date = st.date_input(
                    "Next Due Date",
                    value=date.today()
                )

                recurring_description = st.text_input("Description")

            create_schedule = st.form_submit_button(
                "Save Recurring Schedule"
            )

        if create_schedule:

            if recurring_amount <= 0:
                st.error("Enter an amount greater than zero.")
            elif not recurring_category.strip():
                st.error("Enter a category.")
            else:
                try:
                    add_recurring_transaction(
                        user_id,
                        recurring_type,
                        recurring_category,
                        recurring_amount,
                        recurring_frequency,
                        next_date.isoformat(),
                        recurring_description
                    )

                    st.success("Recurring schedule saved!")
                    st.rerun()

                except ValueError as error:
                    st.error(str(error))

    st.divider()

    schedules = get_recurring_transactions(user_id)

    if not schedules.empty:

        for _, schedule in schedules.iterrows():

            with st.container(border=True):

                col1, col2, col3 = st.columns(3)

                col1.write(f"**{schedule['category']}**")
                col1.write(schedule["type"])

                col2.metric("Amount", money(schedule["amount"]))

                col3.write(f"**{schedule['frequency']}**")

                st.caption(f"Next date: {schedule['next_date']}")
                st.caption(
                    f"Status: {'Active' if schedule['active'] else 'Paused'}"
                )

                action_col1, action_col2 = st.columns(2)

                with action_col1:
                    new_status = not bool(schedule["active"])

                    if st.button(
                        "Pause" if schedule["active"] else "Activate",
                        key=f"status_{schedule['id']}"
                    ):
                        set_recurring_transaction_status(
                            int(schedule["id"]),
                            user_id,
                            new_status
                        )

                        st.rerun()

                with action_col2:
                    if st.button(
                        "Delete",
                        key=f"delete_recurring_{schedule['id']}"
                    ):
                        delete_recurring_transaction(
                            int(schedule["id"]),
                            user_id
                        )

                        st.rerun()

    else:
        st.info("No recurring schedules have been created yet.")


# ==========================================
# ANALYTICS
# ==========================================

elif st.session_state.page == "Analytics":

    st.subheader("📈 Financial Analytics")

    if df.empty:
        st.info("Add transactions to unlock your analytics.")

    else:

        analytics_df = df.copy()

        analytics_df["month"] = (
            analytics_df["transaction_date"]
            .dt.to_period("M")
            .astype(str)
        )

        monthly = (
            analytics_df.groupby(["month", "type"])["amount"]
            .sum()
            .reset_index()
        )

        monthly["type"] = monthly["type"].astype(str).str.title()

        st.subheader("Monthly Income and Expenses")

        fig = px.line(
            monthly,
            x="month",
            y="amount",
            color="type",
            markers=True,
            color_discrete_map={
                "Income": "#10B981",
                "Expense": "#F87171"
            }
        )

        st.plotly_chart(
            styled_chart(fig),
            use_container_width=True
        )

        st.divider()

        st.subheader("Expense Category Analysis")

        expenses_df = analytics_df[
            analytics_df["type"].astype(str).str.casefold()
            == "expense"
        ]

        if not expenses_df.empty:

            categories = (
                expenses_df.groupby("category")["amount"]
                .sum()
                .reset_index()
                .sort_values("amount", ascending=False)
            )

            fig = px.bar(
                categories,
                x="category",
                y="amount",
                color="amount",
                title="Total Spending by Category"
            )

            st.plotly_chart(
                styled_chart(fig),
                use_container_width=True
            )

        else:
            st.info("No expense transactions recorded.")

        st.divider()

        st.subheader("Financial Summary")

        total_income, total_expenses, total_balance = (
            financial_totals(analytics_df)
        )

        col1, col2, col3 = st.columns(3)

        col1.metric("Lifetime Income", money(total_income))
        col2.metric("Lifetime Expenses", money(total_expenses))
        col3.metric("Net Balance", money(total_balance))


# ==========================================
# EXPENSE FORECASTING
# ==========================================

elif st.session_state.page == "Expense Forecasting":

    st.subheader("🔮 Expense Forecasting")

    st.caption(
        "Estimate your upcoming expenses using your recorded "
        "spending history."
    )

    forecast, monthly_history = forecast_monthly_expenses(
        df,
        months_to_use=6
    )

    if forecast is None:

        st.info(
            "No expense history is available yet. "
            "Add some expense transactions to generate a forecast."
        )

    else:

        next_month = pd.Period(date.today(), freq="M") + 1

        st.subheader(
            f"📅 Forecast for {next_month.strftime('%B %Y')}"
        )

        col1, col2, col3 = st.columns(3)

        col1.metric("Estimated Expenses", money(forecast))

        average_expense = monthly_history["amount"].mean()

        col2.metric(
            "Six-Month Monthly Average",
            money(average_expense)
        )

        latest_expense = monthly_history.iloc[-1]["amount"]

        col3.metric(
            "Current Month Expenses",
            money(latest_expense)
        )

        st.caption(
            "The forecast is an estimate based on the average "
            "expenses across the last six calendar months. "
            "Months without recorded expenses are counted as ₹0."
        )

        st.divider()

        st.subheader("📊 Monthly Expense History")

        history_chart = monthly_history.copy()

        history_chart["month_label"] = (
            history_chart["month"].astype(str)
        )

        fig = px.bar(
            history_chart,
            x="month_label",
            y="amount",
            title="Expenses Over the Last Six Months",
            labels={
                "month_label": "Month",
                "amount": "Expenses (₹)"
            }
        )

        fig.update_traces(marker_color="#10B981")

        st.plotly_chart(
            styled_chart(fig),
            use_container_width=True
        )

        st.divider()

        st.subheader("📈 Actual Spending vs Forecast")

        forecast_chart = history_chart[
            ["month_label", "amount"]
        ].copy()

        forecast_chart = forecast_chart.rename(
            columns={"amount": "Expenses"}
        )

        forecast_row = pd.DataFrame({
            "month_label": [str(next_month)],
            "Expenses": [forecast]
        })

        forecast_row["Type"] = "Forecast"
        forecast_chart["Type"] = "Actual"

        combined_chart = pd.concat(
            [forecast_chart, forecast_row],
            ignore_index=True
        )

        fig = px.bar(
            combined_chart,
            x="month_label",
            y="Expenses",
            color="Type",
            barmode="group",
            title="Historical Expenses and Next Month Estimate",
            color_discrete_map={
                "Actual": "#10B981",
                "Forecast": "#60A5FA"
            }
        )

        st.plotly_chart(
            styled_chart(fig),
            use_container_width=True
        )

        st.divider()

        st.subheader("📉 Spending Trend")

        if len(monthly_history) >= 2:

            previous_expense = safe_number(
                monthly_history.iloc[-2]["amount"]
            )

            current_expense = safe_number(
                monthly_history.iloc[-1]["amount"]
            )

            difference = current_expense - previous_expense

            if previous_expense > 0:

                percentage_change = (
                    difference / previous_expense
                ) * 100

                if difference > 0:
                    st.warning(
                        f"Your recorded expenses increased by "
                        f"{money(difference)} "
                        f"({percentage_change:.1f}%) compared "
                        f"with the previous month."
                    )

                elif difference < 0:
                    st.success(
                        f"Your recorded expenses decreased by "
                        f"{money(abs(difference))} "
                        f"({abs(percentage_change):.1f}%) compared "
                        f"with the previous month."
                    )

                else:
                    st.info(
                        "Your expenses remained unchanged "
                        "compared with the previous month."
                    )

            elif current_expense > 0:
                st.info(
                    "You recorded expenses this month, "
                    "but the previous month had no recorded expenses."
                )

            else:
                st.info(
                    "No expenses were recorded in either of "
                    "the last two months."
                )

        else:
            st.info(
                "More monthly history is needed to calculate "
                "your spending trend."
            )

        st.divider()

        st.subheader("💡 Forecast Insights")

        st.write(
            f"- Estimated next month's expenses: **{money(forecast)}**"
        )

        st.write(
            f"- Average monthly expenses: **{money(average_expense)}**"
        )

        budget_for_next_month = get_monthly_budget(
            user_id,
            str(next_month)
        )

        if budget_for_next_month > 0:

            difference = budget_for_next_month - forecast

            st.write(
                f"- Next month's budget: "
                f"**{money(budget_for_next_month)}**"
            )

            if difference >= 0:
                st.success(
                    f"Your estimated expenses are "
                    f"{money(difference)} below your budget."
                )
            else:
                st.warning(
                    f"Your estimated expenses may exceed your "
                    f"budget by {money(abs(difference))}."
                )

        else:
            st.info(
                "You haven't set a budget for next month yet. "
                "You can create one on the Budgets page when that "
                "month becomes available."
            )

        st.caption(
            "Note: This is a basic historical-average forecast, "
            "not a guarantee of future spending. Actual expenses "
            "may be different."
        )


# ==========================================
# PDF FINANCIAL REPORTS
# ==========================================

elif st.session_state.page == "PDF Financial Reports":

    st.subheader("📄 PDF Financial Reports")

    st.caption(
        "Generate and download professional reports "
        "of your PennyWise financial activity."
    )

    available_months = (
        sorted(
            df["transaction_date"].dt.strftime("%Y-%m").unique().tolist(),
            reverse=True
        )
        if not df.empty
        else []
    )

    report_options = ["All Transactions"] + available_months

    selected_period = st.selectbox(
        "Choose Report Period",
        report_options
    )

    if selected_period == "All Transactions":
        report_df = df.copy()
        report_period = "All Transactions"
    else:
        report_df = month_transactions(df, selected_period)
        report_period = selected_period

    report_income, report_expenses, report_balance = (
        financial_totals(report_df)
    )

    st.divider()

    st.subheader("📊 Report Preview")

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Income", money(report_income))
    col2.metric("Total Expenses", money(report_expenses))
    col3.metric("Net Balance", money(report_balance))

    st.caption(f"Transactions included: {len(report_df)}")

    st.divider()

    pdf_data = generate_financial_pdf(
        report_df,
        report_period
    )

    st.download_button(
        label="⬇️ Download Financial Report (PDF)",
        data=pdf_data,
        file_name=(
            f"pennywise_report_"
            f"{report_period.replace(' ', '_')}.pdf"
        ),
        mime="application/pdf",
        use_container_width=True
    )


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.markdown(
    "<div style='text-align:center;color:#94A3B8;'>"
    "💸 PennyWise | Personal Finance Management"
    "<br>Track smarter. Save better. Grow financially."
    "</div>",
    unsafe_allow_html=True
)
