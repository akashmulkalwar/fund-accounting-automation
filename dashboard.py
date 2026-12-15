
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# --------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------

st.set_page_config(
    page_title="Fund Accounting Dashboard",
    page_icon="📊",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
REPORT_DIR = BASE_DIR / "reports"

# --------------------------------
# 2. LOAD DATA
# --------------------------------

def load_csv(folder, filename):
    file_path = folder / filename

    if file_path.exists():
        try:
            return pd.read_csv(file_path)
        except (pd.errors.EmptyDataError, pd.errors.ParserError):
            return pd.DataFrame()

    return pd.DataFrame()


trades = load_csv(DATA_DIR, "trades.csv")
processed = load_csv(REPORT_DIR, "processed_trades.csv")
cash = load_csv(REPORT_DIR, "cash_reconciliation_report.csv")
positions = load_csv(REPORT_DIR, "position_reconciliation_report.csv")
exceptions = load_csv(REPORT_DIR, "exception_report.csv")

# --------------------------------
# 3. DASHBOARD HEADER
# --------------------------------

st.title("📊 Fund Accounting & Reconciliation Dashboard")

st.caption(
    "Automated Fund Operations | Trade Processing | "
    "Cash Reconciliation | Position Reconciliation | NAV"
)

st.divider()

# --------------------------------
# 4. KEY PERFORMANCE INDICATORS
# --------------------------------

total_trades = len(processed) if not processed.empty else len(trades)

total_exceptions = len(exceptions)

matched_cash = 0
if not cash.empty and "status" in cash.columns:
    matched_cash = (
        cash["status"].astype(str).str.lower() == "matched"
    ).sum()

matched_positions = 0
if not positions.empty and "status" in positions.columns:
    matched_positions = (
        positions["status"].astype(str).str.lower() == "matched"
    ).sum()

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Trades", total_trades)
col2.metric("Cash Matched", matched_cash)
col3.metric("Positions Matched", matched_positions)
col4.metric("Total Exceptions", total_exceptions)

st.divider()

# --------------------------------
# 5. TRADE PROCESSING
# --------------------------------

st.subheader("1. Trade Processing")

if not processed.empty:
    st.dataframe(processed, use_container_width=True)

elif not trades.empty:
    st.dataframe(trades, use_container_width=True)

else:
    st.info("Trade data is not available.")

# --------------------------------
# 6. CASH RECONCILIATION
# --------------------------------

st.subheader("2. Cash Reconciliation")

if not cash.empty:

    if "status" in cash.columns:
        cash_status = cash["status"].value_counts().reset_index()
        cash_status.columns = ["Status", "Count"]

        fig_cash = px.pie(
            cash_status,
            names="Status",
            values="Count",
            title="Cash Reconciliation Status"
        )

        st.plotly_chart(fig_cash, use_container_width=True)

    st.dataframe(cash, use_container_width=True)

else:
    st.info("Cash reconciliation report not found.")

# --------------------------------
# 7. POSITION RECONCILIATION
# --------------------------------

st.subheader("3. Position Reconciliation")

if not positions.empty:

    if "status" in positions.columns:
        position_status = (
            positions["status"].value_counts().reset_index()
        )
        position_status.columns = ["Status", "Count"]

        fig_position = px.bar(
            position_status,
            x="Status",
            y="Count",
            title="Position Reconciliation Status",
            text="Count"
        )

        st.plotly_chart(fig_position, use_container_width=True)

    st.dataframe(positions, use_container_width=True)

else:
    st.info("Position reconciliation report not found.")

# --------------------------------
# 8. EXCEPTION MANAGEMENT
# --------------------------------

st.subheader("4. Exception Management")

if not exceptions.empty:

    st.error(f"Total exceptions detected: {total_exceptions}")

    st.dataframe(exceptions, use_container_width=True)

else:
    st.success("No exceptions available in the exception report.")

# --------------------------------
# 9. TRADE VALUE ANALYSIS
# --------------------------------

st.subheader("5. Trade Value Analysis")

if not processed.empty and "gross_value" in processed.columns:

    value_data = processed.copy()
    value_data["gross_value"] = pd.to_numeric(
        value_data["gross_value"], errors="coerce"
    )

    if "security" in value_data.columns:
        fig_value = px.bar(
            value_data,
            x="security",
            y="gross_value",
            color="trade_type" if "trade_type" in value_data.columns else None,
            title="Trade Value by Security",
            labels={
                "security": "Security",
                "gross_value": "Gross Trade Value"
            }
        )

        st.plotly_chart(fig_value, use_container_width=True)

else:
    st.info("Trade value information is not available.")

# --------------------------------
# 10. FOOTER
# --------------------------------

st.divider()

st.caption(
    "Fund Accounting Automation Project | "
    "Python • Pandas • Streamlit • Plotly"
)
